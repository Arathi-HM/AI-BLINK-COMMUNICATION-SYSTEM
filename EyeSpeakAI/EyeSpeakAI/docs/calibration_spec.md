# EyeSpeakAI – Calibration Specification

## 1. Overview
Gaze estimation accuracy varies substantially across individuals due to differences in inter-pupillary distance, camera distance, ambient lighting, head tilt, and screen size. A lightweight, reliable calibration procedure is essential for robust operation.

---

## 2. Calibration Modes

### A. 5-Point Calibration (Fast Setup)
- Points positioned at:
  1. Top-Left `(0.15, 0.15)`
  2. Top-Right `(0.85, 0.15)`
  3. Center `(0.50, 0.50)`
  4. Bottom-Left `(0.15, 0.85)`
  5. Bottom-Right `(0.85, 0.85)`
- **Target Dwell**: Patient fixates on each pulsing target for 2.0 seconds while 30-60 raw iris landmark samples are recorded and averaged.

### B. 9-Point Calibration (Precision Setup)
- Standard 3x3 screen grid matrix providing non-linear boundary compensation.

---

## 3. Mathematical Mapping Strategy
1. **Raw Feature Vector**:
   $$F = [x_{\text{left\_iris\_ratio}}, y_{\text{left\_iris\_ratio}}, x_{\text{right\_iris\_ratio}}, y_{\text{right\_iris\_ratio}}, \text{pitch}, \text{yaw}]$$
2. **Transformation**:
   Affine or polynomial regression mapping raw ocular features $F$ to normalized screen coordinates $(S_x, S_y) \in [0, 1]^2$.
3. **Outlier Rejection**:
   Samples with high eye-aspect-ratio fluctuations (blinks) or sudden head motions during a calibration fixation point are discarded.
