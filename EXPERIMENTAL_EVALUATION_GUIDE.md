# EyeSpeakAI: Experimental Evaluation Guide & Testing Plan

This document provides a comprehensive, step-by-step experimental testing protocol designed to address conference reviewer requirements. It outlines how to conduct laboratory and clinical trials, measure performance metrics, fill experimental data tables, and perform rigorous statistical significance analysis.

---

## 1. Scope & Guidelines

- **Zero Code Modification Rule:** All experiments must be conducted using the current existing implementation of EyeSpeakAI. No application source code, API logic, or UI styling is altered.
- **Participant Safety & Comfort:** All user sessions must adhere to institutional review board (IRB) ethics standards for non-invasive assistive technology. Sessions should not exceed 20 consecutive minutes without ocular rest breaks.
- **Academic Rigor:** Distinguish between preliminary development benchmarks and formal multi-subject experimental trial observations. Do not fabricate or invent data.

---

## 2. Experimental Setup & Equipment Specifications

| Equipment / Parameter | Specification | Notes |
|---|---|---|
| **Computing Host** | Intel Core i5 / AMD Ryzen 5, 8GB RAM | Standard commodity laptop (No discrete GPU required) |
| **Operating System** | Windows 10 / 11 | Shell: PowerShell / Command Prompt |
| **Camera Sensor** | 720p or 1080p USB Webcam @ 30 FPS | Positioned centered at the top or bottom of the monitor |
| **Display Monitor** | 24-inch Full HD (1920 × 1080) | Pixel pitch ~0.276 mm |
| **Viewing Distance** | 55 cm – 65 cm (Standard = 60 cm) | Patient seated comfortably in upright or semi-reclined posture |
| **Illumination Conditions** | Dim (100 lux), Standard (350 lux), Bright (750 lux) | Verified with a standard handheld digital lux meter |
| **Target Participant Cohort** | Target $N = 15 \text{ to } 20$ participants | Stratified: age 18–70, both genders, with/without corrective glasses |

---

## 3. Four Core Experiments Required Before Reporting Final Paper Results

### Experiment 1: Spatial Gaze Estimation & Kalman Jitter Evaluation
- **Objective:** Measure on-screen gaze fixation accuracy (RMSE in pixels and visual angle degrees) and quantify micro-saccadic tremor reduction provided by the 2D constant-velocity adaptive Kalman filter.
- **Procedure:**
  1. Complete the standard 9-point calibration routine in EyeSpeakAI.
  2. Display each of the 9 target calibration points sequentially for 3.0 seconds each.
  3. Record the user's estimated gaze coordinates $(x_t, y_t)$ during static fixation (approx. 90 frames per point).
  4. Compare the raw gaze coordinates against the Kalman-smoothed coordinates.
  5. Calculate:
     - Root Mean Square Error: $\text{RMSE} = \sqrt{\frac{1}{N_f} \sum ((x_i - x^*)^2 + (y_i - y^*)^2)}$
     - Spatial Angular Error: $\theta = \arctan\left(\frac{\text{RMSE} \cdot 0.276\text{ mm}}{600\text{ mm}}\right) \times \frac{180^\circ}{\pi}$
     - Fixation Coordinate Standard Deviation: $\sigma = \sqrt{\frac{1}{N-1} \sum ((x_i - \bar{x})^2 + (y_i - \bar{y})^2)}$
     - Jitter Reduction Rate: $R_{\sigma} = \frac{\sigma_{\text{raw}} - \sigma_{\text{Kalman}}}{\sigma_{\text{raw}}} \times 100\%$

#### Data Collection Table (Experiment 1) — Empty Template
| Display Target Zone | Target Coordinates $(X^*, Y^*)$ | Raw Jitter $\sigma_{\text{raw}}$ (px) | Kalman Jitter $\sigma_{\text{Kalman}}$ (px) | Jitter Reduction (%) | RMSE (px) | Angular Error $\theta$ (deg) |
|---|---|---|---|---|---|---|
| Zone 1 (Top-Left) | (192, 108) | ________ | ________ | ________ | ________ | ________ |
| Zone 2 (Top-Center) | (960, 108) | ________ | ________ | ________ | ________ | ________ |
| Zone 3 (Top-Right) | (1728, 108) | ________ | ________ | ________ | ________ | ________ |
| Zone 4 (Mid-Left) | (192, 540) | ________ | ________ | ________ | ________ | ________ |
| Zone 5 (Center) | (960, 540) | ________ | ________ | ________ | ________ | ________ |
| Zone 6 (Mid-Right) | (1728, 540) | ________ | ________ | ________ | ________ | ________ |
| Zone 7 (Bottom-Left)| (192, 972) | ________ | ________ | ________ | ________ | ________ |
| Zone 8 (Bottom-Center)| (960, 972) | ________ | ________ | ________ | ________ | ________ |
| Zone 9 (Bottom-Right)| (1728, 972) | ________ | ________ | ________ | ________ | ________ |
| **System Mean ± SD**| — | **________** | **________** | **________** | **________** | **________** |

