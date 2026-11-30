import subprocess
import os

svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1560 760" width="1560" height="760">
  <defs>
    <!-- Arrowhead markers -->
    <marker id="arrow-right" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#000000" />
    </marker>
    <marker id="arrow-down" viewBox="0 0 10 10" refX="5" refY="8" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 1.5 0 L 5 8 L 8.5 0 z" fill="#000000" />
    </marker>
    <marker id="arrow-left" viewBox="0 0 10 10" refX="2" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 8 1.5 L 0 5 L 8 8.5 z" fill="#000000" />
    </marker>
    <style>
      .box {
        fill: #ffffff;
        stroke: #000000;
        stroke-width: 2.2px;
        rx: 10px;
        ry: 10px;
      }
      .line {
        stroke: #000000;
        stroke-width: 2.2px;
        fill: none;
      }
      .text-main {
        font-family: "Times New Roman", Times, "Nimbus Roman No9 L", serif;
        font-size: 20px;
        fill: #000000;
        text-anchor: middle;
        dominant-baseline: central;
      }
      .text-title {
        font-family: "Times New Roman", Times, "Nimbus Roman No9 L", serif;
        font-size: 23px;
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

  <!-- ========================================== -->
  <!-- LEFT WORKFLOW: End-to-End System Pipeline  -->
  <!-- ========================================== -->

  <!-- ROW 1 (Left to Right) -->
  <!-- Box 1: Webcam Input -->
  <rect class="box" x="70" y="75" width="245" height="90" />
  <text class="text-main" x="192.5" y="108">Webcam Input</text>
  <text class="text-main" x="192.5" y="134">(Real-Time Video)</text>

  <!-- Arrow 1 -> 2 -->
  <line class="line" x1="315" y1="120" x2="368" y2="120" marker-end="url(#arrow-right)" />

  <!-- Box 2: Face & Eye Detection -->
  <rect class="box" x="370" y="75" width="245" height="90" />
  <text class="text-main" x="492.5" y="108">Face and Eye Detection</text>
  <text class="text-main" x="492.5" y="134">(Pre-processing)</text>

  <!-- Arrow 2 -> 3 -->
  <line class="line" x1="615" y1="120" x2="668" y2="120" marker-end="url(#arrow-right)" />

  <!-- Box 3: Gaze Tracking -->
  <rect class="box" x="670" y="75" width="245" height="90" />
  <text class="text-main" x="792.5" y="108">Gaze Tracking</text>
  <text class="text-main" x="792.5" y="134">(Option Highlighting)</text>

  <!-- DOWNWARD ARROW: Box 3 to Box 4 -->
  <line class="line" x1="792.5" y1="165" x2="792.5" y2="473" marker-end="url(#arrow-down)" />

  <!-- ROW 2 (Right to Left) -->
  <!-- Box 4: Blink Detection and Selection -->
  <rect class="box" x="670" y="475" width="245" height="90" />
  <text class="text-main" x="792.5" y="508">Blink Detection</text>
  <text class="text-main" x="792.5" y="534">and Selection</text>

  <!-- Arrow 4 -> 5 (pointing left) -->
  <line class="line" x1="670" y1="520" x2="617" y2="520" marker-end="url(#arrow-left)" />

  <!-- Box 5: Text Generation and Prediction -->
  <rect class="box" x="370" y="475" width="245" height="90" />
  <text class="text-main" x="492.5" y="508">Text Generation</text>
  <text class="text-main" x="492.5" y="534">and Prediction</text>

  <!-- Arrow 5 -> 6 (pointing left) -->
  <line class="line" x1="370" y1="520" x2="317" y2="520" marker-end="url(#arrow-left)" />

  <!-- Box 6: Speech Output -->
  <rect class="box" x="70" y="475" width="245" height="90" />
  <text class="text-main" x="192.5" y="508">Speech Output</text>
  <text class="text-main" x="192.5" y="534">(Text-to-Speech)</text>


  <!-- ========================================== -->
  <!-- RIGHT WORKFLOW: Vertical Processing Flow   -->
  <!-- ========================================== -->

  <!-- Right Box 1: Capture Video Frame -->
  <rect class="box" x="1040" y="75" width="450" height="74" />
  <text class="text-main" x="1265" y="101">Capture Video Frame</text>
  <text class="text-main" x="1265" y="125">from Webcam</text>

  <!-- Arrow 1 -> 2 -->
  <line class="line" x1="1265" y1="149" x2="1265" y2="177" marker-end="url(#arrow-down)" />

  <!-- Right Box 2: Detect Face and Eye Region -->
  <rect class="box" x="1040" y="179" width="450" height="74" />
  <text class="text-main" x="1265" y="216">Detect Face and Eye Region</text>

  <!-- Arrow 2 -> 3 -->
  <line class="line" x1="1265" y1="253" x2="1265" y2="281" marker-end="url(#arrow-down)" />

  <!-- Right Box 3: Track Gaze Position -->
  <rect class="box" x="1040" y="283" width="450" height="74" />
  <text class="text-main" x="1265" y="320">Track Gaze Position</text>

  <!-- Arrow 3 -> 4 -->
  <line class="line" x1="1265" y1="357" x2="1265" y2="385" marker-end="url(#arrow-down)" />

  <!-- Right Box 4: Detect Intentional Blink -->
  <rect class="box" x="1040" y="387" width="450" height="74" />
  <text class="text-main" x="1265" y="413">Detect Intentional Blink</text>
  <text class="text-main" x="1265" y="437">(Eye Aspect Ratio – EAR)</text>

  <!-- Arrow 4 -> 5 -->
  <line class="line" x1="1265" y1="461" x2="1265" y2="489" marker-end="url(#arrow-down)" />

  <!-- Right Box 5: Map to Interface Option -->
  <rect class="box" x="1040" y="491" width="450" height="74" />
  <text class="text-main" x="1265" y="517">Map to Interface Option</text>
  <text class="text-main" x="1265" y="541">and Confirm Selection</text>

  <!-- ========================================== -->
  <!-- CAPTION AT BOTTOM                          -->
  <!-- ========================================== -->
  <text class="text-title" x="780" y="665">
    <tspan class="caption-bold">Figure 1:</tspan> Methodology of the Proposed System.
  </text>
</svg>
'''

workspace_dir = r"c:\Users\admin\Desktop\ppt\emoji"
svg_path = os.path.join(workspace_dir, "methodology_flow_diagram.svg")
html_path = os.path.join(workspace_dir, "render_diagram.html")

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
    width: 1560px;
    height: 760px;
    overflow: hidden;
  }}
  svg {{
    width: 1560px;
    height: 760px;
  }}
</style>
</head>
<body>
{svg_content}
</body>
</html>'''

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

print("SVG and HTML generated successfully.")
