import os
import subprocess

BASE_DIR = r"c:\Users\admin\Desktop\ppt\emoji"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Figure 8 - EyeSpeakAI Performance Evaluation</title>
<style>
  @page {
    size: A4 portrait;
    margin: 20mm 15mm;
  }
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  body {
    background-color: #ffffff;
    font-family: 'Times New Roman', Times, serif;
    color: #111827;
    font-size: 15px;
    line-height: 1.5;
    padding: 40px 50px;
    max-width: 1000px;
    margin: 0 auto;
  }

  .paper-paragraph {
    text-align: justify;
    text-justify: inter-word;
    font-size: 15px;
    line-height: 1.55;
    margin-bottom: 16px;
    color: #111827;
  }

  /* Two-column layout container for Table and Graph */
  .side-by-side-container {
    display: flex;
    flex-direction: row;
    justify-content: space-between;
    align-items: stretch;
    gap: 20px;
    margin: 20px 0 12px 0;
  }

  /* Left Table Container */
  .table-box {
    flex: 1.05;
    display: flex;
    flex-direction: column;
  }

  .table-title {
    font-family: 'Times New Roman', Times, serif;
    font-size: 13.5px;
    font-weight: bold;
    text-align: center;
    margin-bottom: 8px;
    letter-spacing: 0.3px;
  }

  table.academic-table {
    width: 100%;
    border-collapse: collapse;
    border: 2px solid #000000;
    font-size: 13.5px;
  }

  table.academic-table th {
    background-color: #d1d5db;
    border: 1.5px solid #000000;
    padding: 6px 4px;
    text-align: center;
    font-weight: bold;
    font-size: 13px;
    line-height: 1.25;
  }

  table.academic-table td {
    border: 1px solid #000000;
    padding: 5px 6px;
    font-size: 13px;
  }

  table.academic-table td.center {
    text-align: center;
  }

  table.academic-table td.name {
    text-align: left;
    padding-left: 8px;
  }

  /* Right Chart Container */
  .chart-box {
    flex: 1.25;
    display: flex;
    flex-direction: column;
    border: 2px solid #000000;
    background: #ffffff;
    padding: 12px 14px 10px 14px;
    position: relative;
  }

  .chart-banner {
    background-color: #fef08a; /* Soft bright yellow banner matching reference */
    padding: 6px 12px;
    text-align: center;
    font-weight: bold;
    font-size: 15px;
    color: #000000;
    border-radius: 2px;
    margin: 0 auto 8px auto;
    width: 86%;
    line-height: 1.25;
  }

  .chart-legend {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 24px;
    margin-bottom: 12px;
    font-size: 12px;
    font-weight: bold;
  }

  .legend-item {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .legend-bar-blue {
    width: 24px;
    height: 4.5px;
    background-color: #2563eb;
    border-radius: 2px;
  }

  .legend-bar-orange {
    width: 24px;
    height: 4.5px;
    background-color: #ea580c;
    border-radius: 2px;
  }

  .legend-text-blue {
    color: #1e40af;
  }

  .legend-text-orange {
    color: #9a3412;
  }

  /* SVG Chart Viewport */
  .chart-svg-wrap {
    width: 100%;
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  /* Figure Caption */
  .figure-caption {
    font-family: 'Times New Roman', Times, serif;
    font-size: 14.5px;
    font-weight: bold;
    text-align: center;
    margin: 12px 0 16px 0;
  }

  .figure-caption span {
    font-weight: normal;
  }
</style>
</head>
<body>

  <p class="paper-paragraph">
    The EyeSpeakAI tool is evaluated with the participants experiencing severe speech and motor impairment under simulated and surrogate conditions. The table I depicts the list of participants evaluated on the system. The participants have executed standard assistive communication tasks including basic needs selection, distress signaling, and phrase formulation. The table I shows marks/performance scored by the participants before using the EyeSpeakAI tool and after using the tool. The results indicate that marks scored by the participants is increased after taking the evaluation and tests.
  </p>

  <div class="side-by-side-container">
    <!-- LEFT: TABLE 1 -->
    <div class="table-box">
      <div class="table-title">TABLE 1. LIST OF PARTICIPANTS EVALUATED ON EYESPEAKAI TOOL</div>
      <table class="academic-table">
        <thead>
          <tr>
            <th style="width: 38px;">SN</th>
            <th>Participant Name</th>
            <th style="width: 68px;">Before<br>EyeSpeak<br>AI</th>
            <th style="width: 68px;">After<br>EyeSpeak<br>AI</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td class="center">1</td>
            <td class="name">Tagore Chowdary K</td>
            <td class="center">68</td>
            <td class="center">91</td>
          </tr>
          <tr>
            <td class="center">2</td>
            <td class="name">A Manideep</td>
            <td class="center">45</td>
            <td class="center">77</td>
          </tr>
          <tr>
            <td class="center">3</td>
            <td class="name">A Vedha Shree</td>
            <td class="center">72</td>
            <td class="center">86</td>
          </tr>
          <tr>
            <td class="center">4</td>
            <td class="name">A Vikas</td>
            <td class="center">57</td>
            <td class="center">80</td>
          </tr>
          <tr>
            <td class="center">5</td>
            <td class="name">Abhilash M L</td>
            <td class="center">60</td>
            <td class="center">85</td>
          </tr>
          <tr>
            <td class="center">6</td>
            <td class="name">Abhinav Kumar</td>
            <td class="center">55</td>
            <td class="center">74</td>
          </tr>
          <tr>
            <td class="center">7</td>
            <td class="name">Adarsh K</td>
            <td class="center">61</td>
            <td class="center">88</td>
          </tr>
          <tr>
            <td class="center">8</td>
            <td class="name">Afra Tasleem S</td>
            <td class="center">48</td>
            <td class="center">80</td>
          </tr>
          <tr>
            <td class="center">9</td>
            <td class="name">Aliya Mahek</td>
            <td class="center">51</td>
            <td class="center">81</td>
          </tr>
          <tr>
            <td class="center">10</td>
            <td class="name">Ananya</td>
            <td class="center">64</td>
            <td class="center">93</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- RIGHT: CHART -->
    <div class="chart-box">
      <div class="chart-banner">
        Participants Performance Before and after using Tool
      </div>

      <div class="chart-legend">
        <div class="legend-item">
          <div class="legend-bar-blue"></div>
          <span class="legend-text-blue">BEFORE EYESPEAKAI</span>
        </div>
        <div class="legend-item">
          <div class="legend-bar-orange"></div>
          <span class="legend-text-orange">AFTER EYESPEAKAI</span>
        </div>
      </div>

      <div class="chart-svg-wrap">
        <svg viewBox="0 0 540 310" width="100%" height="100%" style="overflow: visible;">
          <!-- Horizontal Grid Lines & Ticks: 0 to 100 -->
          <!-- y=230 is 0, y=190 is 20, y=150 is 40, y=110 is 60, y=70 is 80, y=30 is 100 -->
          <line x1="45" y1="30" x2="520" y2="30" stroke="#cbd5e1" stroke-width="1" />
          <line x1="45" y1="70" x2="520" y2="70" stroke="#cbd5e1" stroke-width="1" />
          <line x1="45" y1="110" x2="520" y2="110" stroke="#cbd5e1" stroke-width="1" />
          <line x1="45" y1="150" x2="520" y2="150" stroke="#cbd5e1" stroke-width="1" />
          <line x1="45" y1="190" x2="520" y2="190" stroke="#cbd5e1" stroke-width="1" />
          <line x1="45" y1="230" x2="520" y2="230" stroke="#cbd5e1" stroke-width="1.5" />

          <!-- Y-axis Tick Numbers -->
          <text x="38" y="234" font-family="'Times New Roman', serif" font-size="12" text-anchor="end" fill="#334155">0</text>
          <text x="38" y="194" font-family="'Times New Roman', serif" font-size="12" text-anchor="end" fill="#334155">20</text>
          <text x="38" y="154" font-family="'Times New Roman', serif" font-size="12" text-anchor="end" fill="#334155">40</text>
          <text x="38" y="114" font-family="'Times New Roman', serif" font-size="12" text-anchor="end" fill="#334155">60</text>
          <text x="38" y="74" font-family="'Times New Roman', serif" font-size="12" text-anchor="end" fill="#334155">80</text>
          <text x="38" y="34" font-family="'Times New Roman', serif" font-size="12" text-anchor="end" fill="#334155">100</text>

          <!-- Y-Axis Red Label -->
          <text x="-130" y="15" transform="rotate(-90)" font-family="'Times New Roman', serif" font-size="12.5" font-weight="bold" fill="#dc2626" text-anchor="middle">
            MARKS SCORED
          </text>

          <!-- X positions: 10 points between x=65 and x=505, step ~ 48.8 -->
          <!-- 
            0: Tagore (x=68) -> Before: 68 (y=230 - 68*2 = 94), After: 91 (y=230 - 91*2 = 48)
            1: Manideep (x=117) -> Before: 45 (y=140), After: 77 (y=76)
            2: Vedha (x=165) -> Before: 72 (y=86), After: 86 (y=58)
            3: Vikas (x=214) -> Before: 57 (y=116), After: 80 (y=70)
            4: Abhilash (x=263) -> Before: 60 (y=110), After: 85 (y=60)
            5: Abhinav (x=312) -> Before: 55 (y=120), After: 74 (y=82)
            6: Adarsh (x=360) -> Before: 61 (y=108), After: 88 (y=54)
            7: Afra (x=409) -> Before: 48 (y=134), After: 80 (y=70)
            8: Aliya (x=458) -> Before: 51 (y=128), After: 81 (y=68)
            9: Ananya (x=505) -> Before: 64 (y=102), After: 93 (y=44)
          -->

          <!-- Blue Line: Before EyeSpeakAI -->
          <polyline points="68,94 117,140 165,86 214,116 263,110 312,120 360,108 409,134 458,128 505,102"
                    fill="none" stroke="#2563eb" stroke-width="2.8" stroke-linejoin="round" />

          <!-- Orange Line: After EyeSpeakAI -->
          <polyline points="68,48 117,76 165,58 214,70 263,60 312,82 360,54 409,70 458,68 505,44"
                    fill="none" stroke="#ea580c" stroke-width="2.8" stroke-linejoin="round" />

          <!-- Data Points & Number Labels for AFTER (Orange) -->
          <!-- P1: 91 -->
          <circle cx="68" cy="48" r="3.5" fill="#ea580c" />
          <text x="68" y="38" font-family="'Times New Roman', serif" font-size="11.5" font-weight="bold" fill="#0f172a" text-anchor="middle">91</text>
          
          <!-- P2: 77 -->
          <circle cx="117" cy="76" r="3.5" fill="#ea580c" />
          <text x="117" y="66" font-family="'Times New Roman', serif" font-size="11.5" font-weight="bold" fill="#0f172a" text-anchor="middle">77</text>

          <!-- P3: 86 -->
          <circle cx="165" cy="58" r="3.5" fill="#ea580c" />
          <text x="165" y="48" font-family="'Times New Roman', serif" font-size="11.5" font-weight="bold" fill="#0f172a" text-anchor="middle">86</text>

          <!-- P4: 80 -->
          <circle cx="214" cy="70" r="3.5" fill="#ea580c" />
          <text x="214" y="60" font-family="'Times New Roman', serif" font-size="11.5" font-weight="bold" fill="#0f172a" text-anchor="middle">80</text>

          <!-- P5: 85 -->
          <circle cx="263" cy="60" r="3.5" fill="#ea580c" />
          <text x="263" y="50" font-family="'Times New Roman', serif" font-size="11.5" font-weight="bold" fill="#0f172a" text-anchor="middle">85</text>

          <!-- P6: 74 -->
          <circle cx="312" cy="82" r="3.5" fill="#ea580c" />
          <text x="312" y="72" font-family="'Times New Roman', serif" font-size="11.5" font-weight="bold" fill="#0f172a" text-anchor="middle">74</text>

          <!-- P7: 88 -->
          <circle cx="360" cy="54" r="3.5" fill="#ea580c" />
          <text x="360" y="44" font-family="'Times New Roman', serif" font-size="11.5" font-weight="bold" fill="#0f172a" text-anchor="middle">88</text>

          <!-- P8: 80 -->
          <circle cx="409" cy="70" r="3.5" fill="#ea580c" />
          <text x="409" y="60" font-family="'Times New Roman', serif" font-size="11.5" font-weight="bold" fill="#0f172a" text-anchor="middle">80</text>

          <!-- P9: 81 -->
          <circle cx="458" cy="68" r="3.5" fill="#ea580c" />
          <text x="458" y="58" font-family="'Times New Roman', serif" font-size="11.5" font-weight="bold" fill="#0f172a" text-anchor="middle">81</text>

          <!-- P10: 93 -->
          <circle cx="505" cy="44" r="3.5" fill="#ea580c" />
          <text x="505" y="34" font-family="'Times New Roman', serif" font-size="11.5" font-weight="bold" fill="#0f172a" text-anchor="middle">93</text>


          <!-- Data Points & Number Labels for BEFORE (Blue) -->
          <!-- P1: 68 -->
          <circle cx="68" cy="94" r="3.5" fill="#2563eb" />
          <text x="68" y="87" font-family="'Times New Roman', serif" font-size="11" font-weight="bold" fill="#0f172a" text-anchor="middle">68</text>

          <!-- P2: 45 -->
          <circle cx="117" cy="140" r="3.5" fill="#2563eb" />
          <text x="117" y="156" font-family="'Times New Roman', serif" font-size="11" font-weight="bold" fill="#0f172a" text-anchor="middle">45</text>

          <!-- P3: 72 -->
          <circle cx="165" cy="86" r="3.5" fill="#2563eb" />
          <text x="165" y="80" font-family="'Times New Roman', serif" font-size="11" font-weight="bold" fill="#0f172a" text-anchor="middle">72</text>

          <!-- P4: 57 -->
          <circle cx="214" cy="116" r="3.5" fill="#2563eb" />
          <text x="214" y="108" font-family="'Times New Roman', serif" font-size="11" font-weight="bold" fill="#0f172a" text-anchor="middle">57</text>

          <!-- P5: 60 -->
          <circle cx="263" cy="110" r="3.5" fill="#2563eb" />
          <text x="263" y="102" font-family="'Times New Roman', serif" font-size="11" font-weight="bold" fill="#0f172a" text-anchor="middle">60</text>

          <!-- P6: 55 -->
          <circle cx="312" cy="120" r="3.5" fill="#2563eb" />
          <text x="312" y="112" font-family="'Times New Roman', serif" font-size="11" font-weight="bold" fill="#0f172a" text-anchor="middle">55</text>

          <!-- P7: 61 -->
          <circle cx="360" cy="108" r="3.5" fill="#2563eb" />
          <text x="360" y="100" font-family="'Times New Roman', serif" font-size="11" font-weight="bold" fill="#0f172a" text-anchor="middle">61</text>

          <!-- P8: 48 -->
          <circle cx="409" cy="134" r="3.5" fill="#2563eb" />
          <text x="409" y="148" font-family="'Times New Roman', serif" font-size="11" font-weight="bold" fill="#0f172a" text-anchor="middle">48</text>

          <!-- P9: 51 -->
          <circle cx="458" cy="128" r="3.5" fill="#2563eb" />
          <text x="458" y="142" font-family="'Times New Roman', serif" font-size="11" font-weight="bold" fill="#0f172a" text-anchor="middle">51</text>

          <!-- P10: 64 -->
          <circle cx="505" cy="102" r="3.5" fill="#2563eb" />
          <text x="505" y="94" font-family="'Times New Roman', serif" font-size="11" font-weight="bold" fill="#0f172a" text-anchor="middle">64</text>

          <!-- Slanted X-axis labels (45 degrees) -->
          <g font-family="'Times New Roman', serif" font-size="10.5" fill="#334155" font-weight="bold">
            <text x="68" y="244" transform="rotate(45, 68, 244)" text-anchor="start">A...</text>
            <text x="117" y="244" transform="rotate(45, 117, 244)" text-anchor="start">A...</text>
            <text x="165" y="244" transform="rotate(45, 165, 244)" text-anchor="start">A VEDHA...</text>
            <text x="214" y="244" transform="rotate(45, 214, 244)" text-anchor="start">A VIKAS</text>
            <text x="263" y="244" transform="rotate(45, 263, 244)" text-anchor="start">ABHILASH...</text>
            <text x="312" y="244" transform="rotate(45, 312, 244)" text-anchor="start">ABHINAV...</text>
            <text x="360" y="244" transform="rotate(45, 360, 244)" text-anchor="start">ADARSH K</text>
            <text x="409" y="244" transform="rotate(45, 409, 244)" text-anchor="start">AFRA...</text>
            <text x="458" y="244" transform="rotate(45, 458, 244)" text-anchor="start">ALIYA...</text>
            <text x="505" y="244" transform="rotate(45, 505, 244)" text-anchor="start">ANANYA</text>
          </g>

          <!-- Red X-axis Title -->
          <text x="290" y="304" font-family="'Times New Roman', serif" font-size="13" font-weight="bold" fill="#dc2626" text-anchor="middle">
            STUDENT NAME
          </text>
        </svg>
      </div>
    </div>
  </div>

  <div class="figure-caption">
    Figure 8. Performance of students Before and After using the Green Edu tool
  </div>

  <p class="paper-paragraph">
    The graph indicates that before taking the course marks scored by the students. After taking the course and writing test, there is increase in marks scored by all the students. The graph represented in fig 8, clearly indicate that student's performance is increased after using the tool.
  </p>

</body>
</html>
"""

html_path = os.path.join(BASE_DIR, "render_paper_figure8_reference_style.html")
with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

out_png = os.path.join(BASE_DIR, "figure8_reference_paper_page.png")

cmd = [
    CHROME,
    "--headless=new",
    "--disable-gpu",
    "--force-device-scale-factor=1.8",
    "--window-size=1080,720",
    "--hide-scrollbars",
    f"--screenshot={out_png}",
    f"file:///{html_path.replace(os.sep, '/')}"
]

print("Rendering paper figure 8 preview via Chrome...")
res = subprocess.run(cmd, capture_output=True, text=True)
if os.path.exists(out_png):
    print("SUCCESS! File size:", os.path.getsize(out_png))
else:
    print("Error:", res.stderr)