---

### Experiment 2: Temporal Blink Discrimination & EAR Dynamics
- **Objective:** Evaluate the sensitivity and specificity of the Eye Aspect Ratio (EAR) hysteresis classification engine in distinguishing deliberate intentional selection blinks from involuntary reflex blinks, sensor noise artifacts, and prolonged resting closures.
- **Procedure:**
  1. Seat participant in front of EyeSpeakAI with the webcam active.
  2. Ask participant to blink naturally while reading text on screen for 5 minutes (record involuntary reflex blinks, approx. 60–100 blinks).
  3. Prompt participant to perform 20 deliberate selection blinks (brief, intentional closure lasting ~300–400 ms).
  4. Simulate resting closures (participant closes eyes for 2–3 seconds, 5 repetitions).
  5. Count the classification occurrences:
     - **True Positive (TP):** Deliberate intentional blink correctly recognized.
     - **False Positive (FP):** Involuntary reflex blink or resting closure incorrectly classified as an intentional command.
     - **False Negative (FN):** Deliberate intentional blink that fails to register.
     - **True Negative (TN):** Involuntary reflex blink or resting closure correctly ignored.
  6. Calculate:
     $$\text{Precision} = \frac{\text{TP}}{\text{TP} + \text{FP}} \times 100\%$$
     $$\text{Recall} = \frac{\text{TP}}{\text{TP} + \text{FN}} \times 100\%$$
     $$\text{F1-score} = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$$

#### Data Collection Table (Experiment 2) — Empty Template
| Evaluated Event Regime | Tested Ground Truth ($N$) | Correctly Classified (TP / TN) | Misclassified (FP / FN) | Precision (%) | Recall (%) | F1-Score (%) |
|---|---|---|---|---|---|---|
| Sensor Noise (<70 ms) | ________ | ________ | ________ | ________ | ________ | ________ |
| Involuntary Reflex (70–220 ms) | ________ | ________ | ________ | ________ | ________ | ________ |
| Intentional Blinks (220–850 ms) | ________ | ________ | ________ | ________ | ________ | ________ |
| Resting Closures (>850 ms) | ________ | ________ | ________ | ________ | ________ | ________ |
| **Overall Blink Decision Engine** | **________** | **________** | **________** | **________** | **________** | **________** |

---

### Experiment 3: Usability, "Midas Touch" Elimination & Communication Throughput
- **Objective:** Directly compare EyeSpeakAI Dual-Factor (400 ms Gaze Dwell + 220–850 ms EAR Intentional Blink) against a Conventional Dwell-Only Interface ($T_{\text{dwell}} = 1200\text{ ms}$) on selection accuracy, accidental selections, task completion time, and Information Transfer Rate (ITR).
- **Procedure:**
  1. Within-subjects counterbalanced trial: Each participant tests both Condition A (Dwell-Only) and Condition B (EyeSpeakAI Dual-Factor).
  2. Task: Instruct the participant to freely explore the screen for 30 seconds (reading options), then intentionally select 5 target cards ("Water", "Pain", "Food", "Medicine", "Emergency").
  3. Measure:
     - Number of accidental selections committed during exploration ("Midas Touch").
     - Number of successful target card selections.
     - Time required to select each card (from first fixation to speech output).
     - Number of error resets required.
  4. Administer post-test System Usability Scale (SUS) questionnaire (10 questions, scale 0–100) and NASA-TLX cognitive workload questionnaire.
  5. Calculate:
     $$\text{Selection Accuracy} = \frac{\text{Correct Selections}}{\text{Total Selection Attempts}} \times 100\%$$
     $$\text{Accidental Selection Rate} = \frac{\text{Accidental Selections}}{\text{Total Selections}} \times 100\%$$
     $$\text{Information Transfer Rate (ITR)} = V \cdot \left[ \log_2 N_T + P \log_2 P + (1 - P) \log_2 \left(\frac{1 - P}{N_T - 1}\right) \right] \quad (\text{bits/min})$$

