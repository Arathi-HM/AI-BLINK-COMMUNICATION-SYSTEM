import subprocess
import os

workspace_dir = r"c:\Users\admin\Desktop\ppt\emoji"
svg_path = os.path.join(workspace_dir, "sequence_diagram_eyespeakai.svg")
html_path = os.path.join(workspace_dir, "render_sequence_diagram.html")
png_path = os.path.join(workspace_dir, "sequence_diagram_eyespeakai.png")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <defs>
    <!-- Arrowhead markers -->
    <marker id="arrow-solid" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#1e293b" />
    </marker>
    <marker id="arrow-return" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#475569" />
    </marker>
    <marker id="arrow-emergency" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#b91c1c" />
    </marker>

    <style>
      .slide-bg {
        fill: #fffaed;
      }
      .slide-border {
        fill: none;
        stroke: #800000;
        stroke-width: 2.5px;
      }
      .diagram-canvas {
        fill: #ffffff;
        stroke: #94a3b8;
        stroke-width: 1.5px;
      }
      .slide-title {
        font-family: "Times New Roman", Times, serif;
        font-size: 34px;
        font-weight: bold;
        fill: #000000;
      }
      .diagram-title {
        font-family: "Times New Roman", Times, serif;
        font-size: 23px;
        font-weight: bold;
        fill: #0f172a;
        text-anchor: middle;
      }
      .actor-line {
        stroke: #800000;
        stroke-width: 2.2px;
        fill: none;
      }
      .actor-head {
        fill: #fffaed;
        stroke: #800000;
        stroke-width: 2.2px;
      }
      .actor-label {
        font-family: "Times New Roman", Times, serif;
        font-size: 16.5px;
        font-weight: bold;
        fill: #000000;
        text-anchor: middle;
      }
      .actor-sub {
        font-family: "Times New Roman", Times, serif;
        font-size: 12.5px;
        fill: #475569;
        text-anchor: middle;
      }
      .comp-box {
        fill: #eff6ff;
        stroke: #1d4ed8;
        stroke-width: 1.8px;
        rx: 5px;
        ry: 5px;
      }
      .backend-box {
        fill: #f1f5f9;
        stroke: #334155;
        stroke-width: 1.8px;
        rx: 5px;
        ry: 5px;
      }
      .comp-label {
        font-family: "Times New Roman", Times, serif;
        font-size: 15.5px;
        font-weight: bold;
        fill: #0f172a;
        text-anchor: middle;
      }
      .comp-sub {
        font-family: "Times New Roman", Times, serif;
        font-size: 12px;
        fill: #475569;
        text-anchor: middle;
      }
      .lifeline {
        stroke: #94a3b8;
        stroke-width: 1.4px;
        stroke-dasharray: 5, 4;
        fill: none;
      }
      .activation-bar {
        fill: #ffffff;
        stroke: #475569;
        stroke-width: 1.3px;
      }
      .phase-line {
        stroke: #cbd5e1;
        stroke-width: 1.4px;
        fill: none;
      }
      .phase-rect {
        fill: #e0e7ff;
        stroke: #3b82f6;
        stroke-width: 1.4px;
        rx: 4px;
        ry: 4px;
      }
      .phase-text {
        font-family: "Times New Roman", Times, serif;
        font-size: 13.5px;
        font-weight: bold;
        fill: #1e3a8a;
        text-anchor: middle;
      }
      .msg-line {
        stroke: #1e293b;
        stroke-width: 1.5px;
        fill: none;
      }
      .msg-line-return {
        stroke: #475569;
        stroke-width: 1.4px;
        stroke-dasharray: 4, 3;
        fill: none;
      }
      .msg-line-emergency {
        stroke: #b91c1c;
        stroke-width: 1.6px;
        fill: none;
      }
      .msg-text {
        font-family: "Times New Roman", Times, serif;
        font-size: 12px;
        font-weight: 600;
        fill: #0f172a;
      }
      .msg-text-emergency {
        font-family: "Times New Roman", Times, serif;
        font-size: 12px;
        font-weight: bold;
        fill: #b91c1c;
      }
      .alt-box {
        fill: none;
        stroke: #64748b;
        stroke-width: 1.4px;
        stroke-dasharray: 5, 4;
      }
      .alt-tab {
        fill: #f1f5f9;
        stroke: #64748b;
        stroke-width: 1.4px;
      }
      .alt-tab-text {
        font-family: "Times New Roman", Times, serif;
        font-size: 11.5px;
        font-weight: bold;
        fill: #0f172a;
        text-anchor: middle;
      }
      .alt-cond {
        font-family: "Times New Roman", Times, serif;
        font-size: 12.5px;
        font-weight: bold;
        fill: #1e3a8a;
      }
      .alt-divider {
        stroke: #64748b;
        stroke-width: 1.4px;
        stroke-dasharray: 4, 4;
        fill: none;
      }
      .term-cross {
        stroke: #475569;
        stroke-width: 2px;
      }
    </style>
  </defs>

  <!-- ======================================================== -->
  <!-- 1. SLIDE BACKGROUND & BORDER                             -->
  <!-- ======================================================== -->
  <rect width="100%" height="100%" class="slide-bg" />
  <rect x="25" y="25" width="1870" height="1030" rx="8" class="slide-border" />

  <!-- Slide Header -->
  <text class="slide-title" x="65" y="68">Sequence Diagram:</text>

  <!-- ======================================================== -->
  <!-- 2. INNER WHITE DIAGRAM CANVAS                            -->
  <!-- ======================================================== -->
  <rect x="55" y="85" width="1810" height="955" rx="6" class="diagram-canvas" />

  <!-- Diagram Title -->
  <text class="diagram-title" x="960" y="116">EyeSpeakAI – Real-Time Assistive Communication &amp; Telemetry Sequence</text>

  <!-- ======================================================== -->
  <!-- 3. PARTICIPANTS / LIFELINES HEADERS                      -->
  <!-- ======================================================== -->

  <!-- Participant 1: Patient (Stick figure) -->
  <g transform="translate(160, 152)">
    <circle class="actor-head" cx="0" cy="-20" r="14" />
    <line class="actor-line" x1="0" y1="-6" x2="0" y2="24" />
    <line class="actor-line" x1="-18" y1="4" x2="18" y2="4" />
    <line class="actor-line" x1="0" y1="24" x2="-14" y2="52" />
    <line class="actor-line" x1="0" y1="24" x2="14" y2="52" />
    <text class="actor-label" x="0" y="74">Patient</text>
    <text class="actor-sub" x="0" y="90">(Locked-In User)</text>
  </g>

  <!-- Participant 2: Client Interface (Box) -->
  <g transform="translate(460, 148)">
    <rect class="comp-box" x="-90" y="0" width="180" height="54" />
    <text class="comp-label" x="0" y="24">Client Interface</text>
    <text class="comp-sub" x="0" y="42">(AAC Grid &amp; Reticle)</text>
  </g>

  <!-- Participant 3: Vision & Gaze Pipeline (Box) -->
  <g transform="translate(780, 148)">
    <rect class="comp-box" x="-105" y="0" width="210" height="54" />
    <text class="comp-label" x="0" y="24">Vision &amp; Gaze Pipeline</text>
    <text class="comp-sub" x="0" y="42">(MediaPipe, Kalman, EAR)</text>
  </g>

  <!-- Participant 4: Backend & Database (Box) -->
  <g transform="translate(1140, 148)">
    <rect class="backend-box" x="-105" y="0" width="210" height="54" />
    <text class="comp-label" x="0" y="24">Backend &amp; Database</text>
    <text class="comp-sub" x="0" y="42">(FastAPI &amp; SQLite DB)</text>
  </g>

  <!-- Participant 5: Caregiver (Stick figure) -->
  <g transform="translate(1480, 152)">
    <circle class="actor-head" cx="0" cy="-20" r="14" />
    <line class="actor-line" x1="0" y1="-6" x2="0" y2="24" />
    <line class="actor-line" x1="-18" y1="4" x2="18" y2="4" />
    <line class="actor-line" x1="0" y1="24" x2="-14" y2="52" />
    <line class="actor-line" x1="0" y1="24" x2="14" y2="52" />
    <text class="actor-label" x="0" y="74">Caregiver</text>
    <text class="actor-sub" x="0" y="90">(Nurse / Attendant)</text>
  </g>

  <!-- Participant 6: Doctor (Stick figure) -->
  <g transform="translate(1760, 152)">
    <circle class="actor-head" cx="0" cy="-20" r="14" />
    <line class="actor-line" x1="0" y1="-6" x2="0" y2="24" />
    <line class="actor-line" x1="-18" y1="4" x2="18" y2="4" />
    <line class="actor-line" x1="0" y1="24" x2="-14" y2="52" />
    <line class="actor-line" x1="0" y1="24" x2="14" y2="52" />
    <text class="actor-label" x="0" y="74">Doctor</text>
    <text class="actor-sub" x="0" y="90">(Clinician / Reviewer)</text>
  </g>

  <!-- ======================================================== -->
  <!-- 4. VERTICAL LIFELINES (Top y=245 to Bottom y=1020)       -->
  <!-- ======================================================== -->
  <line class="lifeline" x1="160" y1="245" x2="160" y2="1020" />
  <line class="lifeline" x1="460" y1="205" x2="460" y2="1020" />
  <line class="lifeline" x1="780" y1="205" x2="780" y2="1020" />
  <line class="lifeline" x1="1140" y1="205" x2="1140" y2="1020" />
  <line class="lifeline" x1="1480" y1="245" x2="1480" y2="1020" />
  <line class="lifeline" x1="1760" y1="245" x2="1760" y2="1020" />

  <!-- Termination 'X' at bottom of each lifeline -->
  <g transform="translate(160, 1020)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>
  <g transform="translate(460, 1020)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>
  <g transform="translate(780, 1020)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>
  <g transform="translate(1140, 1020)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>
  <g transform="translate(1480, 1020)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>
  <g transform="translate(1760, 1020)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>

  <!-- ======================================================== -->
  <!-- 5. ACTIVATION BARS ON LIFELINES                          -->
  <!-- ======================================================== -->
  <!-- Patient activation bars -->
  <rect class="activation-bar" x="156" y="270" width="8" height="120" />
  <rect class="activation-bar" x="156" y="490" width="8" height="175" />
  <rect class="activation-bar" x="156" y="775" width="8" height="85" />

  <!-- Client Interface activation bars -->
  <rect class="activation-bar" x="456" y="270" width="8" height="190" />
  <rect class="activation-bar" x="456" y="490" width="8" height="175" />
  <rect class="activation-bar" x="456" y="695" width="8" height="165" />

  <!-- Vision Pipeline activation bars -->
  <rect class="activation-bar" x="776" y="295" width="8" height="120" />
  <rect class="activation-bar" x="776" y="510" width="8" height="140" />

  <!-- Backend & Database activation bars -->
  <rect class="activation-bar" x="1136" y="315" width="8" height="35" />
  <rect class="activation-bar" x="1136" y="430" width="8" height="30" />
  <rect class="activation-bar" x="1136" y="695" width="8" height="195" />
  <rect class="activation-bar" x="1136" y="925" width="8" height="75" />

  <!-- Caregiver activation bars -->
  <rect class="activation-bar" x="1476" y="795" width="8" height="95" />
  <rect class="activation-bar" x="1476" y="925" width="8" height="25" />

  <!-- Doctor activation bars -->
  <rect class="activation-bar" x="1756" y="945" width="8" height="55" />


  <!-- ======================================================== -->
  <!-- PHASE 1: GAZE CALIBRATION & RETICLE SETUP                -->
  <!-- ======================================================== -->
  <line class="phase-line" x1="75" y1="248" x2="1845" y2="248" />
  <g transform="translate(960, 248)">
    <rect class="phase-rect" x="-155" y="-12" width="310" height="24" />
    <text class="phase-text" x="0" y="5">Phase 1: Gaze Calibration &amp; Reticle Setup</text>
  </g>

  <!-- 1. Position face in front of webcam -->
  <line class="msg-line" x1="164" y1="274" x2="456" y2="274" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="180" y="268">1. Position face in front of webcam (30 FPS)</text>

  <!-- 2. Stream video frame buffer -->
  <line class="msg-line" x1="464" y1="296" x2="776" y2="296" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="480" y="290">2. Stream video frame buffer for landmark analysis</text>

  <!-- 3. Check stored calibration polynomial -->
  <line class="msg-line" x1="464" y1="318" x2="1136" y2="318" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="520" y="312">3. Check stored calibration polynomial (GET /api/v1/calibration)</text>

  <!-- 4. Return saved calibration parameters / defaults -->
  <line class="msg-line-return" x1="1136" y1="338" x2="464" y2="338" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="550" y="333">4. Return saved calibration parameters / defaults</text>

  <!-- 5. Render 9-point fixation grid & live reticle -->
  <line class="msg-line" x1="456" y1="358" x2="164" y2="358" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="185" y="352">5. Render 9-point fixation grid &amp; live gaze reticle</text>

  <!-- 6. Fixate gaze on sequential points -->
  <line class="msg-line" x1="164" y1="378" x2="456" y2="378" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="180" y="372">6. Fixate gaze on 9 sequential calibration dots</text>

  <!-- 7. Extract iris vector offsets & fit polynomial (Self call) -->
  <path class="msg-line" d="M 784 390 L 825 390 L 825 406 L 784 406" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="835" y="402">7. Extract iris vector offsets &amp; fit polynomial model</text>

  <!-- 8. Store calibrated user profile -->
  <line class="msg-line" x1="464" y1="432" x2="1136" y2="432" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="535" y="426">8. Store calibrated user profile in SQLite table 'calibrations'</text>

  <!-- 9. Calibration profile committed -->
  <line class="msg-line-return" x1="1136" y1="452" x2="464" y2="452" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="650" y="447">9. Calibration profile committed (200 OK)</text>


  <!-- ======================================================== -->
  <!-- PHASE 2: DUAL-TRACKING & INTENTIONAL SELECTION           -->
  <!-- ======================================================== -->
  <line class="phase-line" x1="75" y1="468" x2="1845" y2="468" />
  <g transform="translate(960, 468)">
    <rect class="phase-rect" x="-165" y="-12" width="330" height="24" />
    <text class="phase-text" x="0" y="5">Phase 2: Dual-Tracking &amp; Intentional Selection</text>
  </g>

  <!-- 10. Fixate gaze on target AAC card -->
  <line class="msg-line" x1="164" y1="494" x2="456" y2="494" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="180" y="488">10. Fixate gaze on target AAC communication card</text>

  <!-- 11. Transmit raw eye region frames -->
  <line class="msg-line" x1="464" y1="514" x2="776" y2="514" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="480" y="508">11. Transmit raw eye region frames for feature extraction</text>

  <!-- 12. Filter jitter via 2D Kalman Filter (Self call) -->
  <path class="msg-line" d="M 784 522 L 825 522 L 825 538 L 784 538" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="835" y="534">12. Filter micro-saccadic jitter via 2D Adaptive Kalman Filter</text>

  <!-- 13. Return smoothed gaze coordinates (xk, yk) -->
  <line class="msg-line-return" x1="776" y1="556" x2="464" y2="556" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="485" y="550">13. Return smoothed gaze coordinates (x_k, y_k)</text>

  <!-- 14. Render animated dwell progress circle -->
  <line class="msg-line" x1="456" y1="576" x2="164" y2="576" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="175" y="570">14. Render animated dwell progress circle (0% &rarr; 100%)</text>

  <!-- 15. Execute deliberate eyelid closure -->
  <line class="msg-line" x1="164" y1="596" x2="456" y2="596" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="180" y="590">15. Execute deliberate eyelid closure (intentional blink)</text>

  <!-- 16. Compute EAR & validate duration (Self call) -->
  <path class="msg-line" d="M 784 606 L 825 606 L 825 622 L 784 622" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="835" y="618">16. Compute Eye Aspect Ratio (EAR) &amp; validate duration (220–850 ms)</text>

  <!-- 17. Emit voluntary blink trigger event -->
  <line class="msg-line-return" x1="776" y1="638" x2="464" y2="638" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="495" y="632">17. Emit voluntary blink trigger event</text>

  <!-- 18. Commit two-factor selection -->
  <line class="msg-line" x1="456" y1="656" x2="164" y2="656" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="180" y="650">18. Commit two-factor selection &amp; visually highlight AAC card</text>


  <!-- ======================================================== -->
  <!-- PHASE 3: MESSAGE PERSISTENCE & SPEECH SYNTHESIS          -->
  <!-- ======================================================== -->
  <line class="phase-line" x1="75" y1="675" x2="1845" y2="675" />
  <g transform="translate(960, 675)">
    <rect class="phase-rect" x="-170" y="-12" width="340" height="24" />
    <text class="phase-text" x="0" y="5">Phase 3: Message Persistence &amp; Speech Synthesis</text>
  </g>

  <!-- 19. Submit composed phrase token -->
  <line class="msg-line" x1="464" y1="700" x2="1136" y2="700" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="525" y="694">19. Submit composed phrase token (POST /api/v1/messages)</text>

  <!-- 20. Insert utterance record into SQLite (Self call) -->
  <path class="msg-line" d="M 1144 706 L 1185 706 L 1185 722 L 1144 722" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="1195" y="718">20. Insert utterance record into 'communication_messages'</text>


  <!-- ALT FRAGMENT BOX -->
  <rect class="alt-box" x="90" y="734" width="1740" height="152" rx="4" />
  <rect class="alt-tab" x="90" y="734" width="45" height="18" rx="2" />
  <text class="alt-tab-text" x="112" y="747">alt</text>

  <!-- Condition 1: Normal Communication -->
  <text class="alt-cond" x="145" y="749">[Normal Communication]</text>

  <!-- 21. Synthesize localized speech stream -->
  <line class="msg-line-return" x1="1136" y1="764" x2="464" y2="764" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="550" y="758">21. Synthesize localized speech stream (English / Kannada / Hindi)</text>

  <!-- 22. Vocalize synthesized phrase via speaker -->
  <line class="msg-line" x1="456" y1="782" x2="164" y2="782" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="175" y="776">22. Vocalize synthesized phrase aloud via bedside speaker</text>

  <!-- 23. Push live utterance via WebSocket -->
  <line class="msg-line" x1="1144" y1="800" x2="1476" y2="800" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="1170" y="794">23. Push live utterance via WebSocket (/ws/caregiver)</text>

  <!-- Alt Divider -->
  <line class="alt-divider" x1="90" y1="814" x2="1830" y2="814" />

  <!-- Condition 2: Emergency Alert Triggered -->
  <text class="alt-cond" x="145" y="828">[Emergency Alert Triggered]</text>

  <!-- 24. Broadcast visual strobe & high-decibel siren -->
  <line class="msg-line-emergency" x1="456" y1="846" x2="164" y2="846" marker-end="url(#arrow-emergency)" />
  <text class="msg-text-emergency" x="175" y="840">24. Broadcast visual screen strobe &amp; sound high-decibel acoustic siren</text>

  <!-- 25. Push urgent emergency alert banner & alarm -->
  <line class="msg-line-emergency" x1="1144" y1="864" x2="1476" y2="864" marker-end="url(#arrow-emergency)" />
  <text class="msg-text-emergency" x="1160" y="858">25. Push urgent emergency alert banner &amp; bedside distress alarm</text>

  <!-- 26. Acknowledge and silence distress alarm -->
  <line class="msg-line" x1="1476" y1="880" x2="1144" y2="880" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="1195" y="875">26. Acknowledge and silence distress alarm</text>


  <!-- ======================================================== -->
  <!-- PHASE 4: CAREGIVER TELEMETRY & CLINICAL REVIEW           -->
  <!-- ======================================================== -->
  <line class="phase-line" x1="75" y1="902" x2="1845" y2="902" />
  <g transform="translate(960, 902)">
    <rect class="phase-rect" x="-175" y="-12" width="350" height="24" />
    <text class="phase-text" x="0" y="5">Phase 4: Caregiver Telemetry &amp; Clinical Analytics</text>
  </g>

  <!-- 27. Stream live telemetry, gaze coordinates & selection feed -->
  <line class="msg-line" x1="1144" y1="928" x2="1476" y2="928" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="1160" y="922">27. Stream live telemetry, gaze reticle coordinates &amp; card selection feed</text>

  <!-- 28. Request longitudinal session logs & patient history -->
  <line class="msg-line" x1="1756" y1="950" x2="1144" y2="950" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="1230" y="944">28. Request longitudinal session logs &amp; patient history (GET /api/v1/sessions)</text>

  <!-- 29. Query SQLite tables 'sessions' & 'communication_messages' (Self call) -->
  <path class="msg-line" d="M 1144 958 L 1185 958 L 1185 974 L 1144 974" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="1195" y="970">29. Query SQLite tables 'sessions' &amp; 'communication_messages'</text>

  <!-- 30. Return interactive clinical charts, fatigue trend & analytics -->
  <line class="msg-line-return" x1="1144" y1="994" x2="1756" y2="994" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="1210" y="988">30. Return interactive clinical charts, fatigue trend curves &amp; analytics</text>

</svg>
'''

with open(svg_path, "w", encoding="utf-8") as f:
    f.write(svg_content)

html_content = f'''<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  html, body {{
    margin: 0;
    padding: 0;
    background: #fffaed;
    display: flex;
    justify-content: center;
    align-items: center;
    width: 1920px;
    height: 1080px;
    overflow: hidden;
  }}
  svg {{
    width: 1920px;
    height: 1080px;
  }}
</style>
</head>
<body>
{svg_content}
</body>
</html>'''

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

# Render to high-res PNG using Chrome
cmd = [
    CHROME,
    "--headless",
    "--disable-gpu",
    "--force-device-scale-factor=2",
    "--window-size=1920,1080",
    f"--screenshot={png_path}",
    f"file:///{html_path.replace(os.sep, '/')}"
]
subprocess.run(cmd, check=True)
print("Regenerated 100% spotless EyeSpeakAI Sequence Diagram PNG successfully at:", png_path)
