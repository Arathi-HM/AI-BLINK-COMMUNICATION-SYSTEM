import subprocess
import os

workspace_dir = r"c:\Users\admin\Desktop\ppt\emoji"
svg_path = os.path.join(workspace_dir, "level0_dfd_eyespeakai.svg")
html_path = os.path.join(workspace_dir, "render_level0_dfd.html")
png_path = os.path.join(workspace_dir, "level0_dfd_eyespeakai.png")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1340 540" width="1340" height="540">
  <defs>
    <!-- Arrowhead markers -->
    <marker id="arrow-right" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1.5 L 8 5 L 0 8.5 z" fill="#800000" />
    </marker>
    <marker id="arrow-left" viewBox="0 0 10 10" refX="2" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 8 1.5 L 0 5 L 8 8.5 z" fill="#800000" />
    </marker>

    <style>
      .entity-box {
        fill: #fffaed;
        stroke: #800000;
        stroke-width: 2.2px;
      }
      .process-circle {
        fill: #fffaed;
        stroke: #800000;
        stroke-width: 2.5px;
      }
      .flow-line {
        stroke: #800000;
        stroke-width: 2.2px;
        fill: none;
      }
      .entity-text {
        font-family: "Times New Roman", Times, serif;
        font-size: 22px;
        font-weight: bold;
        fill: #000000;
        text-anchor: middle;
        dominant-baseline: central;
      }
      .process-text-title {
        font-family: "Times New Roman", Times, serif;
        font-size: 22px;
        font-weight: bold;
        fill: #000000;
        text-anchor: middle;
      }
      .process-text-sub {
        font-family: "Times New Roman", Times, serif;
        font-size: 19px;
        font-weight: bold;
        fill: #000000;
        text-anchor: middle;
      }
      .flow-text {
        font-family: "Times New Roman", Times, serif;
        font-size: 16px;
        fill: #111111;
        text-anchor: middle;
      }
      .caption-text {
        font-family: "Times New Roman", Times, serif;
        font-size: 23px;
        fill: #111111;
        text-anchor: middle;
      }
    </style>
  </defs>

  <!-- Clean Pure White Canvas -->
  <rect width="100%" height="100%" fill="#ffffff" />

  <!-- ==================== LEFT ENTITY ==================== -->
  <!-- Patient Box -->
  <rect class="entity-box" x="50" y="150" width="220" height="150" rx="3" ry="3" />
  <text class="entity-text" x="160" y="215">Patient</text>
  <text class="entity-text" x="160" y="244">(Locked-in State)</text>

  <!-- ==================== CENTER SYSTEM ==================== -->
  <!-- Process (0) Circle (cx=670, cy=225, rx=150, ry=125) -->
  <ellipse class="process-circle" cx="670" cy="225" rx="150" ry="125" />
  <text class="process-text-title" x="670" y="182">EyeSpeakAI</text>
  <text class="process-text-sub" x="670" y="210">Assistive Communication</text>
  <text class="process-text-sub" x="670" y="238">System</text>
  <text class="process-text-sub" x="670" y="270">(0)</text>

  <!-- ==================== RIGHT ENTITY ==================== -->
  <!-- Caregiver Box -->
  <rect class="entity-box" x="1070" y="150" width="220" height="150" rx="3" ry="3" />
  <text class="entity-text" x="1180" y="215">Caregiver /</text>
  <text class="entity-text" x="1180" y="244">Healthcare Staff</text>

  <!-- ==================== LEFT ARROWS & LABELS ==================== -->
  <!-- Top Arrow: Patient -> System (y=180) -->
  <!-- At y=180, dy=-45 -> (dx/150)^2 = 1 - (45/125)^2 = 1 - 0.1296 = 0.8704 -> dx = 140 -> boundary x = 670 - 140 = 530 -->
  <line class="flow-line" x1="270" y1="180" x2="528" y2="180" marker-end="url(#arrow-right)" />
  <text class="flow-text" x="398" y="142">Real-time Video / Eye Gaze</text>
  <text class="flow-text" x="398" y="165">Intentional Blinks / Selections</text>

  <!-- Bottom Arrow: System -> Patient (y=270) -->
  <!-- At y=270, dy=+45 -> boundary x = 670 - 140 = 530 -->
  <line class="flow-line" x1="530" y1="270" x2="272" y2="270" marker-end="url(#arrow-left)" />
  <text class="flow-text" x="398" y="297">Visual Gaze Feedback / AAC Board</text>
  <text class="flow-text" x="398" y="320">Vocalized Speech / Audio Feedback</text>

  <!-- ==================== RIGHT ARROWS & LABELS ==================== -->
  <!-- Top Arrow: System -> Caregiver (y=180) -->
  <!-- boundary x = 670 + 140 = 810 -->
  <line class="flow-line" x1="810" y1="180" x2="1068" y2="180" marker-end="url(#arrow-right)" />
  <text class="flow-text" x="940" y="142">Composed Phrases / Session Logs</text>
  <text class="flow-text" x="940" y="165">Emergency Alerts / Patient Status</text>

  <!-- Bottom Arrow: Caregiver -> System (y=270) -->
  <!-- boundary x = 670 + 140 = 810 -->
  <line class="flow-line" x1="1070" y1="270" x2="812" y2="270" marker-end="url(#arrow-left)" />
  <text class="flow-text" x="940" y="297">Account Login / Patient Profile</text>
  <text class="flow-text" x="940" y="320">Custom Phrases / Alert Acknowledgment</text>

  <!-- ==================== FIGURE CAPTION ==================== -->
  <text class="caption-text" x="670" y="485">Fig 1: Level 0 DFD – EyeSpeakAI Assistive Communication System</text>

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
    width: 1340px;
    height: 540px;
    overflow: hidden;
  }}
  svg {{
    width: 1340px;
    height: 540px;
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
    "--window-size=1340,540",
    f"--screenshot={png_path}",
    f"file:///{html_path.replace(os.sep, '/')}"
]
subprocess.run(cmd, check=True)
print("Updated Level 0 DFD PNG successfully at:", png_path)