#### Data Collection Table (Experiment 3) — Empty Template
| Participant ID | Modality | Accidental Selections | Target Selections | Selection Accuracy (%) | Mean Response Time (s) | WPM | ITR (bits/min) | SUS Score |
|---|---|---|---|---|---|---|---|---|
| P01 | Dwell-Only | ________ | ________ | ________ | ________ | ________ | ________ | ________ |
| P01 | EyeSpeakAI | ________ | ________ | ________ | ________ | ________ | ________ | ________ |
| P02 | Dwell-Only | ________ | ________ | ________ | ________ | ________ | ________ | ________ |
| P02 | EyeSpeakAI | ________ | ________ | ________ | ________ | ________ | ________ | ________ |
| ... | ... | ... | ... | ... | ... | ... | ... | ... |
| P20 | Dwell-Only | ________ | ________ | ________ | ________ | ________ | ________ | ________ |
| P20 | EyeSpeakAI | ________ | ________ | ________ | ________ | ________ | ________ | ________ |
| **Mean ± SD** | **Dwell-Only** | **________** | **________** | **________** | **________** | **________** | **________** | **________** |
| **Mean ± SD** | **EyeSpeakAI** | **________** | **________** | **________** | **________** | **________** | **________** | **________** |

---

### Experiment 4: Computational Pipeline Latency & Environmental Illumination Profiling
- **Objective:** Measure frame execution latency on commodity CPU hardware and evaluate tracking stability across varying ambient lighting conditions.
- **Procedure:**
  1. Ingest 1,000 video frames at 30 FPS under:
     - Condition 1: Dim room lighting (100 lux).
     - Condition 2: Normal ambient indoor daylight (350 lux).
     - Condition 3: Bright overhead fluorescent / window lighting (750 lux).
  2. Record the average time taken per frame across each subsystem:
     - Frame acquisition & decoding ($t_{\text{ingest}}$)
     - MediaPipe FaceMesh & iris inference ($t_{\text{landmark}}$)
     - EAR extraction & blink state machine ($t_{\text{blink}}$)
     - Kalman filtering & polynomial coordinate mapping ($t_{\text{kalman}}$)
     - WebSocket caregiver serialization ($t_{\text{ws}}$)
  3. Verify that total latency $\tau_{\text{total}} \le 33.3\text{ ms}$ (maintaining $\ge 30\text{ FPS}$).

#### Data Collection Table (Experiment 4) — Empty Template
| Pipeline Stage | Mean Execution Time (ms) | Standard Deviation (ms) | Max Latency (ms) | Real-Time Budget Status |
|---|---|---|---|---|
| Frame Ingestion & Decode | ________ | ________ | ________ | [ ] Pass (&lt;8 ms) |
| MediaPipe Landmark Inference | ________ | ________ | ________ | [ ] Pass (&lt;16 ms) |
| EAR Blink Detection & Hysteresis | ________ | ________ | ________ | [ ] Pass (&lt;3 ms) |
| Kalman Filter & Gaze Mapping | ________ | ________ | ________ | [ ] Pass (&lt;3 ms) |
| WebSocket Telemetry Dispatch | ________ | ________ | ________ | [ ] Pass (&lt;3 ms) |
| **Cumulative Pipeline Latency** | **________ ms** | **± ________ ms** | **________ ms** | **[ ] Pass (&lt;33.3 ms / 30 FPS)** |

---

## 4. Statistical Analysis Checklist for Conference Resubmission

When compiling the final research paper with experimental observations, ensure the following statistical reporting standards are met:

1. **Unrounded F1-Score Computation:** Always use unrounded precision ($P$) and recall ($R$) values in:
   $$\text{F1} = 2 \times \frac{P \times R}{P + R}$$
2. **Degrees of Freedom & Test Statistics:** Report Student's paired $t$-test with degrees of freedom, $t$-value, and two-tailed $p$-value:
   $$t(df) = \text{value}, \quad p < 0.001$$
3. **Effect Size (Cohen's $d$):** Compute and report Cohen's $d$ for all paired baseline comparisons:
   $$d = \frac{\bar{x}_1 - \bar{x}_2}{s_{\text{pooled}}}, \quad \text{where } s_{\text{pooled}} = \sqrt{\frac{s_1^2 + s_2^2}{2}}$$
4. **95% Confidence Intervals:** Provide 95% Confidence Intervals for all central metrics:
   $$95\%\text{ CI} = \bar{x} \pm 1.96 \times \left(\frac{s}{\sqrt{N}}\right)$$
5. **No Claims Without Data:** Do not assert "statistically significant improvement" or "superior usability" in the text unless supported by the completed experimental observations in the data tables.
