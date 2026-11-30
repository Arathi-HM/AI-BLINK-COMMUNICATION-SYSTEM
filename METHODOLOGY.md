# Section III: Methodology
## EyeSpeakAI: An AI-Powered Gaze & Intentional Blink Communication System for Locked-In Syndrome

---

### III. METHODOLOGY

The proposed EyeSpeakAI system follows a systematic and modular methodology to ensure efficient delivery of hands-free assistive communication, automated gaze tracking, intentional blink verification, and real-time caregiver notification. The methodology is divided into well-defined stages as described below.

**Step 1: User Registration and Clinical Authentication**  
Patients, caregivers, and clinicians register and log in to the EyeSpeakAI platform using secure authentication mechanisms (Email SMTP or Twilio SMS OTP). Role-based access control ensures that patients access the communication board directly, while caregivers and clinicians have access to monitoring dashboards and interaction telemetry.

**Step 2: Video Ingestion and Face Landmark Extraction**  
A monocular USB webcam captures real-time video frames at 30 FPS. The system utilizes Google’s MediaPipe FaceMesh to detect the patient’s face and extract 468 dense 3D facial landmarks alongside 10 dedicated iris contour landmarks in real time.

**Step 3: Eye Landmark Processing and EAR Calculation**  
The system extracts vertical and horizontal ocular landmarks to calculate the Eye Aspect Ratio (EAR) for both eyes. This scale-invariant metric continuously tracks eyelid aperture to monitor blink dynamics and distinguish between open and closed states.

**Step 4: Gaze Estimation and 2D Adaptive Kalman Smoothing**  
Relative iris-to-canthi displacement vectors are calculated and mapped to screen pixel coordinates using a calibrated 2nd-degree polynomial model. A 2D constant-velocity adaptive Kalman filter smooths the gaze trajectory, eliminating involuntary ocular tremor during fixation while maintaining quick pursuit response during saccades.

**Step 5: Gaze Dwell Target Priming**  
As the smoothed gaze cursor moves across the interface, the system determines collision with on-screen communication cards. When the user fixates on a specific card for at least 400 ms, the card enters a visually highlighted READY (primed) state.

**Step 6: Intentional Blink Detection and Selection Confirmation**  
To confirm selection, the system evaluates the duration of the eye closure (Delta_t). If the blink duration falls strictly within the intentional window (220 ms to 850 ms), the primed card is confirmed, while natural involuntary reflex blinks (less than 220 ms) and resting closures (greater than 850 ms) are automatically rejected.

**Step 7: Text Composition and Multilingual Speech Synthesis**  
Upon confirmed selection, the selected word, phrase, or emergency token is committed into the message buffer. An integrated predictive engine suggests subsequent words to accelerate sentence composition, and an offline Text-to-Speech (TTS) engine vocalizes the message in English or regional languages (such as Kannada).

**Step 8: Caregiver Telemetry and Emergency Dispatch**  
Patient interaction events, session duration, and composed phrases are continuously recorded and stored in the database. When an urgent assistance card is selected, the system instantly broadcasts high-priority visual strobe alerts and audible alarms to the caregiver dashboard via WebSockets. Below is a logical block diagram representing the workflow and architecture of the EyeSpeakAI system.

---

![Fig 1. Logical block diagram representing the workflow and architecture of the EyeSpeakAI system](figure1_logical_block_diagram.png)

**Fig 1. Logical block diagram representing the workflow and architecture of the EyeSpeakAI system**

---

### Algorithm for Two-Factor Gaze Selection and Intentional Blink Verification

**Input**
- Patient ID (P)
- Live Video Frames (Ft)
- Calibrated Polynomial Coefficients (Beta)
- Target Communication Cards (C1, C2, ..., CM)
- EAR Closed Threshold (EAR_th = 0.20)
- Intentional Blink Bounds (T_min = 220 ms, T_max = 850 ms)
- Dwell Priming Threshold (T_dwell = 400 ms)

**Output**
- Gaze Screen Position (Xs, Ys)
- Card Selection Status (Q)
- Composed Sentence (W)
- Speech Audio Token / Caregiver Alert

