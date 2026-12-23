"""Generate original MATLAB/Simscape Graphical Abstract and Chapter 4 diagrams,
plus extract the empirical SITRA site map from Report/SITRA_Research_Report.pdf."""
import os
import pymupdf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = "Results/ICTM_MATLAB"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})


def box(ax, x, y, w, h, title, body="", fc="#f4f6f9", ec="#2c3e50", lw=1.4, tfs=9.2, bfs=7.8):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.04",
                       facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2)
    ax.add_patch(p)
    if body:
        ax.text(x + w / 2, y + h * 0.72, title, ha="center", va="center",
                fontsize=tfs, fontweight="bold", color="#111111", zorder=3)
        ax.text(x + w / 2, y + h * 0.32, body, ha="center", va="center",
                fontsize=bfs, color="#2c3e50", zorder=3)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=tfs, fontweight="bold", color="#111111", zorder=3)


def arr(ax, x1, y1, x2, y2, color="#2c3e50", lw=1.6, label="", ly=0.18):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>,head_length=6,head_width=3.5",
                        color=color, linewidth=lw, zorder=4)
    ax.add_patch(a)
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + ly, label, ha="center", va="center",
                fontsize=7.5, color=color, bbox=dict(fc="white", ec="none", pad=0.1))


def extract_site_map():
    # the map in SITRA_Research_Report.pdf had its pin about 900 m from the junction; use the redrawn one
    import glob
    from PIL import Image
    src = glob.glob("Report/ICTM_Tetris_Evolution_Journal/figures/stage_01*/map_of_sitra_junction*.png")[0]
    out = os.path.join(OUT, "fig_8_1_sitra_site_map.jpeg")
    Image.open(src).convert("RGB").save(out, quality=92, dpi=(250, 250))
    print("Site map:", out)


def draw_graphical_abstract():
    fig, ax = plt.subplots(figsize=(10.5, 2.9))
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 3.0)
    ax.axis("off")
    ax.text(5.3, 2.72, "Graphical Abstract: Native MATLAB/Simscape Dual-Domain Circuit Modeling & ICTM-Tetris Control",
            ha="center", va="center", fontsize=10.8, fontweight="bold", color="#1a252f")
    box(ax, 0.2, 0.4, 2.2, 1.9, "1. Empirical SITRA Site",
        "Avinashi Rd, Coimbatore\nB1 (0.65), B2 (0.35),\nB3 (0.25) -> B4 (0.45 veh/s)\n14 Scenarios (T1-T14)", "#eaf2f8", "#1f618d")
    box(ax, 2.85, 0.4, 2.25, 1.9, "2. Physical Simscape",
        "1 veh = 1 C | 1 veh/s = 1 A\nC = 1 F -> 1 V = 1 veh\nZero code blocks (S5)\nESR & Thermal (S6-S7)", "#e8f8f5", "#117864")
    box(ax, 5.55, 0.4, 2.2, 1.9, "3. Five MATLAB Ctrls",
        "SITRA MPC (3-cycle)\nWebster | Actuated\nMax-Pressure (Varaiya)\nICTM-Tetris (Native)", "#fef9e7", "#b7950b")
    box(ax, 8.2, 0.4, 2.2, 1.9, "4. Verified Results",
        "ICTM wins 13/14 (p<1e-7)\n40 S5 runs <= 8.0 uV\nKCL <= 2.2e-15 A | 0 viol.\nPlatoon B2: 135 s vs 181 s", "#fdedec", "#a93226")
    arr(ax, 2.4, 1.35, 2.85, 1.35)
    arr(ax, 5.1, 1.35, 5.55, 1.35)
    arr(ax, 7.75, 1.35, 8.2, 1.35)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_0_graphical_abstract.png"), dpi=180, facecolor="white")
    plt.close(fig)


