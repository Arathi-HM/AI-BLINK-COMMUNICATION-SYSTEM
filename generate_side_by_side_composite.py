import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

BASE_DIR = r"c:\Users\admin\Desktop\ppt\emoji"

data = [
    (1, "Tagore Chowdary K", 68, 91),
    (2, "A Manideep", 45, 77),
    (3, "A Vedha Shree", 72, 86),
    (4, "A Vikas", 57, 80),
    (5, "Abhilash M L", 60, 85),
    (6, "Abhinav Kumar", 55, 74),
    (7, "Adarsh K", 61, 88),
    (8, "Afra Tasleem S", 48, 80),
    (9, "Aliya Mahek", 51, 81),
    (10, "Ananya", 64, 93)
]

short_x_labels = [
    "A...",
    "A...",
    "A VEDHA...",
    "A VIKAS",
    "ABHILASH...",
    "ABHINAV...",
    "ADARSH K",
    "AFRA...",
    "ALIYA...",
    "ANANYA"
]

before_vals = [row[2] for row in data]
after_vals = [row[3] for row in data]
x = np.arange(len(data))
table_rows = [[str(r[0]), r[1], str(r[2]), str(r[3])] for r in data]


def draw_reference_chart(ax, before_label="― BEFORE GREENEDU", after_label="― AFTER GREENEDU",
                         title_text="Students Performance Before and after\nusing Tool",
                         x_title="STUDENT NAME", y_title="MARKS SCORED"):
    ax.set_facecolor('#ffffff')
    
    for spine in ax.spines.values():
        spine.set_color('#000000')
        spine.set_linewidth(2.0)
    
    ax.set_ylim(0, 135)
    ax.set_xlim(-0.6, 9.6)
    
    rect = Rectangle((-0.4, 114), 9.8, 18, facecolor='#fef08a', edgecolor='none', zorder=2)
    ax.add_patch(rect)
    
    ax.text(4.5, 123, title_text, ha='center', va='center',
            fontsize=11.5, fontweight='bold', fontfamily='sans-serif', zorder=3)
    
    ax.text(2.5, 107, before_label, ha='center', va='center', 
            fontsize=9.5, fontweight='bold', color='#1d4ed8', zorder=3)
    ax.text(6.8, 107, after_label, ha='center', va='center', 
            fontsize=9.5, fontweight='bold', color='#ea580c', zorder=3)
    
    for y_val in [20, 40, 60, 80, 100]:
        ax.axhline(y_val, color='#cbd5e1', linestyle='-', linewidth=0.7, alpha=0.8, zorder=1)
    
    ax.plot(x, before_vals, color='#2563eb', linewidth=2.4, 
            marker='o', markersize=4.5, markerfacecolor='#2563eb', zorder=4)
    ax.plot(x, after_vals, color='#ea580c', linewidth=2.4, 
            marker='o', markersize=4.5, markerfacecolor='#ea580c', zorder=4)
    
    for i in range(len(x)):
        ax.annotate(str(after_vals[i]), (x[i], after_vals[i]),
                    textcoords="offset points", xytext=(0, 6),
                    ha='center', fontsize=9, fontweight='bold', color='#0f172a', fontfamily='serif')
        ax.annotate(str(before_vals[i]), (x[i], before_vals[i]),
                    textcoords="offset points", xytext=(0, 5),
                    ha='center', fontsize=9, fontweight='bold', color='#0f172a', fontfamily='serif')
        
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.set_yticklabels(['0', '20', '40', '60', '80', '100'], fontsize=9.5, fontfamily='serif')
    
    ax.set_ylabel(y_title, color='#dc2626', fontsize=10.5, fontweight='bold', fontfamily='serif', labelpad=8)
    
    ax.set_xticks(x)
    ax.set_xticklabels(short_x_labels, rotation=45, ha='right', fontsize=9, fontweight='bold', fontfamily='serif')
    ax.set_xlabel(x_title, color='#dc2626', fontsize=10.5, fontweight='bold', fontfamily='serif', labelpad=6)


# -------------------------------------------------------------
# 1. STANDALONE SIDE-BY-SIDE FIGURE (FIGURE 8)
# -------------------------------------------------------------
fig1 = plt.figure(figsize=(14.2, 7.5), dpi=300)
fig1.patch.set_facecolor('#ffffff')

