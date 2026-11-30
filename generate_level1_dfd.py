import subprocess
import os

workspace_dir = r"c:\Users\admin\Desktop\ppt\emoji"
svg_path = os.path.join(workspace_dir, "level1_dfd_eyespeakai.svg")
html_path = os.path.join(workspace_dir, "render_level1_dfd.html")
png_path = os.path.join(workspace_dir, "level1_dfd_eyespeakai.png")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1540 950" width="1540" height="950">
  <defs>
    <!-- Arrowhead markers -->
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#800000" />
    </marker>
    <marker id="arrow-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#1e3a8a" />
    </marker>

    <style>
      .entity-box {
        fill: #fffaed;
        stroke: #800000;
        stroke-width: 2.4px;
      }
      .process-circle {
        fill: #fffaed;
        stroke: #800000;
        stroke-width: 2.2px;
      }
      .datastore-box {
        fill: #f1f5f9;
        stroke: #334155;
        stroke-width: 2px;
      }
      .flow-line {
        stroke: #800000;
        stroke-width: 2px;
        fill: none;
      }
      .flow-line-blue {
        stroke: #1e3a8a;
        stroke-width: 2px;
        fill: none;
      }
      .entity-title {
        font-family: "Times New Roman", Times, serif;
        font-size: 21px;
        font-weight: bold;
        fill: #000000;
        text-anchor: middle;
      }
      .process-num {
        font-family: "Times New Roman", Times, serif;
        font-size: 16px;
        font-weight: bold;
        fill: #800000;
        text-anchor: middle;
      }
      .process-title {
        font-family: "Times New Roman", Times, serif;
        font-size: 17px;
        font-weight: bold;
        fill: #000000;
        text-anchor: middle;
      }
      .process-sub {
        font-family: "Times New Roman", Times, serif;
        font-size: 14px;
        fill: #222222;
        text-anchor: middle;
      }
      .datastore-title {
        font-family: "Times New Roman", Times, serif;
        font-size: 16px;
        font-weight: bold;
        fill: #1e293b;
        text-anchor: middle;
      }
      .flow-label {
        font-family: "Times New Roman", Times, serif;
        font-size: 14px;
        fill: #111111;
        text-anchor: middle;
      }
      .caption-text {
        font-family: "Times New Roman", Times, serif;
        font-size: 23px;
        font-weight: bold;
        fill: #111111;
        text-anchor: middle;
      }
    </style>
  </defs>

  <!-- Clean Canvas -->
  <rect width="100%" height="100%" fill="#ffffff" />

  <!-- ======================================================== -->
  <!-- EXTERNAL ENTITIES                                        -->
  <!-- ======================================================== -->
  <!-- Entity 1: Patient (Top Left) -->
  <rect class="entity-box" x="40" y="70" width="210" height="135" rx="4" />
  <text class="entity-title" x="145" y="125">Patient</text>
  <text class="entity-title" x="145" y="153">(Locked-in State)</text>

  <!-- Entity 2: Caregiver (Top Right) -->
  <rect class="entity-box" x="1270" y="70" width="220" height="135" rx="4" />
  <text class="entity-title" x="1380" y="125">Caregiver /</text>
  <text class="entity-title" x="1380" y="153">Medical Attendant</text>

  <!-- ======================================================== -->
  <!-- LEVEL 1 SUB-PROCESSES (Circles)                          -->
  <!-- ======================================================== -->

  <!-- Process 1.0: Video Capture & MediaPipe Landmarks -->
  <circle class="process-circle" cx="440" cy="135" r="75" />
  <text class="process-num" x="440" y="98">1.0</text>
  <text class="process-title" x="440" y="122">Video Capture &amp;</text>
  <text class="process-title" x="440" y="142">Landmark Extraction</text>
  <text class="process-sub" x="440" y="165">(MediaPipe FaceMesh)</text>

  <!-- Process 2.0: Gaze Estimation & Kalman Smoothing -->
  <circle class="process-circle" cx="810" cy="135" r="75" />
  <text class="process-num" x="810" y="98">2.0</text>
  <text class="process-title" x="810" y="122">Gaze Tracking &amp;</text>
  <text class="process-title" x="810" y="142">Kalman Smoothing</text>
  <text class="process-sub" x="810" y="165">(Adaptive 2D Filter)</text>

  <!-- Process 3.0: Blink Detection & EAR Verification -->
  <circle class="process-circle" cx="440" cy="410" r="75" />
  <text class="process-num" x="440" y="375">3.0</text>
  <text class="process-title" x="440" y="398">Blink Detection &amp;</text>
  <text class="process-title" x="440" y="418">EAR Classification</text>
  <text class="process-sub" x="440" y="440">(220 - 850 ms Window)</text>

  <!-- Process 4.0: Selection Coordinator (Two-Factor Logic) -->
  <circle class="process-circle" cx="810" cy="410" r="75" />
  <text class="process-num" x="810" y="375">4.0</text>
  <text class="process-title" x="810" y="398">Two-Factor Selection</text>
  <text class="process-title" x="810" y="418">Coordinator</text>
  <text class="process-sub" x="810" y="440">(Dwell Priming + Blink)</text>

  <!-- Process 5.0: Predictive NLP & Message Composition -->
  <circle class="process-circle" cx="810" cy="680" r="75" />
  <text class="process-num" x="810" y="645">5.0</text>
  <text class="process-title" x="810" y="668">Message Composition</text>
  <text class="process-title" x="810" y="688">&amp; Predictive Engine</text>
  <text class="process-sub" x="810" y="710">(Sub-2ms Next-Word)</text>

  <!-- Process 6.0: Speech Synthesis (TTS) & Telemetry Alert -->
  <circle class="process-circle" cx="1210" cy="680" r="75" />
  <text class="process-num" x="1210" y="645">6.0</text>
  <text class="process-title" x="1210" y="668">Multilingual TTS &amp;</text>
  <text class="process-title" x="1210" y="688">Caregiver Telemetry</text>
  <text class="process-sub" x="1210" y="710">(Voice &amp; WebSocket Alert)</text>

  <!-- ======================================================== -->
  <!-- DATA STORES (Open Rectangles)                            -->
  <!-- ======================================================== -->
  <!-- D1: Calibration & Gaze Polynomial Coeffs -->
  <g transform="translate(1015, 105)">
    <rect class="datastore-box" x="0" y="0" width="180" height="60" rx="3" />
    <line x1="0" y1="0" x2="0" y2="60" stroke="#334155" stroke-width="4" />
    <line x1="180" y1="0" x2="180" y2="60" stroke="#334155" stroke-width="4" />
    <text class="datastore-title" x="90" y="27">D1: Calibration Store</text>
    <text class="flow-label" x="90" y="47">(Polynomial &amp; Bounds)</text>
  </g>

  <!-- D2: AAC Board Matrix & Vocabulary -->
  <g transform="translate(1015, 380)">
    <rect class="datastore-box" x="0" y="0" width="180" height="60" rx="3" />
    <line x1="0" y1="0" x2="0" y2="60" stroke="#334155" stroke-width="4" />
    <line x1="180" y1="0" x2="180" y2="60" stroke="#334155" stroke-width="4" />
    <text class="datastore-title" x="90" y="27">D2: AAC Matrix Cards</text>
    <text class="flow-label" x="90" y="47">(Vocabulary &amp; Icons)</text>
  </g>

  <!-- D3: Database & Logs (SQLite) -->
  <g transform="translate(420, 650)">
    <rect class="datastore-box" x="0" y="0" width="190" height="60" rx="3" />
    <line x1="0" y1="0" x2="0" y2="60" stroke="#334155" stroke-width="4" />
    <line x1="190" y1="0" x2="190" y2="60" stroke="#334155" stroke-width="4" />
    <text class="datastore-title" x="95" y="27">D3: Database (SQLite)</text>
    <text class="flow-label" x="95" y="47">(Sessions &amp; Alert Logs)</text>
  </g>


  <!-- ======================================================== -->
  <!-- DATA FLOW ARROWS & LABELS                                -->
  <!-- ======================================================== -->

  <!-- 1. Patient -> 1.0 (Webcam Frames) -->
  <line class="flow-line" x1="250" y1="135" x2="363" y2="135" marker-end="url(#arrow)" />
  <text class="flow-label" x="307" y="115">Webcam Video</text>
  <text class="flow-label" x="307" y="157">(30 FPS Frames)</text>

  <!-- 2. 1.0 -> 2.0 (Iris & Facial Landmarks) -->
  <line class="flow-line" x1="515" y1="135" x2="733" y2="135" marker-end="url(#arrow)" />
  <text class="flow-label" x="624" y="115">Iris Coordinates &amp;</text>
  <text class="flow-label" x="624" y="157">Canthi Landmarks</text>

  <!-- 3. D1 -> 2.0 (Calibration Coeffs) -->
  <line class="flow-line" x1="1015" y1="135" x2="887" y2="135" marker-end="url(#arrow)" />
  <text class="flow-label" x="951" y="125">Calib Coeffs</text>

  <!-- 4. 1.0 -> 3.0 (Eyelid Landmarks) -->
  <line class="flow-line" x1="440" y1="210" x2="440" y2="333" marker-end="url(#arrow)" />
  <text class="flow-label" x="350" y="265">Ocular Eyelid</text>
  <text class="flow-label" x="350" y="285">Contour Points</text>

  <!-- 5. 2.0 -> 4.0 (Smoothed Gaze Screen Coordinates) -->
  <line class="flow-line" x1="810" y1="210" x2="810" y2="333" marker-end="url(#arrow)" />
  <text class="flow-label" x="725" y="265">Smoothed Gaze</text>
  <text class="flow-label" x="725" y="285">(Xs, Ys) Coordinates</text>

  <!-- 6. 3.0 -> 4.0 (Intentional Blink Confirmation) -->
  <line class="flow-line" x1="515" y1="410" x2="733" y2="410" marker-end="url(#arrow)" />
  <text class="flow-label" x="624" y="388">Intentional Blink</text>
  <text class="flow-label" x="624" y="430">Trigger Signal (B=1)</text>

  <!-- 7. D2 -> 4.0 (Card Bounding Boxes & Targets) -->
  <line class="flow-line" x1="1015" y1="410" x2="887" y2="410" marker-end="url(#arrow)" />
  <text class="flow-label" x="951" y="398">Card Target Bounds</text>

  <!-- 8. 4.0 -> Patient (Visual Feedback & Reticle) - Clean Corridor at y=520 -->
  <path class="flow-line" d="M 740 435 L 700 435 L 700 520 L 145 520 L 145 207" marker-end="url(#arrow)" />
  <text class="flow-label" x="420" y="508">Real-time Gaze Reticle &amp; Card Highlight Feedback</text>

  <!-- 9. 4.0 -> 5.0 (Confirmed Card Token) -->
  <line class="flow-line" x1="810" y1="485" x2="810" y2="603" marker-end="url(#arrow)" />
  <text class="flow-label" x="725" y="540">Confirmed Card</text>
  <text class="flow-label" x="725" y="560">Token / Command</text>

  <!-- 10. 5.0 -> D3 (Store Composed Message) -->
  <line class="flow-line" x1="735" y1="680" x2="612" y2="680" marker-end="url(#arrow)" />
  <text class="flow-label" x="674" y="668">Save Record</text>

  <!-- 11. 5.0 -> 6.0 (Composed Phrase / Emergency Alert) -->
  <line class="flow-line" x1="885" y1="680" x2="1133" y2="680" marker-end="url(#arrow)" />
  <text class="flow-label" x="1009" y="658">Composed Sentence /</text>
  <text class="flow-label" x="1009" y="698">Emergency Distress Signal</text>

  <!-- 12. 6.0 -> Patient (Audio Speech Output) - Clean Bottom Corridor at y=840 -->
  <path class="flow-line" d="M 1210 755 L 1210 840 L 90 840 L 90 207" marker-end="url(#arrow)" />
  <text class="flow-label" x="650" y="828">Synthesized Audio Speech Output (English / Kannada Voice via Edge-TTS / gTTS)</text>

  <!-- 13. 6.0 -> Caregiver (Telemetry & Alarms) - Clean Orthogonal Route -->
  <path class="flow-line" d="M 1285 680 L 1380 680 L 1380 207" marker-end="url(#arrow)" />
  <text class="flow-label" x="1445" y="435">WebSocket Alerts &amp;</text>
  <text class="flow-label" x="1445" y="455">Live Patient Telemetry</text>

  <!-- 14. Caregiver -> D1 (Settings / Calibration) -->
  <path class="flow-line-blue" d="M 1300 207 L 1300 240 L 1105 240 L 1105 167" marker-end="url(#arrow-blue)" />
  <text class="flow-label" x="1205" y="230" fill="#1e3a8a">Configuration &amp; Login</text>

  <!-- ==================== CAPTION ==================== -->
  <text class="caption-text" x="770" y="905">Fig 2: Level 1 DFD – Detailed Functional Architecture of EyeSpeakAI</text>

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
    background: #ffffff;
    display: flex;
    justify-content: center;
    align-items: center;
    width: 1540px;
    height: 950px;
    overflow: hidden;
  }}
  svg {{
    width: 1540px;
    height: 950px;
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
    "--window-size=1540,950",
    f"--screenshot={png_path}",
    f"file:///{html_path.replace(os.sep, '/')}"
]
subprocess.run(cmd, check=True)
print("Updated Level 1 DFD PNG successfully at:", png_path)
