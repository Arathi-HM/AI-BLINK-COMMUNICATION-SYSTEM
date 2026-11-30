import subprocess
import os

workspace_dir = r"c:\Users\admin\Desktop\ppt\emoji"
svg_path = os.path.join(workspace_dir, "use_case_diagram_eyespeakai.svg")
html_path = os.path.join(workspace_dir, "render_use_case.html")
png_path = os.path.join(workspace_dir, "use_case_diagram_eyespeakai.png")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1020" width="1600" height="1020">
  <defs>
    <!-- Arrowhead markers -->
    <marker id="arrow-dash" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#475569" />
    </marker>

    <style>
      .system-box {
        fill: #fafbfc;
        stroke: #334155;
        stroke-width: 2.5px;
        rx: 8px;
        ry: 8px;
      }
      .usecase-oval {
        fill: #fffaed;
        stroke: #800000;
        stroke-width: 2.2px;
      }
      .usecase-sub-oval {
        fill: #f8fafc;
        stroke: #475569;
        stroke-width: 1.8px;
      }
      .assoc-line {
        stroke: #1e293b;
        stroke-width: 2px;
        fill: none;
      }
      .include-line {
        stroke: #475569;
        stroke-width: 1.6px;
        stroke-dasharray: 5, 4;
        fill: none;
      }
      .actor-line {
        stroke: #800000;
        stroke-width: 2.4px;
        fill: none;
      }
      .actor-head {
        fill: #fffaed;
        stroke: #800000;
        stroke-width: 2.4px;
      }
      .actor-label {
        font-family: "Times New Roman", Times, serif;
        font-size: 19px;
        font-weight: bold;
        fill: #000000;
        text-anchor: middle;
      }
      .actor-sub {
        font-family: "Times New Roman", Times, serif;
        font-size: 15px;
        fill: #475569;
        text-anchor: middle;
      }
      .system-title {
        font-family: "Times New Roman", Times, serif;
        font-size: 24px;
        font-weight: bold;
        fill: #1e293b;
        text-anchor: middle;
      }
      .usecase-text {
        font-family: "Times New Roman", Times, serif;
        font-size: 15.5px;
        font-weight: bold;
        fill: #111111;
        text-anchor: middle;
      }
      .sub-text {
        font-family: "Times New Roman", Times, serif;
        font-size: 13.5px;
        fill: #334155;
        text-anchor: middle;
      }
      .include-label {
        font-family: "Times New Roman", Times, serif;
        font-size: 12.5px;
        font-style: italic;
        fill: #475569;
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
  <!-- SYSTEM BOUNDARY BOX                                      -->
  <!-- ======================================================== -->
  <rect class="system-box" x="290" y="45" width="1020" height="900" />
  <text class="system-title" x="800" y="85">EyeSpeakAI Assistive Communication System</text>

  <!-- ======================================================== -->
  <!-- ACTOR 1: PATIENT (Left Side)                             -->
  <!-- ======================================================== -->
  <g transform="translate(130, 440)">
    <!-- Head -->
    <circle class="actor-head" cx="0" cy="-60" r="22" />
    <!-- Body -->
    <line class="actor-line" x1="0" y1="-38" x2="0" y2="25" />
    <!-- Arms -->
    <line class="actor-line" x1="-32" y1="-15" x2="32" y2="-15" />
    <!-- Left Leg -->
    <line class="actor-line" x1="0" y1="25" x2="-25" y2="75" />
    <!-- Right Leg -->
    <line class="actor-line" x1="0" y1="25" x2="25" y2="75" />
    <!-- Text -->
    <text class="actor-label" x="0" y="105">Patient</text>
    <text class="actor-sub" x="0" y="127">(Locked-in State)</text>
  </g>

  <!-- ======================================================== -->
  <!-- ACTOR 2: CAREGIVER (Top Right)                           -->
  <!-- ======================================================== -->
  <g transform="translate(1460, 260)">
    <!-- Head -->
    <circle class="actor-head" cx="0" cy="-55" r="20" />
    <!-- Body -->
    <line class="actor-line" x1="0" y1="-35" x2="0" y2="22" />
    <!-- Arms -->
    <line class="actor-line" x1="-28" y1="-14" x2="28" y2="-14" />
    <!-- Left Leg -->
    <line class="actor-line" x1="0" y1="22" x2="-22" y2="68" />
    <!-- Right Leg -->
    <line class="actor-line" x1="0" y1="22" x2="22" y2="68" />
    <!-- Text -->
    <text class="actor-label" x="0" y="96">Caregiver</text>
    <text class="actor-sub" x="0" y="117">(Nurse / Family)</text>
  </g>

  <!-- ======================================================== -->
  <!-- ACTOR 3: DOCTOR (Bottom Right)                           -->
  <!-- ======================================================== -->
  <g transform="translate(1460, 710)">
    <!-- Head -->
    <circle class="actor-head" cx="0" cy="-55" r="20" />
    <!-- Body -->
    <line class="actor-line" x1="0" y1="-35" x2="0" y2="22" />
    <!-- Arms -->
    <line class="actor-line" x1="-28" y1="-14" x2="28" y2="-14" />
    <!-- Left Leg -->
    <line class="actor-line" x1="0" y1="22" x2="-22" y2="68" />
    <!-- Right Leg -->
    <line class="actor-line" x1="0" y1="22" x2="22" y2="68" />
    <!-- Text -->
    <text class="actor-label" x="0" y="96">Doctor</text>
    <text class="actor-sub" x="0" y="117">(Clinician / Attendant)</text>
  </g>

  <!-- ======================================================== -->
  <!-- USE CASES (INSIDE SYSTEM BOUNDARY)                       -->
  <!-- ======================================================== -->

  <!-- UC1: Gaze Calibration -->
  <ellipse class="usecase-oval" cx="500" cy="150" rx="150" ry="36" />
  <text class="usecase-text" x="500" y="146">Perform 9-Point</text>
  <text class="usecase-text" x="500" y="165">Gaze Calibration</text>

  <!-- UC2: Select Communication Card -->
  <ellipse class="usecase-oval" cx="510" cy="270" rx="160" ry="38" />
  <text class="usecase-text" x="510" y="265">Select AAC Communication Card</text>
  <text class="sub-text" x="510" y="285">(Gaze Dwell + Intentional Blink)</text>

  <!-- UC3 (Include): Smooth Gaze Trajectory -->
  <ellipse class="usecase-sub-oval" cx="890" cy="200" rx="145" ry="34" />
  <text class="usecase-text" x="890" y="196">Smooth Gaze Coordinates</text>
  <text class="sub-text" x="890" y="215">(2D Adaptive Kalman Filter)</text>

  <!-- UC4 (Include): Classify Intentional Blink -->
  <ellipse class="usecase-sub-oval" cx="890" cy="290" rx="145" ry="34" />
  <text class="usecase-text" x="890" y="286">Classify Intentional Blink</text>
  <text class="sub-text" x="890" y="305">(EAR Threshold 220–850 ms)</text>

  <!-- UC5: Compose Sentences & Phrases -->
  <ellipse class="usecase-oval" cx="510" cy="400" rx="155" ry="36" />
  <text class="usecase-text" x="510" y="396">Compose Phrases &amp; Messages</text>
  <text class="sub-text" x="510" y="416">(Needs, Food, Pain Severity)</text>

  <!-- UC6 (Extend): Predictive Chaining -->
  <ellipse class="usecase-sub-oval" cx="890" cy="400" rx="145" ry="34" />
  <text class="usecase-text" x="890" y="396">Predictive Next-Word Engine</text>
  <text class="sub-text" x="890" y="415">(Deterministic Sentence Rules)</text>

  <!-- UC7: Vocalize via Multilingual TTS -->
  <ellipse class="usecase-oval" cx="510" cy="530" rx="160" ry="38" />
  <text class="usecase-text" x="510" y="525">Vocalize Message via TTS</text>
  <text class="sub-text" x="510" y="546">(English / Kannada / Hindi Voice)</text>

  <!-- UC8: Trigger Emergency Distress Alert -->
  <ellipse class="usecase-oval" cx="510" cy="660" rx="160" ry="38" />
  <text class="usecase-text" x="510" y="655">Trigger Emergency Alert</text>
  <text class="sub-text" x="510" y="676">(Acoustic Alarm &amp; Strobe)</text>

  <!-- UC9: Switch Interface Language -->
  <ellipse class="usecase-oval" cx="500" cy="780" rx="150" ry="36" />
  <text class="usecase-text" x="500" y="776">Switch Language</text>
  <text class="sub-text" x="500" y="796">(English / Kannada / Hindi)</text>

  <!-- UC10: Caregiver Real-time Monitoring -->
  <ellipse class="usecase-oval" cx="1080" cy="510" rx="150" ry="38" />
  <text class="usecase-text" x="1080" y="505">Monitor Live Telemetry &amp;</text>
  <text class="usecase-text" x="1080" y="525">Patient Selection Feed</text>

  <!-- UC11: Acknowledge Emergency Alarm -->
  <ellipse class="usecase-oval" cx="1080" cy="620" rx="150" ry="36" />
  <text class="usecase-text" x="1080" y="615">Receive &amp; Acknowledge</text>
  <text class="usecase-text" x="1080" y="635">Emergency Alerts</text>

  <!-- UC12: Review Communication History -->
  <ellipse class="usecase-oval" cx="1080" cy="730" rx="155" ry="38" />
  <text class="usecase-text" x="1080" y="725">Review Chronological</text>
  <text class="usecase-text" x="1080" y="745">Communication History</text>

  <!-- UC13: Doctor Clinical Patient Chart -->
  <ellipse class="usecase-oval" cx="1080" cy="840" rx="150" ry="38" />
  <text class="usecase-text" x="1080" y="835">Inspect Clinical Chart &amp;</text>
  <text class="usecase-text" x="1080" y="855">Session Analytics</text>

  <!-- ======================================================== -->
  <!-- ASSOCIATIONS (SOLID LINES)                               -->
  <!-- ======================================================== -->

  <!-- Patient Associations -->
  <line class="assoc-line" x1="170" y1="410" x2="355" y2="160" />
  <line class="assoc-line" x1="170" y1="425" x2="355" y2="275" />
  <line class="assoc-line" x1="170" y1="440" x2="355" y2="400" />
  <line class="assoc-line" x1="170" y1="455" x2="355" y2="525" />
  <line class="assoc-line" x1="170" y1="475" x2="355" y2="655" />
  <line class="assoc-line" x1="170" y1="495" x2="355" y2="775" />

  <!-- Caregiver Associations -->
  <line class="assoc-line" x1="1420" y1="260" x2="1225" y2="505" />
  <line class="assoc-line" x1="1420" y1="275" x2="1225" y2="615" />
  <line class="assoc-line" x1="1420" y1="290" x2="1230" y2="725" />

  <!-- Doctor Associations -->
  <line class="assoc-line" x1="1420" y1="710" x2="1230" y2="735" />
  <line class="assoc-line" x1="1420" y1="725" x2="1225" y2="835" />

  <!-- ======================================================== -->
  <!-- INCLUDES & EXTENDS (DASHED ARROWS)                       -->
  <!-- ======================================================== -->

  <!-- UC2 includes UC3 (Smooth Gaze) -->
  <line class="include-line" x1="655" y1="245" x2="755" y2="215" marker-end="url(#arrow-dash)" />
  <text class="include-label" x="715" y="222">&lt;&lt;include&gt;&gt;</text>

  <!-- UC2 includes UC4 (Classify Blink) -->
  <line class="include-line" x1="665" y1="275" x2="745" y2="285" marker-end="url(#arrow-dash)" />
  <text class="include-label" x="705" y="295">&lt;&lt;include&gt;&gt;</text>

  <!-- UC5 extends UC6 (Predictive Chaining) -->
  <line class="include-line" x1="745" y1="400" x2="665" y2="400" marker-end="url(#arrow-dash)" />
  <text class="include-label" x="705" y="392">&lt;&lt;extend&gt;&gt;</text>

  <!-- UC8 triggers UC11 (Emergency alert links to caregiver alarm) -->
  <line class="include-line" x1="670" y1="655" x2="930" y2="630" marker-end="url(#arrow-dash)" />
  <text class="include-label" x="800" y="635">&lt;&lt;include&gt;&gt;</text>

  <!-- ======================================================== -->
  <!-- CAPTION                                                  -->
  <!-- ======================================================== -->
  <text class="caption-text" x="800" y="990">Fig 3: Use Case Diagram – EyeSpeakAI Assistive Communication System</text>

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
    width: 1600px;
    height: 1020px;
    overflow: hidden;
  }}
  svg {{
    width: 1600px;
    height: 1020px;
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
    "--window-size=1600,1020",
    f"--screenshot={png_path}",
    f"file:///{html_path.replace(os.sep, '/')}"
]
subprocess.run(cmd, check=True)
print("Generated Use Case Diagram PNG successfully at:", png_path)