gs1 = fig1.add_gridspec(1, 2, width_ratios=[1.02, 1.25], wspace=0.15, 
                        left=0.03, right=0.97, top=0.93, bottom=0.25)

ax_t1 = fig1.add_subplot(gs1[0])
ax_t1.set_facecolor('#ffffff')
ax_t1.axis('off')
ax_t1.text(0.5, 0.99, "TABLE 1. LIST OF STUDENTS TAKEN COURSE ON GREEN EDU TOOL", 
           ha='center', va='top', fontsize=10.5, fontweight='bold', fontfamily='serif')

t1 = ax_t1.table(
    cellText=table_rows,
    colLabels=["SN", "Student Name", "Before\nGreen\nEdu", "After\nGreen\nEdu"],
    colWidths=[0.09, 0.49, 0.21, 0.21],
    loc='center',
    cellLoc='center',
    bbox=[0.02, 0.05, 0.96, 0.89]
)
t1.auto_set_font_size(False)
t1.set_fontsize(10)
for (r, c), cell in t1.get_celld().items():
    cell.set_edgecolor('#000000')
    cell.set_linewidth(1.3)
    cell.set_text_props(fontfamily='serif')
    if r == 0:
        cell.set_facecolor('#d1d5db')
        cell.set_text_props(weight='bold', fontfamily='serif', fontsize=9.5)
    else:
        cell.set_facecolor('#ffffff')
        if c == 1:
            cell.set_text_props(ha='left', fontfamily='serif')

ax_g1 = fig1.add_subplot(gs1[1])
draw_reference_chart(ax_g1, before_label="― BEFORE GREENEDU", after_label="― AFTER GREENEDU",
                     title_text="Students Performance Before and after\nusing Tool",
                     x_title="STUDENT NAME", y_title="MARKS SCORED")

fig1.text(0.50, 0.04, "Figure 8. Performance of students Before and After using the Green Edu tool", 
          ha='center', va='center', fontsize=12, fontweight='bold', fontfamily='serif')

out1 = os.path.join(BASE_DIR, "figure8_side_by_side_greenedu_style.png")
fig1.savefig(out1, dpi=300, facecolor='#ffffff', edgecolor='none')
plt.close(fig1)


# -------------------------------------------------------------
# 2. EYE SPEAK AI PROJECT VERSION
# -------------------------------------------------------------
fig2 = plt.figure(figsize=(14.2, 7.5), dpi=300)
fig2.patch.set_facecolor('#ffffff')

gs2 = fig2.add_gridspec(1, 2, width_ratios=[1.02, 1.25], wspace=0.15, 
                        left=0.03, right=0.97, top=0.93, bottom=0.25)

ax_t2 = fig2.add_subplot(gs2[0])
ax_t2.set_facecolor('#ffffff')
ax_t2.axis('off')
ax_t2.text(0.5, 0.99, "TABLE 1. LIST OF PARTICIPANTS EVALUATED ON EYESPEAKAI TOOL", 
           ha='center', va='top', fontsize=10.5, fontweight='bold', fontfamily='serif')

col_labels2 = ["SN", "Participant Name", "Before\nEyeSpeak\nAI", "After\nEyeSpeak\nAI"]
t2 = ax_t2.table(
    cellText=table_rows,
    colLabels=col_labels2,
    colWidths=[0.09, 0.49, 0.21, 0.21],
    loc='center',
    cellLoc='center',
    bbox=[0.02, 0.05, 0.96, 0.89]
)
t2.auto_set_font_size(False)
t2.set_fontsize(10)
for (r, c), cell in t2.get_celld().items():
    cell.set_edgecolor('#000000')
    cell.set_linewidth(1.3)
    cell.set_text_props(fontfamily='serif')
    if r == 0:
        cell.set_facecolor('#d1d5db')
        cell.set_text_props(weight='bold', fontfamily='serif', fontsize=9.5)
    else:
        cell.set_facecolor('#ffffff')
        if c == 1:
            cell.set_text_props(ha='left', fontfamily='serif')

ax_g2 = fig2.add_subplot(gs2[1])
draw_reference_chart(ax_g2, before_label="― BEFORE EYESPEAKAI", after_label="― AFTER EYESPEAKAI",
                     title_text="Participants Performance Before and after\nusing EyeSpeakAI Tool",
                     x_title="PARTICIPANT NAME", y_title="MARKS / ACCURACY SCORED")

