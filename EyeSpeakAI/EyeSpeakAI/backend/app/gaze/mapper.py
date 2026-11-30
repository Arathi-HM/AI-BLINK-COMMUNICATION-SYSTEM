"""Modular Gaze Mapping Models (BaseGazeModel, PolynomialGazeMapper, AffineGazeMapper)."""

import abc
import math
from typing import List, Optional, Tuple

import numpy as np

from app.gaze.schemas import (
    CalibrationQuality,
    GazeEstimationResult,
    GazeFeatureVector,
    TargetCalibrationData,
)


class BaseGazeModel(abc.ABC):
    """Abstract base class for all gaze regression mapping models."""

    @abc.abstractmethod
    def fit(self, targets_data: List[TargetCalibrationData]) -> CalibrationQuality:
        """Fit model parameters to the collected calibration target points."""
        pass

    @abc.abstractmethod
    def predict(self, feature_vector: GazeFeatureVector) -> GazeEstimationResult:
        """Map extracted ocular feature vector to normalized screen coordinates (x, y)."""
        pass

    @abc.abstractmethod
    def get_weights(self) -> Tuple[List[float], List[float]]:
        """Return serialized model weights for storage."""
        pass

    @abc.abstractmethod
    def set_weights(self, weights_x: List[float], weights_y: List[float]) -> None:
        """Load model weights from storage."""
        pass


class PolynomialGazeMapper(BaseGazeModel):
    """2nd-Order Polynomial Regression Gaze Mapper with L2 Ridge Regularization.

    Maps non-linear ocular geometry [1, Rx, Ry, Rx^2, Ry^2, Rx*Ry, Hx, Hy] -> (Screen X, Screen Y).
    """

    def __init__(self, ridge_lambda: float = 1e-3):
        self.ridge_lambda = ridge_lambda
        self.weights_x: Optional[np.ndarray] = None
        self.weights_y: Optional[np.ndarray] = None
        self.is_fitted: bool = False

    def fit(self, targets_data: List[TargetCalibrationData]) -> CalibrationQuality:
        """Fit polynomial regression weights using regularized Ordinary Least Squares."""
        if len(targets_data) < 4:
            raise ValueError(f"At least 4 calibration points required for polynomial fit, got {len(targets_data)}")

        # Construct Design Matrix X and Target Vectors Yx, Yy
        X_rows = []
        Y_x = []
        Y_y = []

        for pt in targets_data:
            feat_arr = np.array(pt.mean_features, dtype=np.float64)
            X_rows.append(feat_arr)
            Y_x.append(pt.target_screen_x)
            Y_y.append(pt.target_screen_y)

        X = np.vstack(X_rows)  # (N, D)
        y_x = np.array(Y_x, dtype=np.float64)  # (N,)
        y_y = np.array(Y_y, dtype=np.float64)  # (N,)

        N, D = X.shape

        # Regularized OLS: W = (X^T X + lambda * I)^(-1) X^T Y
        reg_matrix = self.ridge_lambda * np.eye(D)
        # Do not regularize intercept term
        reg_matrix[0, 0] = 0.0

        XTX_reg = X.T @ X + reg_matrix
        XTy_x = X.T @ y_x
        XTy_y = X.T @ y_y

        try:
            self.weights_x = np.linalg.solve(XTX_reg, XTy_x)
            self.weights_y = np.linalg.solve(XTX_reg, XTy_y)
        except np.linalg.LinAlgError:
            # Fallback to pseudo-inverse if singular
            pinv = np.linalg.pinv(XTX_reg)
            self.weights_x = pinv @ XTy_x
            self.weights_y = pinv @ XTy_y

        self.is_fitted = True

        # Evaluate Residual Errors across all calibration points
        per_point_errors = []
        for i, pt in enumerate(targets_data):
            pred_x = float(np.dot(X[i], self.weights_x))
            pred_y = float(np.dot(X[i], self.weights_y))
            err = math.hypot(pred_x - pt.target_screen_x, pred_y - pt.target_screen_y)
            per_point_errors.append(round(err, 4))

        rmse = math.sqrt(sum(e**2 for e in per_point_errors) / len(per_point_errors))
        mean_err = sum(per_point_errors) / len(per_point_errors)
        max_err = max(per_point_errors)

        # Quality Grading
        if rmse < 0.06:
            grade = "EXCELLENT"
        elif rmse < 0.10:
            grade = "GOOD"
        elif rmse < 0.15:
            grade = "FAIR"
        else:
            grade = "POOR"

        return CalibrationQuality(
            rmse=round(rmse, 4),
            mean_error_radius=round(mean_err, 4),
            max_error_radius=round(max_err, 4),
            grade=grade,
            per_point_errors=per_point_errors,
        )

    def predict(self, feature_vector: GazeFeatureVector) -> GazeEstimationResult:
        """Map feature vector to normalized screen coordinates [0.0, 1.0]."""
        if not self.is_fitted or self.weights_x is None or self.weights_y is None:
            return GazeEstimationResult(
                screen_x=0.5, screen_y=0.5, confidence=0.0, is_valid=False, raw_features=feature_vector
            )

        if not feature_vector.is_valid:
            return GazeEstimationResult(
                screen_x=0.5, screen_y=0.5, confidence=0.0, is_valid=False, raw_features=feature_vector
            )

        features_arr = feature_vector.to_feature_array()

        pred_x = float(np.dot(features_arr, self.weights_x))
        pred_y = float(np.dot(features_arr, self.weights_y))

        # Clamp strictly to screen bounds [0.0, 1.0]
        clamped_x = float(np.clip(pred_x, 0.0, 1.0))
        clamped_y = float(np.clip(pred_y, 0.0, 1.0))

        # Confidence: higher when predictions are naturally within bounds without heavy clipping
        overhang_dist = math.hypot(max(0.0, pred_x - 1.0, -pred_x), max(0.0, pred_y - 1.0, -pred_y))
        confidence = float(np.clip(1.0 - (overhang_dist * 2.0), 0.1, 1.0))

        return GazeEstimationResult(
            screen_x=round(clamped_x, 4),
            screen_y=round(clamped_y, 4),
            confidence=round(confidence, 2),
            is_valid=True,
            raw_features=feature_vector,
        )

    def get_weights(self) -> Tuple[List[float], List[float]]:
        """Return serialized model weights."""
        wx = self.weights_x.tolist() if self.weights_x is not None else []
        wy = self.weights_y.tolist() if self.weights_y is not None else []
        return wx, wy

    def set_weights(self, weights_x: List[float], weights_y: List[float]) -> None:
        """Load weights into model."""
        self.weights_x = np.array(weights_x, dtype=np.float64)
        self.weights_y = np.array(weights_y, dtype=np.float64)
        self.is_fitted = len(weights_x) > 0 and len(weights_y) > 0


