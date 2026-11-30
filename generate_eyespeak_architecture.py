from pathlib import Path
import subprocess


WORKSPACE = Path(r"C:\Users\admin\Desktop\ppt\emoji")
SVG_PATH = WORKSPACE / "eyespeakai_system_architecture.svg"
HTML_PATH = WORKSPACE / "render_eyespeakai_architecture.html"
PNG_PATH = WORKSPACE / "eyespeakai_system_architecture.png"

svg = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1480" height="760" viewBox="0 0 1480 760">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#263238"/>
    </marker>
    <style>
      .panel { fill:#f7f9fa; stroke:#8a969c; stroke-width:2; }
      .box { fill:#ffffff; stroke:#263238; stroke-width:2.2; rx:8; ry:8; }
      .title { fill:#263238; font-family:"Times New Roman",serif; font-size:17px; font-weight:bold; }
      .main { fill:#263238; font-family:"Times New Roman",serif; font-size:20px; font-weight:bold; text-anchor:middle; }
      .sub { fill:#263238; font-family:"Times New Roman",serif; font-size:15px; text-anchor:middle; }
      .line { fill:none; stroke:#263238; stroke-width:2.2; marker-end:url(#arrow); }
      .caption { fill:#263238; font-family:"Times New Roman",serif; font-size:25px; font-weight:bold; text-anchor:middle; }
    </style>
  </defs>

  <rect width="1480" height="760" fill="#ffffff"/>

  <rect class="panel" x="75" y="25" width="1330" height="155"/>
  <text class="title" x="95" y="50">TOP LAYER - PRESENTATION LAYER</text>

  <rect class="box" x="155" y="65" width="300" height="92"/>
  <text class="main" x="305" y="102">Patient Interface</text>
  <text class="sub" x="305" y="126">Gaze Board | Blink Selection | TTS</text>
  <text class="sub" x="305" y="147">Text Entry | Emergency SOS</text>

  <rect class="box" x="590" y="65" width="300" height="92"/>
  <text class="main" x="740" y="102">Caregiver Dashboard</text>
  <text class="sub" x="740" y="126">Messages | Alerts | Telemetry</text>
  <text class="sub" x="740" y="147">Emergency Notification</text>

  <rect class="box" x="1025" y="65" width="300" height="92"/>
  <text class="main" x="1175" y="102">Administrator Module</text>
  <text class="sub" x="1175" y="126">User Management | Reports</text>
  <text class="sub" x="1175" y="147">System Configuration</text>

  <rect class="panel" x="75" y="205" width="1330" height="330"/>
  <text class="title" x="95" y="230">MIDDLE LAYER - APPLICATION AND LOGIC LAYER</text>

  <rect class="box" x="520" y="255" width="440" height="70"/>
  <text class="main" x="740" y="298">FastAPI Backend / REST API</text>

  <rect class="box" x="105" y="390" width="210" height="92"/>
  <text class="main" x="210" y="428">Camera Ingestion</text>
  <text class="sub" x="210" y="452">Webcam Frame Capture</text>

  <rect class="box" x="365" y="390" width="210" height="92"/>
  <text class="main" x="470" y="428">Gaze Tracking</text>
  <text class="sub" x="470" y="452">MediaPipe Iris Detection</text>

  <rect class="box" x="625" y="390" width="210" height="92"/>
  <text class="main" x="730" y="428">Blink Detection</text>
  <text class="sub" x="730" y="452">EAR Classification</text>

  <rect class="box" x="885" y="390" width="210" height="92"/>
  <text class="main" x="990" y="428">Selection Module</text>
  <text class="sub" x="990" y="452">Dwell | Blink Confirmation</text>

  <rect class="box" x="1145" y="390" width="210" height="92"/>
  <text class="main" x="1250" y="428">Communication</text>
  <text class="sub" x="1250" y="452">Text Prediction | TTS</text>

  <path class="line" d="M305 157 L305 255 L520 290"/>
  <path class="line" d="M740 157 L740 255"/>
  <path class="line" d="M1175 157 L1175 255 L960 290"/>

  <path class="line" d="M520 290 L210 390"/>
  <path class="line" d="M960 290 L1250 390"/>

  <path class="line" d="M315 436 L365 436"/>
  <path class="line" d="M575 436 L625 436"/>
  <path class="line" d="M835 436 L885 436"/>
  <path class="line" d="M1095 436 L1145 436"/>

  <rect class="panel" x="75" y="560" width="1330" height="155"/>
  <text class="title" x="95" y="585">BOTTOM LAYER - DATA LAYER</text>

  <ellipse cx="740" cy="650" rx="300" ry="48" fill="#ffffff" stroke="#263238" stroke-width="2.2"/>
  <rect x="440" y="650" width="600" height="48" fill="#ffffff" stroke="#263238" stroke-width="2.2"/>
  <path d="M440 650 A300 48 0 0 0 1040 650" fill="#ffffff" stroke="#263238" stroke-width="2.2"/>
  <text class="main" x="740" y="677">SQLite Database</text>
  <text class="sub" x="740" y="688">Users | Calibration | Messages | Gaze Logs | Alerts</text>

  <path class="line" d="M740 325 L740 560"/>
  <path class="line" d="M740 560 L740 602"/>

  <text class="caption" x="740" y="742">Figure 7.1 - System Architecture</text>
</svg>
'''

SVG_PATH.write_text(svg, encoding="utf-8")

html = f'''<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
html,body {{ margin:0; padding:0; background:#ffffff; overflow:hidden; }}
body {{ width:1480px; height:760px; }}
svg {{ display:block; width:1480px; height:760px; }}
</style>
</head>
<body>
{svg}
</body>
</html>
'''
HTML_PATH.write_text(html, encoding="utf-8")

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
command = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--force-device-scale-factor=1",
    "--window-size=1480,760",
    "--hide-scrollbars",
    f"--screenshot={PNG_PATH}",
    HTML_PATH.resolve().as_uri(),
]

result = subprocess.run(command, capture_output=True, text=True)
if result.returncode != 0:
    raise RuntimeError(result.stderr or "Chrome rendering failed")
print(PNG_PATH)
