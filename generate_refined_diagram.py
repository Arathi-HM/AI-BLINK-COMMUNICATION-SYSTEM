import subprocess
import os

svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1480 580" width="1480" height="580">
  <defs>
    <!-- Universal precision arrowhead marker -->
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
      <path d="M 0 1.8 L 7.5 5 L 0 8.2 z" fill="#000000" />
    </marker>
    <style>
      .box {
        fill: #ffffff;
        stroke: #000000;
        stroke-width: 1.8px;
        rx: 8px;
        ry: 8px;
      }
      .line {
        stroke: #000000;
        stroke-width: 1.8px;
        fill: none;
      }
      .text-main {
        font-family: "Times New Roman", Times, "Nimbus Roman No9 L", Georgia, serif;
        font-size: 18.5px;
        fill: #000000;
        text-anchor: middle;
        dominant-baseline: central;
      }
      .caption-text {
        font-family: "Times New Roman", Times, "Nimbus Roman No9 L", Georgia, serif;
        font-size: 21px;
        fill: #000000;
        text-anchor: middle;
      }
      .caption-bold {
        font-weight: bold;
      }
    </style>
  </defs>

  <!-- Clean pure white background -->
  <rect width="100%" height="100%" fill="#ffffff" />

  <!-- ======================================================== -->
  <!-- LEFT FLOW: End-to-End Assistive Communication Workflow    -->
  <!-- ======================================================== -->

  <!-- ROW 1 (Left to Right) -->
  <!-- Box 1: Webcam Input -->
  <rect class="box" x="50" y="50" width="230" height="84" />
  <text class="text-main" x="165" y="81">Webcam Input</text>
  <text class="text-main" x="165" y="105">(Real-Time Video)</text>

  <!-- Arrow: Box 1 -> Box 2 -->
  <line class="line" x1="280" y1="92" x2="323" y2="92" marker-end="url(#arrow)" />

  <!-- Box 2: Face and Eye Detection -->
  <rect class="box" x="325" y="50" width="230" height="84" />
  <text class="text-main" x="440" y="81">Face and Eye Detection</text>
  <text class="text-main" x="440" y="105">(Pre-processing)</text>

  <!-- Arrow: Box 2 -> Box 3 -->
  <line class="line" x1="555" y1="92" x2="598" y2="92" marker-end="url(#arrow)" />

  <!-- Box 3: Gaze Tracking -->
  <rect class="box" x="600" y="50" width="230" height="84" />
  <text class="text-main" x="715" y="81">Gaze Tracking</text>
  <text class="text-main" x="715" y="105">(Option Highlighting)</text>

  <!-- DOWNWARD ARROW: Box 3 -> Box 4 -->
  <line class="line" x1="715" y1="134" x2="715" y2="390" marker-end="url(#arrow)" />

  <!-- ROW 2 (Right to Left) -->
  <!-- Box 4: Blink Detection and Selection -->
  <rect class="box" x="600" y="392" width="230" height="84" />
  <text class="text-main" x="715" y="423">Blink Detection</text>
  <text class="text-main" x="715" y="447">and Selection</text>

  <!-- Arrow: Box 4 -> Box 5 (pointing left) -->
  <line class="line" x1="600" y1="434" x2="557" y2="434" marker-end="url(#arrow)" />

  <!-- Box 5: Text Generation and Prediction -->
  <rect class="box" x="325" y="392" width="230" height="84" />
  <text class="text-main" x="440" y="423">Text Generation</text>
  <text class="text-main" x="440" y="447">and Prediction</text>

  <!-- Arrow: Box 5 -> Box 6 (pointing left) -->
  <line class="line" x1="325" y1="434" x2="282" y2="434" marker-end="url(#arrow)" />

  <!-- Box 6: Speech Output -->
  <rect class="box" x="50" y="392" width="230" height="84" />
  <text class="text-main" x="165" y="423">Speech Output</text>
  <text class="text-main" x="165" y="447">(Text-to-Speech)</text>

  <!-- ======================================================== -->
  <!-- RIGHT FLOW: Vertical Eye Detection & Selection Workflow  -->
  <!-- ======================================================== -->

  <!-- Right Box 1: Capture Video Frame from Webcam -->
  <rect class="box" x="920" y="50" width="510" height="66" />
  <text class="text-main" x="1175" y="73">Capture Video Frame</text>
  <text class="text-main" x="1175" y="95">from Webcam</text>

  <!-- Arrow 1 -> 2 -->
  <line class="line" x1="1175" y1="116" x2="1175" y2="138" marker-end="url(#arrow)" />

  <!-- Right Box 2: Detect Face and Eye Region -->
  <rect class="box" x="920" y="140" width="510" height="66" />
  <text class="text-main" x="1175" y="173">Detect Face and Eye Region</text>

  <!-- Arrow 2 -> 3 -->
  <line class="line" x1="1175" y1="206" x2="1175" y2="228" marker-end="url(#arrow)" />

  <!-- Right Box 3: Track Gaze Position -->
  <rect class="box" x="920" y="230" width="510" height="66" />
  <text class="text-main" x="1175" y="263">Track Gaze Position</text>

  <!-- Arrow 3 -> 4 -->
  <line class="line" x1="1175" y1="296" x2="1175" y2="318" marker-end="url(#arrow)" />

  <!-- Right Box 4: Detect Intentional Blink (EAR) -->
  <rect class="box" x="920" y="320" width="510" height="66" />
  <text class="text-main" x="1175" y="343">Detect Intentional Blink</text>
  <text class="text-main" x="1175" y="365">(Eye Aspect Ratio – EAR)</text>

  <!-- Arrow 4 -> 5 -->
  <line class="line" x1="1175" y1="386" x2="1175" y2="408" marker-end="url(#arrow)" />

  <!-- Right Box 5: Map to Interface Option and Confirm Selection -->
  <rect class="box" x="920" y="410" width="510" height="66" />
  <text class="text-main" x="1175" y="433">Map to Interface Option</text>
  <text class="text-main" x="1175" y="455">and Confirm Selection</text>

  <!-- ======================================================== -->
  <!-- CAPTION: Centered perfectly at the bottom                -->
  <!-- ======================================================== -->
  <text class="caption-text" x="740" y="535">
    <tspan class="caption-bold">Figure 1:</tspan> Methodology of the Proposed System.
  </text>
</svg>
'''

workspace_dir = r"c:\Users\admin\Desktop\ppt\emoji"
svg_path = os.path.join(workspace_dir, "methodology_flow_diagram.svg")
html_path = os.path.join(workspace_dir, "render_diagram.html")
png_path = os.path.join(workspace_dir, "methodology_flow_diagram.png")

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
    width: 1480px;
    height: 580px;
    overflow: hidden;
  }}
  svg {{
    width: 1480px;
    height: 580px;
  }}
</style>
</head>
<body>
{svg_content}
</body>
</html>'''

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
cmd = [
    CHROME,
    "--headless=new",
    "--disable-gpu",
    "--force-device-scale-factor=2",
    "--window-size=1480,580",
    "--hide-scrollbars",
    f"--screenshot={png_path}",
    f"file:///{html_path.replace(os.sep, '/')}"
]

res = subprocess.run(cmd, capture_output=True, text=True)
print("Return code:", res.returncode)
if os.path.exists(png_path):
    print("PNG generated successfully:", os.path.getsize(png_path), "bytes")
else:
    print("PNG generation failed:", res.stderr)