**Stepwise Algorithm**  
**Step 1:** Begin the tracking and selection process upon arrival of video frame Ft.  
**Step 2:** Extract 468 facial landmarks and 10 iris contour coordinates using MediaPipe.  
**Step 3:** Calculate normalized iris-to-canthi displacement (u, v) and compute raw screen coordinates (X_raw, Y_raw) using polynomial coefficients Beta.  
**Step 4:** Smooth raw coordinates using the 2D constant-velocity adaptive Kalman filter to produce (Xs, Ys).  
**Step 5:** Determine if (Xs, Ys) falls within any communication card Ck:  
&nbsp;&nbsp;&nbsp;&nbsp;a. If (Xs, Ys) is inside Ck, increment dwell timer: Tau_k = Tau_k + Delta_t.  
&nbsp;&nbsp;&nbsp;&nbsp;b. If Tau_k >= T_dwell, set Card Status = PRIMED.  
&nbsp;&nbsp;&nbsp;&nbsp;c. If (Xs, Ys) is not inside Ck, reset Tau_k = 0 and Card Status = IDLE.  
**Step 6:** Compute Eye Aspect Ratio (EAR) from eyelid landmarks.  
**Step 7:** Track eye closure duration Delta_t:  
&nbsp;&nbsp;&nbsp;&nbsp;a. If EAR <= EAR_th, record closure duration Delta_t.  
**Step 8:** If T_min <= Delta_t <= T_max, mark Blink Status as Qualified Intentional Blink (B = 1); else mark as Not Qualified (B = 0).  
**Step 9:** If Card Status == PRIMED and B == 1, then:  
&nbsp;&nbsp;&nbsp;&nbsp;a. Mark selection status as Qualified (Q = 1).  
&nbsp;&nbsp;&nbsp;&nbsp;b. Commit selected card value Ck into message buffer W.  
&nbsp;&nbsp;&nbsp;&nbsp;c. Trigger speech synthesis (TTS) and dispatch WebSocket alert if emergency card.  
&nbsp;&nbsp;&nbsp;&nbsp;d. Store transaction record in the database.  
**Step 10:** Else:  
&nbsp;&nbsp;&nbsp;&nbsp;a. Mark selection status as Not Qualified (Q = 0).  
&nbsp;&nbsp;&nbsp;&nbsp;b. Maintain tracking without altering message buffer.  
**Step 11:** Update patient display and caregiver dashboard with latest results.  
**Step 12:** End the process for current frame and loop to next.

---

### Mathematical Modeling

**1. Definition of Variables**  
Let:  
P = Patient ID  
p1, p2, p3, p4, p5, p6 = Eye contour landmark coordinates  
(u, v) = Normalized relative iris displacement  
(Xs, Ys) = Smoothed on-screen gaze coordinates (pixels)  
Tau = Fixation dwell duration on target card (ms)  
Delta_t = Eyelid closure duration (ms)  
EAR = Eye Aspect Ratio  
B = Intentional Blink Status  
Q = Selection Qualification Status  
W = Composed message string  

```text
        { 1, if Qualified (Selection Committed)
    Q = {
        { 0, if Not Qualified
```

**2. Eye Aspect Ratio (EAR) Function**  
Define the indicator function for eye openness:
```text
EAR = ( ||p2 - p6|| + ||p3 - p5|| ) / ( 2 * ||p1 - p4|| )   --- (1)
```

**3. Gaze Position Calculation**  
The polynomial mapping function calculates on-screen gaze coordinates from relative iris displacement:
```text
Xs = Beta_x0 + Beta_x1*u + Beta_x2*v + Beta_x3*u^2 + Beta_x4*v^2 + Beta_x5*u*v   --- (2)
Ys = Beta_y0 + Beta_y1*u + Beta_y2*v + Beta_y3*u^2 + Beta_y4*v^2 + Beta_y5*u*v   --- (3)
```

**4. Qualification Model (Two-Factor Selection)**  
```text
        { 1, if Tau >= 400 ms and 220 ms <= Delta_t <= 850 ms
    Q = {                                                       --- (4)
        { 0, otherwise
```

**5. Message Generation and Vocalization Function**  
Define the Selection Execution Function:
```text
            { Generate_Output(P, Ck, W, Date), if Q = 1
    C(P) =  {                                                   --- (5)
            { Empty,                           if Q = 0
```

**6. Database Storage Model**  
Patient Interaction Record:
```text
D = {P, (Xs, Ys), EAR, Delta_t, Q, Date}
```
If Q = 1, communication metadata is stored as:
```text
M = {P, Message_ID, Ck, W, Date}
```

**7. Complete System Model**  
The overall system can be represented as a function:
```text
F(P, Ft, Beta, Ck) -> ((Xs, Ys), Q, W, C)
```
Where:  
Input: (P, Ft, Beta, Ck)  
Output: ((Xs, Ys), Q, W, C)  

**8. Decision Boundary Representation**  
Selection Decision Boundaries:
```text
Region 1 (Pass / Selection Confirmed): 220 ms <= Delta_t <= 850 ms and Tau >= 400 ms   --- (6)
Region 2 (Fail / Reflex or Noise):     Delta_t < 220 ms or Delta_t > 850 ms            --- (7)
```