def draw_workflow():
    fig, ax = plt.subplots(figsize=(10.2, 4.8))
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 5.0)
    ax.axis("off")
    ax.text(5.2, 4.75, "End-to-End MATLAB/Simscape Engineering Timeline (A-Z Architecture)",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color="#1a252f")
    box(ax, 0.3, 3.1, 2.1, 1.15, "Phase A: Plant & Parts 1-8", "createNetwork.m\nDiscrete KCL plant\nFrozen Part 8 MPC gate", "#eaf2f8", "#1f618d")
    box(ax, 2.85, 3.1, 2.1, 1.15, "Phase B: Part 9 & Part B/C", "Discrete MOSFET gates\n0.00 veh switch equiv.\n5 us dead-time interlock", "#f4ecf7", "#6c3483")
    box(ax, 5.4, 3.1, 2.1, 1.15, "Phase C: Stage S5 Physical", "SITRA_S5_Physical.slx\n4-Cap + 24V Buck Power\nZero code blocks audit", "#e8f8f5", "#117864")
    box(ax, 7.95, 3.1, 2.1, 1.15, "Phase D: Stages S6 & S7", "5-10 mOhm ESR comp.\nMOSFET P_cond / P_sw\nTO-263 thermal (40.9 C)", "#fef9e7", "#b7950b")
    arr(ax, 2.4, 3.67, 2.85, 3.67)
    arr(ax, 4.95, 3.67, 5.4, 3.67)
    arr(ax, 7.5, 3.67, 7.95, 3.67)

    box(ax, 0.3, 0.6, 2.9, 1.45, "Phase G: Verification & Synthesis", "Paired t-test & Wilcoxon (n=65)\n13/14 wins, 40 S5 runs <= 8 uV\nMATLAB tic/toc (8.04 ms / 600 s)", "#f2f4f4", "#2c3e50")
    box(ax, 3.7, 0.6, 2.9, 1.45, "Phase F: 40-Run S5 & Fault Suite", "5 Controllers x 14 Scenarios (T1-T14)\n5 Controllers x 8 S5 Simscape runs\n10 Dual-Domain waveforms (T6, T9)", "#fdedec", "#a93226")
    box(ax, 7.1, 0.6, 2.95, 1.45, "Phase E: Native ICTM-Tetris", "bl_ctrl_ictm_tetris.m\nKCL observer + 8 s stuck guard\nOnline flow learning + c-mu score", "#e8f8f5", "#117864")
    arr(ax, 9.0, 3.1, 9.0, 2.05)
    arr(ax, 7.1, 1.32, 6.6, 1.32)
    arr(ax, 3.7, 1.32, 3.2, 1.32)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_4_1_project_workflow.png"), dpi=180, facecolor="white")
    plt.close(fig)


def draw_power_flow():
    fig, ax = plt.subplots(figsize=(10.2, 3.6))
    ax.set_xlim(0, 10.4)
    ax.set_ylim(0, 3.8)
    ax.axis("off")
    ax.text(5.2, 3.5, "Complete Cabinet Power Flow Architecture (Layers L2, L3, L4)",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color="#1a252f")
    box(ax, 0.25, 1.3, 1.65, 1.4, "AC Mains\n230 V RMS\n50 Hz", "Grid supply", "#eaf2f8", "#1f618d")
    box(ax, 2.25, 1.3, 1.8, 1.4, "Step-Down &\nDiode Bridge", "Transformer + 4 Diodes\nDC-Link 47.07 V", "#fef9e7", "#b7950b")
    box(ax, 4.4, 1.3, 1.95, 1.4, "Closed-Loop\n24 V Buck", "PI duty control\n23.99 V mean\n[22.25, 25.94] V", "#e8f8f5", "#117864")
    box(ax, 6.7, 1.3, 1.7, 1.4, "Hardware\nInterlock", "5 us dead-time\nUV/OC trips\n0 dual-on viol.", "#fdedec", "#a93226")
    box(ax, 8.75, 1.3, 1.4, 1.4, "3 MOSFET\nChannels", "B1, B2, B3\n1.0 A loads\nTj = 40.9 C", "#f4ecf7", "#6c3483")
    arr(ax, 1.9, 2.0, 2.25, 2.0)
    arr(ax, 4.05, 2.0, 4.4, 2.0)
    arr(ax, 6.35, 2.0, 6.7, 2.0)
    arr(ax, 8.4, 2.0, 8.75, 2.0)
    ax.text(5.2, 0.55, "Every controller (SITRA MPC, Webster, Actuated, Max-Pressure, ICTM-Tetris) drives the same hardware-interlocked 24 V MOSFET bus.",
            ha="center", va="center", fontsize=8.5, style="italic", color="#444444")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_4_2_power_flow.png"), dpi=180, facecolor="white")
    plt.close(fig)


