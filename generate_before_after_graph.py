import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# Set base directory
BASE_DIR = r"c:\Users\admin\Desktop\ppt\emoji"

# Data from experiment / evaluation
participants = [
    "Tagore Chowdary K",
    "A Manideep",
    "A Vedha Shree",
    "A Vikas",
    "Abhilash M L",
    "Abhinav Kumar",
    "Adarsh K",
    "Afra Tasleem S",
    "Aliya Mahek",
    "Ananya"
]

# Short display labels for x-axis (slanted like screenshot)
short_labels = [
    "TAGORE...",
    "A MANID...",
    "A VEDHA...",
    "A VIKAS",
    "ABHILASH...",
    "ABHINAV...",
    "ADARSH K",
    "AFRA...",
    "ALIYA...",
    "ANANYA"
]

before_scores = [68, 45, 72, 57, 60, 55, 61, 48, 51, 64]
after_scores = [91, 77, 86, 80, 85, 74, 88, 80, 81, 93]

x = np.arange(len(participants))

# Create figure
fig, ax = plt.subplots(figsize=(8.5, 5.2), dpi=300)

# Background color
fig.patch.set_facecolor('#ffffff')
ax.set_facecolor('#ffffff')

# Outer border styling
for spine in ax.spines.values():
    spine.set_color('#1e293b')
    spine.set_linewidth(2.0)

# Title with yellow highlight box (exact match to screenshot)
fig.text(0.55, 0.91, "Participants Performance Before and after\nusing Tool", 
         ha='center', va='center', fontsize=14, fontweight='bold',
         fontfamily='sans-serif',
         bbox=dict(boxstyle='square,pad=0.4', facecolor='#fef08a', edgecolor='none'))

# Plot horizontal custom legend below yellow box
fig.text(0.38, 0.79, "― BEFORE EYESPEAKAI", ha='center', va='center', 
         fontsize=10, fontweight='bold', color='#1d4ed8')
fig.text(0.72, 0.79, "― AFTER EYESPEAKAI", ha='center', va='center', 
         fontsize=10, fontweight='bold', color='#ea580c')

# Plot lines
# Before line (Blue)
line_before, = ax.plot(x, before_scores, color='#2563eb', linewidth=2.8, 
                       marker='o', markersize=5, markerfacecolor='#2563eb', zorder=4)
# After line (Orange)
line_after, = ax.plot(x, after_scores, color='#ea580c', linewidth=2.8, 
                      marker='o', markersize=5, markerfacecolor='#ea580c', zorder=4)

# Data value labels above/below nodes
for i in range(len(x)):
    # After scores (orange line) - labels above
    ax.annotate(str(after_scores[i]), 
                (x[i], after_scores[i]), 
                textcoords="offset points", 
                xytext=(0, 7), 
                ha='center', 
                fontsize=9.5, 
                fontweight='bold', 
                color='#1e293b')
    
    # Before scores (blue line) - labels above or below
    ax.annotate(str(before_scores[i]), 
                (x[i], before_scores[i]), 
                textcoords="offset points", 
                xytext=(0, 6), 
                ha='center', 
                fontsize=9.5, 
                fontweight='bold', 
                color='#1e293b')

# Axes limits and ticks
ax.set_ylim(0, 115)
ax.set_yticks([0, 20, 40, 60, 80, 100])
ax.set_yticklabels(['0', '20', '40', '60', '80', '100'], fontsize=10, color='#334155')

# Horizontal gridlines
ax.grid(axis='y', color='#cbd5e1', linestyle='-', linewidth=0.8, alpha=0.7)
ax.set_axisbelow(True)

# Y-Axis label (Red color, vertical)
ax.set_ylabel("MARKS / ACCURACY SCORED", color='#dc2626', fontsize=11, fontweight='bold', labelpad=10)

# X-Axis configuration
ax.set_xticks(x)
ax.set_xticklabels(short_labels, rotation=45, ha='right', fontsize=9, fontweight='bold', color='#334155')
ax.set_xlabel("PARTICIPANT NAME", color='#dc2626', fontsize=11, fontweight='bold', labelpad=10)

# Margins and layout
plt.subplots_adjust(left=0.14, right=0.96, top=0.74, bottom=0.22)

out_png = os.path.join(BASE_DIR, "figure8_performance_before_after_chart.png")
out_svg = os.path.join(BASE_DIR, "figure8_performance_before_after_chart.svg")

plt.savefig(out_png, dpi=300, facecolor=fig.get_facecolor(), edgecolor='none')
plt.savefig(out_svg, facecolor=fig.get_facecolor(), edgecolor='none')
plt.close()

print(f"Graph generated: {out_png}")