class AffineGazeMapper(BaseGazeModel):
    """Linear 2D Affine Transformation Gaze Mapper (3-parameter linear model)."""

    def __init__(self):
        self.weights_x: Optional[np.ndarray] = None
        self.weights_y: Optional[np.ndarray] = None
        self.is_fitted: bool = False

    def fit(self, targets_data: List[TargetCalibrationData]) -> CalibrationQuality:
        """Fit linear affine transformation [1, Rx, Ry] -> (Screen X, Screen Y)."""
        X_rows = []
        Y_x = []
        Y_y = []

        for pt in targets_data:
            # Extract basic [1, Rx, Ry] terms from mean_features
            rx = pt.mean_features[1] if len(pt.mean_features) > 1 else 0.5
            ry = pt.mean_features[2] if len(pt.mean_features) > 2 else 0.5
            X_rows.append([1.0, rx, ry])
            Y_x.append(pt.target_screen_x)
            Y_y.append(pt.target_screen_y)

        X = np.array(X_rows, dtype=np.float64)
        y_x = np.array(Y_x, dtype=np.float64)
        y_y = np.array(Y_y, dtype=np.float64)

        pinv = np.linalg.pinv(X)
        self.weights_x = pinv @ y_x
        self.weights_y = pinv @ y_y
        self.is_fitted = True

        per_point_errors = []
        for i, pt in enumerate(targets_data):
            pred_x = float(np.dot(X[i], self.weights_x))
            pred_y = float(np.dot(X[i], self.weights_y))
            err = math.hypot(pred_x - pt.target_screen_x, pred_y - pt.target_screen_y)
            per_point_errors.append(round(err, 4))

        rmse = math.sqrt(sum(e**2 for e in per_point_errors) / len(per_point_errors))
        mean_err = sum(per_point_errors) / len(per_point_errors)
        max_err = max(per_point_errors)

        return CalibrationQuality(
            rmse=round(rmse, 4),
            mean_error_radius=round(mean_err, 4),
            max_error_radius=round(max_err, 4),
            grade="GOOD" if rmse < 0.10 else "FAIR",
            per_point_errors=per_point_errors,
        )

    def predict(self, feature_vector: GazeFeatureVector) -> GazeEstimationResult:
        """Map feature vector using affine transform."""
        if not self.is_fitted or not feature_vector.is_valid:
            return GazeEstimationResult(screen_x=0.5, screen_y=0.5, is_valid=False)

        x_vec = np.array([1.0, feature_vector.combined_iris_x, feature_vector.combined_iris_y])
        pred_x = float(np.clip(np.dot(x_vec, self.weights_x), 0.0, 1.0))
        pred_y = float(np.clip(np.dot(x_vec, self.weights_y), 0.0, 1.0))

        return GazeEstimationResult(screen_x=round(pred_x, 4), screen_y=round(pred_y, 4), confidence=0.85, is_valid=True)

    def get_weights(self) -> Tuple[List[float], List[float]]:
        return self.weights_x.tolist() if self.weights_x is not None else [], self.weights_y.tolist() if self.weights_y is not None else []

    def set_weights(self, weights_x: List[float], weights_y: List[float]) -> None:
        self.weights_x = np.array(weights_x, dtype=np.float64)
        self.weights_y = np.array(weights_y, dtype=np.float64)
        self.is_fitted = len(weights_x) > 0 and len(weights_y) > 0