def draw_traffic_topology():
    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    ax.set_xlim(0, 10.0)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    ax.text(5.0, 4.35, "SITRA Junction Traffic & Equivalent Capacitor Network Topology (Layer L1)",
            ha="center", va="center", fontsize=11.2, fontweight="bold", color="#1a252f")
    box(ax, 0.4, 3.05, 2.7, 0.9, "Branch B1: Hope College", "Cap s1 = 0.65 veh/s | C1 = 1 F\nSwitch g1(t), Queue q1 = v_C1", "#fdedec", "#c0392b")
    box(ax, 0.4, 1.75, 2.7, 0.9, "Branch B2: Kalapatti Road", "Cap s2 = 0.35 veh/s | C2 = 1 F\nSwitch g2(t), Queue q2 = v_C2", "#eaf2f8", "#1f618d")
    box(ax, 0.4, 0.45, 2.7, 0.9, "Branch B3: Airport Approach", "Cap s3 = 0.25 veh/s | C3 = 1 F\nSwitch g3(t), Queue q3 = v_C3", "#e8f8f5", "#117864")
    box(ax, 4.1, 1.55, 2.1, 1.3, "SITRA Signal\nInterlock Node", "Mutually exclusive:\ng1 + g2 + g3 <= 1\n3 s yellow clearance", "#fef9e7", "#b7950b")
    box(ax, 7.0, 1.55, 2.6, 1.3, "Branch B4: Goldwins Exit", "Downstream bottleneck\nCap s4 = 0.45 veh/s | C4 = 1 F\nSpill-back clamp q4max (T10)", "#f4ecf7", "#6c3483")
    arr(ax, 3.1, 3.5, 4.1, 2.45, label="i_dep,1")
    arr(ax, 3.1, 2.2, 4.1, 2.2, label="i_dep,2")
    arr(ax, 3.1, 0.9, 4.1, 1.95, label="i_dep,3")
    arr(ax, 6.2, 2.2, 7.0, 2.2, label="i_in,4")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_4_3_traffic_topology.png"), dpi=180, facecolor="white")
    plt.close(fig)


def draw_signal_flow():
    fig, ax = plt.subplots(figsize=(9.8, 4.4))
    ax.set_xlim(0, 10.0)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    ax.text(5.0, 4.35, "Closed-Loop Signal, Observer, and Simscape Replay Architecture (Layers L1, L4, L5)",
            ha="center", va="center", fontsize=11.0, fontweight="bold", color="#1a252f")
    box(ax, 0.3, 2.5, 2.2, 1.25, "Arrival & Fault\nGenerator", "bl_make_arrivals.m\nbl_inject.m (T9-T14)\nIdentical seeds 101:105", "#eaf2f8", "#1f618d")
    box(ax, 3.0, 2.5, 2.4, 1.25, "Controller Core\n(5 Algorithms)", "SITRA | Webster | Actuated\nMax-Pressure | ICTM-Tetris\n(KCL observer + c-mu)", "#e8f8f5", "#117864")
    box(ax, 5.9, 2.5, 1.8, 1.25, "Gate Interlock\n& Plant Step", "bl_gates.m\nbl_plant_step.m\nKCL <= 2.2e-15 A", "#fef9e7", "#b7950b")
    box(ax, 8.1, 2.5, 1.65, 1.25, "Simscape S5\n& S6/S7", "SITRA_S5_Physical\n1.3-8.0 uV track\nESR & Thermal", "#f4ecf7", "#6c3483")
    box(ax, 3.0, 0.5, 4.7, 1.15, "Evaluation & Statistical Verification (Layer L5)",
        "bl_metrics.m | bl_clearance.m (non-circular twin run) | bl_hcm_los.m\nPaired t-test & Wilcoxon signed-rank (n = 65 stochastic runs)", "#f2f4f4", "#2c3e50")
    arr(ax, 2.5, 3.12, 3.0, 3.12, label="qSeen")
    arr(ax, 5.4, 3.12, 5.9, 3.12, label="g1..g3")
    arr(ax, 7.7, 3.12, 8.1, 3.12, label="export")
    arr(ax, 6.8, 2.5, 6.0, 1.65)
    arr(ax, 8.9, 2.5, 7.7, 1.15)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_4_4_signal_flow.png"), dpi=180, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    extract_site_map()
    draw_graphical_abstract()
    draw_workflow()
    draw_power_flow()
    draw_traffic_topology()
    draw_signal_flow()
    print("Generated all MATLAB-only Graphical Abstract & Ch 4 diagrams.")
