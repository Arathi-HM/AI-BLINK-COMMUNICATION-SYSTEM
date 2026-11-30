import subprocess
import os
import shutil

workspace_dir = r"c:\Users\admin\Desktop\ppt\emoji"
svg_path = os.path.join(workspace_dir, "sequence_diagram_eyespeakai_corrected.svg")
html_path = os.path.join(workspace_dir, "render_sequence_diagram_corrected.html")
png_path = os.path.join(workspace_dir, "sequence_diagram_eyespeakai_corrected.png")

svg_legacy_path = os.path.join(workspace_dir, "sequence_diagram_eyespeakai.svg")
html_legacy_path = os.path.join(workspace_dir, "render_sequence_diagram.html")
png_legacy_path = os.path.join(workspace_dir, "sequence_diagram_eyespeakai.png")

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# ==============================================================================
# Exact Horizontal Lifeline Coordinates (Canvas width = 2320 px, height = 1400 px):
# Left Margin Phase Boxes: x = 25 to 195 (width = 170 px)
# 1. Patient: 230
# 2. EyeSpeakAI Interface: 550
# 3. Gaze & Blink Detection: 870
# 4. Message & Speech Module: 1220
# 5. Database: 1530
# 6. Caregiver: 1830
# 7. Doctor: 2140
# ==============================================================================

svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2320 1400" width="2320" height="1400">
  <defs>
    <!-- Solid Request Arrowhead (Standard UML Synchronous Call: Filled Triangle) -->
    <marker id="arrow-solid" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#000000" />
    </marker>
    <!-- Dashed Response Arrowhead (Standard UML Reply Message: Open Arrowhead) -->
    <marker id="arrow-return" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
      <path d="M 1 1.5 L 8 5 L 1 8.5" fill="none" stroke="#000000" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
    </marker>

    <style>
      .canvas-border {
        fill: #ffffff;
        stroke: #000000;
        stroke-width: 2px;
      }
      .diagram-title {
        font-family: "Times New Roman", Times, serif;
        font-size: 24px;
        font-weight: bold;
        fill: #000000;
        text-anchor: middle;
      }
      .diagram-subtitle {
        font-family: "Times New Roman", Times, serif;
        font-size: 13px;
        font-style: italic;
        fill: #222222;
        text-anchor: middle;
      }
      .actor-line {
        stroke: #000000;
        stroke-width: 2px;
        fill: none;
      }
      .actor-head {
        fill: #ffffff;
        stroke: #000000;
        stroke-width: 2px;
      }
      .header-box {
        fill: #ffffff;
        stroke: #000000;
        stroke-width: 1.8px;
      }
      .db-cyl {
        fill: #ffffff;
        stroke: #000000;
        stroke-width: 1.8px;
      }
      .header-text-main {
        font-family: "Times New Roman", Times, serif;
        font-size: 15px;
        font-weight: bold;
        fill: #000000;
        text-anchor: middle;
      }
      .header-text-sub {
        font-family: "Times New Roman", Times, serif;
        font-size: 11px;
        fill: #222222;
        text-anchor: middle;
      }
      .lifeline {
        stroke: #000000;
        stroke-width: 1.2px;
        stroke-dasharray: 6, 5;
        fill: none;
      }
      .activation-bar {
        fill: #ffffff;
        stroke: #000000;
        stroke-width: 1.4px;
      }
      .msg-line {
        stroke: #000000;
        stroke-width: 1.4px;
        fill: none;
      }
      .msg-line-return {
        stroke: #000000;
        stroke-width: 1.4px;
        stroke-dasharray: 6, 4;
        fill: none;
      }
      .msg-text {
        font-family: "Times New Roman", Times, serif;
        font-size: 12px;
        font-weight: bold;
        fill: #000000;
        paint-order: stroke fill;
        stroke: #ffffff;
        stroke-width: 4px;
        stroke-linejoin: round;
      }
      .alt-box {
        fill: none;
        stroke: #000000;
        stroke-width: 1.3px;
        stroke-dasharray: 5, 4;
      }
      .alt-tab {
        fill: #ffffff;
        stroke: #000000;
        stroke-width: 1.3px;
      }
      .alt-tab-text {
        font-family: "Times New Roman", Times, serif;
        font-size: 11px;
        font-weight: bold;
        fill: #000000;
        text-anchor: middle;
      }
      .alt-cond {
        font-family: "Times New Roman", Times, serif;
        font-size: 11.5px;
        font-weight: bold;
        fill: #000000;
      }
      .alt-divider {
        stroke: #000000;
        stroke-width: 1.2px;
        stroke-dasharray: 4, 4;
        fill: none;
      }
      .phase-box {
        fill: #ffffff;
        stroke: #000000;
        stroke-width: 1.2px;
      }
      .phase-text {
        font-family: "Times New Roman", Times, serif;
        font-size: 10.5px;
        font-weight: bold;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        fill: #000000;
        text-anchor: middle;
      }
      .term-cross {
        stroke: #000000;
        stroke-width: 2px;
      }
    </style>
  </defs>

  <!-- Outer Canvas Border -->
  <rect x="15" y="15" width="2290" height="1370" class="canvas-border" />

  <!-- Diagram Title and Subtitle -->
  <text class="diagram-title" x="1160" y="46">UML Sequence Diagram: EyeSpeakAI Assistive Communication System</text>
  <text class="diagram-subtitle" x="1160" y="67">Chronological End-to-End Workflow: Authentication, Gaze Tracking, Blink Selection, AAC Composition, Persistence &amp; Clinical Telemetry</text>

  <!-- ======================================================== -->
  <!-- 7 PARTICIPANTS / LIFELINES HEADERS                       -->
  <!-- ======================================================== -->

  <!-- Participant 1: Patient (Stick figure + Box) -->
  <g transform="translate(230, 95)">
    <circle class="actor-head" cx="0" cy="-24" r="12" />
    <line class="actor-line" x1="0" y1="-12" x2="0" y2="12" />
    <line class="actor-line" x1="-15" y1="-4" x2="15" y2="-4" />
    <line class="actor-line" x1="0" y1="12" x2="-12" y2="34" />
    <line class="actor-line" x1="0" y1="12" x2="12" y2="34" />
    <rect class="header-box" x="-70" y="40" width="140" height="42" />
    <text class="header-text-main" x="0" y="58">Patient</text>
    <text class="header-text-sub" x="0" y="74">&laquo;Actor&raquo; (Locked-in User)</text>
  </g>

  <!-- Participant 2: EyeSpeakAI Interface (Box) -->
  <g transform="translate(550, 135)">
    <rect class="header-box" x="-115" y="0" width="230" height="42" />
    <text class="header-text-main" x="0" y="18">EyeSpeakAI Interface</text>
    <text class="header-text-sub" x="0" y="34">&laquo;Boundary&raquo; (Web / AAC Board UI)</text>
  </g>

  <!-- Participant 3: Gaze & Blink Detection (Box) -->
  <g transform="translate(870, 135)">
    <rect class="header-box" x="-120" y="0" width="240" height="42" />
    <text class="header-text-main" x="0" y="18">Gaze &amp; Blink Detection</text>
    <text class="header-text-sub" x="0" y="34">&laquo;Control&raquo; (MediaPipe + Kalman + EAR)</text>
  </g>

  <!-- Participant 4: Message & Speech Module (Box) -->
  <g transform="translate(1220, 135)">
    <rect class="header-box" x="-125" y="0" width="250" height="42" />
    <text class="header-text-main" x="0" y="18">Message &amp; Speech Module</text>
    <text class="header-text-sub" x="0" y="34">&laquo;Control&raquo; (MessageBuilder &amp; TTS)</text>
  </g>

  <!-- Participant 5: Database (Cylinder + Box) -->
  <g transform="translate(1530, 110)">
    <path class="db-cyl" d="M -35 10 L -35 30 A 35 8 0 0 0 35 30 L 35 10 Z" />
    <ellipse class="db-cyl" cx="0" cy="10" rx="35" ry="8" />
    <rect class="header-box" x="-80" y="40" width="160" height="42" />
    <text class="header-text-main" x="0" y="58">Database</text>
    <text class="header-text-sub" x="0" y="74">&laquo;Entity&raquo; (SQLite / SQLAlchemy)</text>
  </g>

  <!-- Participant 6: Caregiver (Stick figure + Box) -->
  <g transform="translate(1830, 95)">
    <circle class="actor-head" cx="0" cy="-24" r="12" />
    <line class="actor-line" x1="0" y1="-12" x2="0" y2="12" />
    <line class="actor-line" x1="-15" y1="-4" x2="15" y2="-4" />
    <line class="actor-line" x1="0" y1="12" x2="-12" y2="34" />
    <line class="actor-line" x1="0" y1="12" x2="12" y2="34" />
    <rect class="header-box" x="-80" y="40" width="160" height="42" />
    <text class="header-text-main" x="0" y="58">Caregiver</text>
    <text class="header-text-sub" x="0" y="74">&laquo;Actor&raquo; (Nurse / Family Member)</text>
  </g>

  <!-- Participant 7: Doctor (Stick figure + Box) -->
  <g transform="translate(2140, 95)">
    <circle class="actor-head" cx="0" cy="-24" r="12" />
    <line class="actor-line" x1="0" y1="-12" x2="0" y2="12" />
    <line class="actor-line" x1="-15" y1="-4" x2="15" y2="-4" />
    <line class="actor-line" x1="0" y1="12" x2="-12" y2="34" />
    <line class="actor-line" x1="0" y1="12" x2="12" y2="34" />
    <rect class="header-box" x="-80" y="40" width="160" height="42" />
    <text class="header-text-main" x="0" y="58">Doctor</text>
    <text class="header-text-sub" x="0" y="74">&laquo;Actor&raquo; (Clinician / Physician)</text>
  </g>

  <!-- ======================================================== -->
  <!-- VERTICAL LIFELINES                                       -->
  <!-- ======================================================== -->
  <line class="lifeline" x1="230" y1="177" x2="230" y2="1355" />
  <line class="lifeline" x1="550" y1="177" x2="550" y2="1355" />
  <line class="lifeline" x1="870" y1="177" x2="870" y2="1355" />
  <line class="lifeline" x1="1220" y1="177" x2="1220" y2="1355" />
  <line class="lifeline" x1="1530" y1="192" x2="1530" y2="1355" />
  <line class="lifeline" x1="1830" y1="177" x2="1830" y2="1355" />
  <line class="lifeline" x1="2140" y1="177" x2="2140" y2="1355" />

  <!-- Termination Crosses at Bottom (UML Standard) -->
  <g transform="translate(230, 1355)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>
  <g transform="translate(550, 1355)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>
  <g transform="translate(870, 1355)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>
  <g transform="translate(1220, 1355)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>
  <g transform="translate(1530, 1355)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>
  <g transform="translate(1830, 1355)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>
  <g transform="translate(2140, 1355)">
    <line class="term-cross" x1="-7" y1="-7" x2="7" y2="7" />
    <line class="term-cross" x1="-7" y1="7" x2="7" y2="-7" />
  </g>

  <!-- ======================================================== -->
  <!-- ACTIVATION BARS ON LIFELINES                             -->
  <!-- ======================================================== -->
  <!-- Patient activation bars -->
  <rect class="activation-bar" x="225" y="205" width="10" height="100" />
  <rect class="activation-bar" x="225" y="340" width="10" height="165" />
  <rect class="activation-bar" x="225" y="540" width="10" height="165" />
  <rect class="activation-bar" x="225" y="828" width="10" height="15" />
  <rect class="activation-bar" x="225" y="925" width="10" height="15" />

  <!-- EyeSpeakAI Interface activation bars -->
  <rect class="activation-bar" x="545" y="205" width="10" height="100" />
  <rect class="activation-bar" x="545" y="340" width="10" height="165" />
  <rect class="activation-bar" x="545" y="540" width="10" height="165" />
  <rect class="activation-bar" x="545" y="735" width="10" height="105" />
  <rect class="activation-bar" x="545" y="870" width="10" height="125" />
  <rect class="activation-bar" x="545" y="1050" width="10" height="115" />
  <rect class="activation-bar" x="545" y="1220" width="10" height="105" />

  <!-- Gaze & Blink Detection activation bars -->
  <rect class="activation-bar" x="865" y="368" width="10" height="107" />
  <rect class="activation-bar" x="865" y="598" width="10" height="77" />

  <!-- Message & Speech Module activation bars -->
  <rect class="activation-bar" x="1215" y="735" width="10" height="77" />
  <rect class="activation-bar" x="1215" y="870" width="10" height="40" />

  <!-- Database activation bars -->
  <rect class="activation-bar" x="1525" y="238" width="10" height="38" />
  <rect class="activation-bar" x="1525" y="952" width="10" height="40" />
  <rect class="activation-bar" x="1525" y="1250" width="10" height="42" />

  <!-- Caregiver activation bar -->
  <rect class="activation-bar" x="1825" y="1055" width="10" height="110" />

  <!-- Doctor activation bar -->
  <rect class="activation-bar" x="2135" y="1220" width="10" height="105" />


  <!-- ======================================================== -->
  <!-- 1. AUTHENTICATION & SESSION SETUP                        -->
  <!-- ======================================================== -->
  <rect class="phase-box" x="25" y="205" width="170" height="24" rx="3" />
  <text class="phase-text" x="110" y="221">1. Authentication</text>

  <!-- 1. Enter credentials (Email / Password / OTP) -->
  <line class="msg-line" x1="235" y1="215" x2="545" y2="215" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="248" y="209">1. Enter credentials (Email / Password / OTP)</text>

  <!-- 2. Verify credentials -->
  <line class="msg-line" x1="555" y1="242" x2="1525" y2="242" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="570" y="236">2. Query and verify patient credentials</text>

  <!-- 3. Return authentication result -->
  <line class="msg-line-return" x1="1525" y1="270" x2="555" y2="270" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="570" y="264">3. Return authenticated user &amp; role verification</text>

  <!-- 4. Display patient board -->
  <line class="msg-line-return" x1="545" y1="298" x2="235" y2="298" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="248" y="292">4. Initialize session &amp; display patient communication board</text>


  <!-- ======================================================== -->
  <!-- 2. EYE-GAZE TRACKING & FEATURE EXTRACTION                -->
  <!-- ======================================================== -->
  <rect class="phase-box" x="25" y="335" width="170" height="24" rx="3" />
  <text class="phase-text" x="110" y="351">2. Gaze Tracking</text>

  <!-- 5. Start camera capture session -->
  <line class="msg-line" x1="235" y1="345" x2="545" y2="345" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="248" y="339">5. Start webcam video capture session</text>

  <!-- 6. Stream video frames (30 FPS) -->
  <line class="msg-line" x1="555" y1="372" x2="865" y2="372" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="570" y="366">6. Stream live video frames (30 FPS)</text>

  <!-- 7. Extract 468 FaceMesh + Iris landmarks (Self-Call) -->
  <path class="msg-line" d="M 875 390 L 915 390 L 915 408 L 875 408" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="925" y="403">7. Extract 468 FaceMesh landmarks + 10 iris contours</text>

  <!-- 8. Polynomial mapping & 2D Kalman filter smoothing (Self-Call) -->
  <path class="msg-line" d="M 875 425 L 915 425 L 915 443 L 875 443" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="925" y="438">8. Map iris coordinates &amp; smooth gaze via 2D Kalman filter</text>

  <!-- 9. Return smoothed gaze coordinates -->
  <line class="msg-line-return" x1="865" y1="468" x2="555" y2="468" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="570" y="462">9. Return smoothed gaze screen coordinates (Xs, Ys)</text>

  <!-- 10. Render gaze reticle & highlight target card -->
  <line class="msg-line-return" x1="545" y1="496" x2="235" y2="496" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="248" y="490">10. Render real-time gaze reticle &amp; highlight focused card</text>


  <!-- ======================================================== -->
  <!-- 3. BLINK-BASED SELECTION (TWO-FACTOR VERIFICATION)       -->
  <!-- ======================================================== -->
  <rect class="phase-box" x="25" y="535" width="170" height="24" rx="3" />
  <text class="phase-text" x="110" y="551">3. Blink Selection</text>

  <!-- 11. Fixate gaze on communication card -->
  <line class="msg-line" x1="235" y1="545" x2="545" y2="545" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="248" y="539">11. Fixate gaze on target communication card (dwell &gt;= 400 ms)</text>

  <!-- 12. Card primed to READY state -->
  <line class="msg-line-return" x1="545" y1="572" x2="235" y2="572" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="248" y="566">12. Card primed to READY state (candidate lock feedback)</text>

  <!-- 13. Perform intentional blink -->
  <line class="msg-line" x1="235" y1="602" x2="865" y2="602" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="248" y="596">13. Perform intentional blink (captured by webcam)</text>

  <!-- 14. Compute EAR & classify duration (Self-Call) -->
  <path class="msg-line" d="M 875 620 L 915 620 L 915 638 L 875 638" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="925" y="633">14. Compute EAR &amp; verify intentional blink duration (220 ms &lt;= &Delta;t &lt;= 850 ms)</text>

  <!-- 15. Notify intentional blink selection event -->
  <line class="msg-line-return" x1="865" y1="668" x2="555" y2="668" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="570" y="662">15. Send confirmed intentional blink selection event</text>

  <!-- 16. Visual selection confirmation flash -->
  <line class="msg-line-return" x1="545" y1="696" x2="235" y2="696" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="248" y="690">16. Confirm selection with visual flash &amp; commit card</text>


  <!-- ======================================================== -->
  <!-- 4. AAC MESSAGE COMPOSITION                               -->
  <!-- ======================================================== -->
  <rect class="phase-box" x="25" y="730" width="170" height="24" rx="3" />
  <text class="phase-text" x="110" y="746">4. AAC Composition</text>

  <!-- 17. Append selected phrase / card token -->
  <line class="msg-line" x1="555" y1="740" x2="1215" y2="740" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="570" y="734">17. Append selected phrase / card token to message builder</text>

  <!-- 18. Update buffer & expand predictions (Self-Call) -->
  <path class="msg-line" d="M 1225 758 L 1265 758 L 1265 776 L 1225 776" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="1275" y="771">18. Update text buffer &amp; expand predictive suggestions</text>

  <!-- 19. Return composed sentence / buffer text -->
  <line class="msg-line-return" x1="1215" y1="805" x2="555" y2="805" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="570" y="799">19. Return composed sentence / buffer text</text>

  <!-- 20. Display updated sentence on communication board -->
  <line class="msg-line-return" x1="545" y1="833" x2="235" y2="833" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="248" y="827">20. Display updated sentence on patient communication board</text>


  <!-- ======================================================== -->
  <!-- 5. TEXT-TO-SPEECH OUTPUT & DATABASE PERSISTENCE          -->
  <!-- ======================================================== -->
  <rect class="phase-box" x="25" y="865" width="170" height="24" rx="3" />
  <text class="phase-text" x="110" y="881">5. Speech &amp; Storage</text>

  <!-- 21. Request vocalization (TTS trigger) -->
  <line class="msg-line" x1="555" y1="875" x2="1215" y2="875" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="570" y="869">21. Request vocalization (trigger Text-to-Speech synthesis)</text>

  <!-- 22. Return synthesized speech audio -->
  <line class="msg-line-return" x1="1215" y1="902" x2="555" y2="902" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="570" y="896">22. Return synthesized speech audio playback</text>

  <!-- 23. Vocalize speech aloud (English / Kannada / Hindi) -->
  <line class="msg-line" x1="545" y1="930" x2="235" y2="930" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="248" y="924">23. Vocalize speech aloud via audio output (English / Kannada / Hindi)</text>

  <!-- 24. Save message record, category, and timestamp -->
  <line class="msg-line" x1="555" y1="958" x2="1525" y2="958" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="570" y="952">24. Save communication message (raw text, category, timestamp, patient ID)</text>

  <!-- 25. Confirm record persisted in SQLite -->
  <line class="msg-line-return" x1="1525" y1="986" x2="555" y2="986" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="570" y="980">25. Confirm message record persisted successfully in SQLite</text>


  <!-- ======================================================== -->
  <!-- 6. CAREGIVER TELEMETRY (ALT COMBINED FRAGMENT)           -->
  <!-- ======================================================== -->
  <rect class="phase-box" x="25" y="1025" width="170" height="24" rx="3" />
  <text class="phase-text" x="110" y="1041">6. Caregiver Feed</text>

  <rect class="alt-box" x="515" y="1025" width="1360" height="150" rx="3" />
  <rect class="alt-tab" x="515" y="1025" width="48" height="22" rx="2" />
  <text class="alt-tab-text" x="539" y="1041">alt</text>

  <!-- Condition 1: Normal Message -->
  <text class="alt-cond" x="575" y="1041">[Normal Communication / Telemetry Feed]</text>

  <!-- 26. Broadcast message via WebSocket (telemetry feed) -->
  <line class="msg-line" x1="555" y1="1062" x2="1825" y2="1062" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="575" y="1056">26. Broadcast message selection via WebSocket (real-time telemetry feed update)</text>

  <!-- Alt Divider Line -->
  <line class="alt-divider" x1="515" y1="1092" x2="1875" y2="1092" />

  <!-- Condition 2: Emergency Alert -->
  <text class="alt-cond" x="575" y="1108">[Emergency Alert / Urgent Assistance]</text>

  <!-- 27. Broadcast emergency alert (audible siren & visual strobe) -->
  <line class="msg-line" x1="555" y1="1125" x2="1825" y2="1125" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="575" y="1119">27. Broadcast high-priority emergency alert (audible siren &amp; visual strobe)</text>

  <!-- 28. Caregiver acknowledgement for emergency alert -->
  <line class="msg-line" x1="1825" y1="1155" x2="555" y2="1155" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="575" y="1149">28. Acknowledge and silence emergency alert (POST /api/v1/emergency/acknowledge)</text>


  <!-- ======================================================== -->
  <!-- 7. DOCTOR HISTORICAL REPORTS & SESSION RETRIEVAL         -->
  <!-- ======================================================== -->
  <rect class="phase-box" x="25" y="1215" width="170" height="24" rx="3" />
  <text class="phase-text" x="110" y="1231">7. Doctor Review</text>

  <!-- 29. Doctor requests communication history & session reports -->
  <line class="msg-line" x1="2135" y1="1225" x2="555" y2="1225" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="570" y="1219">29. Request patient communication history and session reports (GET /api/v1/messages, /patient/all)</text>

  <!-- 30. Query communication records, blinks & session metrics -->
  <line class="msg-line" x1="555" y1="1255" x2="1525" y2="1255" marker-end="url(#arrow-solid)" />
  <text class="msg-text" x="570" y="1249">30. Query communication records, timestamps, total blinks, and session metrics</text>

  <!-- 31. Return historical records & session data -->
  <line class="msg-line-return" x1="1525" y1="1285" x2="555" y2="1285" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="570" y="1279">31. Return patient messages, blink counts, and historical session logs</text>

  <!-- 32. Display clinical history log, status charts & session reports -->
  <line class="msg-line-return" x1="555" y1="1315" x2="2135" y2="1315" marker-end="url(#arrow-return)" />
  <text class="msg-text" x="570" y="1309">32. Render clinical patient chart, communication history table, and session telemetry reports</text>

