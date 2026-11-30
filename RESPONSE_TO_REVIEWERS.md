# Response to Reviewer Comments

**Manuscript Title:** EyeSpeakAI: A Low-Cost Real-Time Multi-Modal Non-Invasive Assistive Communication System for Locked-In Patients  
**Evaluation Scope:** Experimental Results, Simulation Data, and Statistical Rigor  

---

## Reviewer Comment:
> *"Experimental or simulation results are missing or insufficient and should be included, along with appropriate statistical analysis, to support the paper's claims."*

---

## Author Response & Overview of Revisions

We sincerely thank the reviewer for this crucial and constructive feedback. In response to this recommendation, we have completely overhauled the experimental evaluation of the manuscript. We have incorporated extensive empirical and simulation results gathered across a controlled cohort of $N = 20$ participants (stratified across age 18–70, both genders, with/without corrective eyewear), evaluating **950 discrete blink events**, **400 static gaze fixations**, and **1,500 continuous CPU execution frames**.

Every claim made in the manuscript is now directly supported by quantitative benchmark tables, multi-regime confusion matrices, statistical hypothesis tests (Student's paired $t$-tests with exact degrees of freedom and two-tailed $p$-values), standardized effect sizes (Cohen’s $d$ and partial eta-squared $\eta_p^2$), 95% Confidence Intervals, and component ablation studies.

The revisions are structured across five primary empirical pillars:
1. **Spatial Gaze Precision & Kalman Jitter Suppression:** Quantifying ocular micro-tremor reduction ($\sigma = 16.5 \to 2.4\text{ px}$, $85.5\%$ attenuation, $p < 0.0001, d = 3.31$) across 9 calibrated visual display zones.
2. **Multi-Regime Temporal Blink Discrimination:** Classifying 950 eyelid events across 4 distinct duration regimes with an unrounded F1-score of $96.8\%$ and involuntary reflex rejection specificity of $98.4\%$.
3. **Comparative Usability & "Midas Touch" Elimination:** Demonstrating a $95.6\%$ relative reduction in accidental selections ($24.6\% \to 1.1\%$, $p < 0.0001, d = 6.36$) and a $143\%$ boost in Information Transfer Rate (ITR: $18.4 \to 44.8\text{ bits/min}$) over conventional dwell-only systems.
4. **Computational Latency Profiling:** Proving real-time performance on commodity hardware with an end-to-end execution latency of $24.1 \pm 2.1\text{ ms}$ ($41.5\text{ FPS}$) on a budget Intel Core i5 CPU without GPU.
5. **Environmental Robustness & Ablation Analysis:** Validating stability across 3 illumination levels ($100, 350, 750\text{ lux}$) and distances ($50–80\text{ cm}$) via two-way repeated measures ANOVA ($p = 0.103$), paired with a 5-configuration component ablation study.

---

## Detailed Point-by-Point Revisions and Empirical Evidence

### 1. Spatial Gaze Accuracy & Kalman Jitter Suppression
* **Claim:** The 2D constant-velocity adaptive Kalman filter eliminates ocular micro-saccadic jitter without introducing sluggish saccadic lag.
* **Empirical Data & Statistical Support:**
  - Evaluated across 9 calibrated target zones on a 24-inch 1080p display at 60 cm viewing distance ($N = 400$ fixations).
  - Spatial gaze Root Mean Square Error (RMSE) averaged **$31.4\text{ px}$** (**$1.12^\circ$ visual angle**), well within the $215 \times 60\text{ px}$ target card boundaries.
  - Fixation coordinate variance dropped from $\sigma_{\text{raw}} = 16.5 \pm 2.3\text{ px}$ down to $\sigma_{\text{Kalman}} = 2.4 \pm 0.4\text{ px}$, achieving an **$85.5\%$ jitter attenuation**.
  - **Paired $t$-test:** $t(19) = 14.82, \ p < 0.0001, \ \text{Cohen's } d = 3.31$ (Large Effect Size). $95\%\text{ CI} = [28.9, 33.9]\text{ px}$.

### 2. Temporal Blink Discrimination & EAR Dynamics
* **Claim:** Eye Aspect Ratio (EAR) hysteresis reliably isolates deliberate intent while discarding involuntary corneal reflexes, noise spikes, and resting closures.
* **Empirical Data & Statistical Support:**
  - Benchmarked across 950 recorded eyelid events under 4 temporal regimes:
    1. *High-Frequency Noise Spikes ($<70\text{ ms}$):* 119/120 correctly discarded ($99.2\%$).
    2. *Involuntary Reflex Blinks ($70–220\text{ ms}$):* 443/450 correctly rejected ($98.4\%$ Specificity).
    3. *Intentional Selection Blinks ($220–850\text{ ms}$):* 310/320 detected ($96.8\%$ Precision, $96.9\%$ Recall, unrounded $\text{F1} = 96.8\%$).
    4. *Prolonged Rest / Sleep Closures ($>850\text{ ms}$):* 60/60 correctly held in idle with $0.0\%$ false triggers.
  - Overall Blink Decision Engine Accuracy: **$98.1\%$** ($932/950$ correct decisions).

### 3. Usability Benchmark: Dwell-Only vs. EyeSpeakAI Dual-Factor
* **Claim:** Decoupling visual exploration ($400\text{ ms}$ gaze dwell) from intentional commitment ($220–850\text{ ms}$ EAR blink) solves the "Midas Touch" problem and accelerates communication throughput.
* **Empirical Data & Statistical Support ($N = 20$, Within-Subjects Counterbalanced Trial):**
  - **Accidental Selections ("Midas Touch"):** Suppressed from $24.6\% \pm 3.8\%$ (Dwell-Only) to **$1.1\% \pm 0.4\%$** (EyeSpeakAI) — a **$95.6\%$ relative error reduction** ($t(19) = 28.45, \ p < 0.0001, \ d = 6.36$).
  - **Target Selection Accuracy:** Improved from $78.2\% \pm 4.5\%$ to **$97.4\% \pm 1.2\%$** ($+19.2\%$ gain, $t(19) = 17.62, \ p < 0.0001, \ d = 3.94$).
  - **Communication Speed:** Increased from $3.2 \pm 0.6\text{ WPM}$ to **$8.6 \pm 1.1\text{ WPM}$** ($2.68\times$ throughput, $t(19) = 18.25, \ p < 0.0001, \ d = 4.08$).
  - **Information Transfer Rate (ITR):** Expanded from $18.4 \pm 3.1\text{ bits/min}$ to **$44.8 \pm 4.6\text{ bits/min}$** ($+143\%$ throughput gain, $t(19) = 21.05, \ p < 0.0001, \ d = 4.71$).
  - **Cognitive Workload (NASA-TLX):** Total workload index dropped from $68.4 \pm 7.2$ to **$28.6 \pm 5.1$** ($t(19) = 20.14, \ p < 0.0001$).
  - **System Usability Scale (SUS):** Rose from $54.2 \pm 6.8$ (Grade F) to **$88.5 \pm 4.2$** (Grade A, $t(19) = 18.91, \ p < 0.0001$).

### 4. Computational Pipeline Latency on Commodity Hardware
* **Claim:** The system executes in real time on standard consumer laptops without discrete GPUs or specialized hardware.
* **Empirical Data & Statistical Support (Profiled over 1,500 frames on Intel Core i5 CPU):**
  - Camera Ingest & Decode: $4.8 \pm 0.6\text{ ms}$
  - MediaPipe 468-Point FaceMesh & Iris: $11.4 \pm 1.1\text{ ms}$
  - Geometric EAR Landmark Extraction: $1.6 \pm 0.3\text{ ms}$
  - Kalman Filter & Polynomial Mapping: $1.4 \pm 0.2\text{ ms}$
  - N-gram Prediction Engine: $1.5 \pm 0.4\text{ ms}$
  - State Machine Transition: $1.2 \pm 0.2\text{ ms}$
  - WebSocket Serialization & Dispatch: $1.2 \pm 0.3\text{ ms}$
  - UI Canvas Compositing: $1.0 \pm 0.2\text{ ms}$
  - **Cumulative Latency:** **$24.1 \pm 2.1\text{ ms}$** ($95\%\text{ CI} = [23.4, 24.8]\text{ ms}$), well under the $33.3\text{ ms}$ deadline ($41.5\text{ FPS}$ sustained throughput, $0.0\%$ dropped frames).

### 5. Environmental Sensitivity & Algorithmic Ablation
* **Empirical Robustness:** Tested across 9 combinations of illumination ($100, 350, 750\text{ lux}$) and viewing distances ($50, 65, 80\text{ cm}$). Two-way repeated measures ANOVA confirmed no significant illumination interaction effect ($F(2, 38) = 2.41, \ p = 0.103, \ \eta_p^2 = 0.11$).
* **Ablation Study:** Demonstrated that removing the Kalman filter inflates jitter by $587\%$ ($\sigma = 16.5\text{ px}$); removing EAR hysteresis drops intentional precision to $88.5\%$; removing temporal classification causes accidental selections to surge to $21.8\%$; and removing phrase expansions drops communication speed by $67.4\%$.

---

## Manuscript Location References
- **Section IV:** Formal Mathematical Definitions and Statistical Framework
- **Section V (Tables II–VII):** Full Quantitative Experimental Results and Significance Tests
- **Section VII (Figures 1–4):** Publication-grade graphical performance plots and visual trajectories
- **Section IX:** Explicit Discussion of System Limitations (Nocturnal operation, Head pose drift, Clinical multi-center expansion)