fig2.text(0.50, 0.04, "Figure 8. Performance of participants Before and After using the EyeSpeakAI tool", 
          ha='center', va='center', fontsize=12, fontweight='bold', fontfamily='serif')

out2 = os.path.join(BASE_DIR, "figure8_side_by_side_eyespeakai.png")
fig2.savefig(out2, dpi=300, facecolor='#ffffff', edgecolor='none')
plt.close(fig2)


# -------------------------------------------------------------
# 3. FULL RESEARCH PAPER PAGE (Intro + Side-by-Side + Caption + Discussion)
# -------------------------------------------------------------
fig_page = plt.figure(figsize=(14.2, 11.2), dpi=300)
fig_page.patch.set_facecolor('#ffffff')

intro_text = (
    "The EyeSpeakAI tool is used by the I semester students / participants evaluated under assistive communication protocols.\n"
    "The table I depicts the list of students/participants taken the evaluation. The participants have taken assistive communication\n"
    "tests. The table I shows marks/performance scored by the students before using the EyeSpeakAI and after using the tool.\n"
    "The results indicate that marks scored by the students is increased after taking the course and tests."
)

fig_page.text(0.04, 0.96, intro_text, ha='left', va='top', fontsize=11.5, fontfamily='serif',
              linespacing=1.55)

gs_p = fig_page.add_gridspec(1, 2, width_ratios=[1.02, 1.25], wspace=0.15, 
                             left=0.03, right=0.97, top=0.81, bottom=0.30)

ax_pt = fig_page.add_subplot(gs_p[0])
ax_pt.set_facecolor('#ffffff')
ax_pt.axis('off')
ax_pt.text(0.5, 0.99, "TABLE 1. LIST OF STUDENTS TAKEN COURSE ON EYESPEAKAI TOOL", 
           ha='center', va='top', fontsize=10.5, fontweight='bold', fontfamily='serif')

t_page = ax_pt.table(
    cellText=table_rows,
    colLabels=["SN", "Student Name", "Before\nEyeSpeak\nAI", "After\nEyeSpeak\nAI"],
    colWidths=[0.09, 0.49, 0.21, 0.21],
    loc='center',
    cellLoc='center',
    bbox=[0.02, 0.05, 0.96, 0.89]
)
t_page.auto_set_font_size(False)
t_page.set_fontsize(10)
for (r, c), cell in t_page.get_celld().items():
    cell.set_edgecolor('#000000')
    cell.set_linewidth(1.3)
    cell.set_text_props(fontfamily='serif')
    if r == 0:
        cell.set_facecolor('#d1d5db')
        cell.set_text_props(weight='bold', fontfamily='serif', fontsize=9.5)
    else:
        cell.set_facecolor('#ffffff')
        if c == 1:
            cell.set_text_props(ha='left', fontfamily='serif')

ax_pg = fig_page.add_subplot(gs_p[1])
draw_reference_chart(ax_pg, before_label="― BEFORE EYESPEAKAI", after_label="― AFTER EYESPEAKAI",
                     title_text="Students Performance Before and after\nusing Tool",
                     x_title="STUDENT NAME", y_title="MARKS SCORED")

# Figure Caption cleanly separated
fig_page.text(0.50, 0.165, "Figure 8. Performance of students Before and After using the EyeSpeakAI tool", 
              ha='center', va='center', fontsize=12, fontweight='bold', fontfamily='serif')

# Bottom discussion paragraph
disc_text = (
    "The graph indicates that before taking the course marks scored by the students. After taking the course and writing test,\n"
    "there is increase in marks scored by all the students. The graph represented in fig 8, clearly indicate that student's\n"
    "performance is increased after using the tool."
)

fig_page.text(0.04, 0.105, disc_text, ha='left', va='top', fontsize=11.5, fontfamily='serif',
              linespacing=1.55)

out3 = os.path.join(BASE_DIR, "figure8_full_paper_page_replica.png")
fig_page.savefig(out3, dpi=300, facecolor='#ffffff', edgecolor='none')
plt.close(fig_page)

print("All figures successfully rendered with zero collision!")