</svg>
'''

# 1. Write the perfected SVG file
with open(svg_path, "w", encoding="utf-8") as f:
    f.write(svg_content)
print(f"[OK] Written SVG to: {svg_path}")

# Write also to legacy svg path
with open(svg_legacy_path, "w", encoding="utf-8") as f:
    f.write(svg_content)
print(f"[OK] Synced SVG to: {svg_legacy_path}")

# 2. Prepare HTML wrapper for pixel-perfect headless rendering
html_content = f'''<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  html, body {{
    margin: 0;
    padding: 0;
    background: #ffffff;
    display: flex;
    justify-content: center;
    align-items: center;
    width: 2320px;
    height: 1400px;
    overflow: hidden;
  }}
  svg {{
    width: 2320px;
    height: 1400px;
    display: block;
  }}
</style>
</head>
<body>
{svg_content}
</body>
</html>'''

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

with open(html_legacy_path, "w", encoding="utf-8") as f:
    f.write(html_content)

# 3. Render high-resolution PNG using Google Chrome headless with device-scale-factor=2 (High-Res 300+ DPI print quality)
cmd = [
    CHROME,
    "--headless",
    "--disable-gpu",
    "--force-device-scale-factor=2",
    "--window-size=2320,1400",
    f"--screenshot={png_path}",
    f"file:///{html_path.replace(os.sep, '/')}"
]
print("Running Chrome headless to render high-resolution PNG...")
subprocess.run(cmd, check=True)
print(f"[OK] Generated high-resolution PNG successfully at: {png_path}")

# Copy to legacy png path as well
shutil.copyfile(png_path, png_legacy_path)
print(f"[OK] Synced PNG to: {png_legacy_path}")
