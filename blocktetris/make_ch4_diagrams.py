"""Generate publication-quality Chapter 4 flow diagrams for the ICTM-Tetris standalone report."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT_DIR = "Report/ICTM_Tetris/figures"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
})


def box(ax, x, y, w, h, title, body="", fc="#f4f6f9", ec="#2c3e50", tc="#111111", lw=1.4, title_fs=9.5, body_fs=8):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.02",
                       facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2)
    ax.add_patch(p)
    if body:
        ax.text(x + w / 2, y + h * 0.68, title, ha="center", va="center",
                fontsize=title_fs, fontweight="bold", color=tc, zorder=3)
        ax.text(x + w / 2, y + h * 0.30, body, ha="center", va="center",
                fontsize=body_fs, color="#333333", zorder=3)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=title_fs, fontweight="bold", color=tc, zorder=3)


def arrow(ax, x1, y1, x2, y2, label="", color="#2c3e50", lw=1.4, rad=0.0, lx=0, ly=0):
    arr = FancyArrowPatch((x1, y1), (x2, y2),
                          arrowstyle="-|>,head_length=6,head_width=3.5",
                          connectionstyle=f"arc3,rad={rad}",
                          color=color, linewidth=lw, zorder=4)
    ax.add_patch(arr)
    if label:
        mx, my = (x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly
        ax.text(mx, my, label, ha="center", va="center", fontsize=7.5,
                color=color, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85), zorder=5)


def draw_layers():
    fig, ax = plt.subplots(figsize=(10.0, 6.2))
    ax.set_xlim(0, 10.8)
    ax.set_ylim(0, 6.8)
    ax.axis("off")
    ax.text(5.2, 6.55, "ICTM-Tetris Five-Layer System Architecture",
            ha="center", va="center", fontsize=12, fontweight="bold", color="#1a252f")

    layers = [
        (5.25, "Layer L5: Evaluation, Governance & Failsafe Layer",
         "Time-loss & completion metrics | Paired Wilcoxon stats | Police dispatch (3 officers, 5 min) | Alert audit log",
         "#eaf2f8", "#1f618d"),
        (4.05, "Layer L4: ICTM-Tetris Control & Network Coordination Layer",
         "Block-stack placement + rolling re-placement | Hysteretic relay & Zener clamp | Perimeter metering | Pressure rerouting",
         "#e8f8f5", "#117864"),
        (2.85, "Layer L3: State Estimation & Adaptive Parameter Layer",
         "Per-lane scalar Kalman filter (KCL predict) | chi-sq gate (v^2/S > 9) & Huber weight | Online tau_j & block-area learning",
         "#fef9e7", "#b7950b"),
        (1.65, "Layer L2: Field Sensing & Communication Interface",
         "60 m stop-line CCTV (8% noise, occlusion, 2% outliers, frozen/dead) | Neighbour entry/exit counts (3% miss) | Nav-app travel time",
         "#fdf2e9", "#ba4a00"),
        (0.45, "Layer L1: Physical Traffic Plant & Equivalent Circuit Layer",
         "Microscopic SUMO plant (Coimbatore 31-signal corridor / 333-signal city) & KCL electrical twin | Mixed traffic (45/15/30/10%)",
         "#f4ecf7", "#6c3483"),
    ]
    for y, title, body, fc, ec in layers:
        box(ax, 0.5, y, 9.0, 0.92, title, body, fc=fc, ec=ec, title_fs=9.8, body_fs=8.0)

    # Vertical data/control arrows
    for y_low, y_high, lbl_up, lbl_dn in [
        (1.37, 1.65, "Queues, flows", "Signal phases"),
        (2.57, 2.85, "Noisy z, counts", ""),
        (3.77, 4.05, "Q_hat, fill f_e, tau_j", ""),
        (4.97, 5.25, "Alerts, KPIs", "Officer override"),
    ]:
        arrow(ax, 2.6, y_low, 2.6, y_high, color="#1f618d")
        if lbl_up:
            ax.text(2.45, (y_low + y_high) / 2, lbl_up, ha="right", va="center", fontsize=7.5, color="#1f618d")
        arrow(ax, 7.4, y_high, 7.4, y_low, color="#922b21")
        if lbl_dn:
            ax.text(7.55, (y_low + y_high) / 2, lbl_dn, ha="left", va="center", fontsize=7.5, color="#922b21")

    # Direct control bus from L4 down to L1 on right margin
    arrow(ax, 9.5, 4.5, 9.5, 0.9, label="", color="#922b21", lw=1.6, rad=-0.10)
    ax.text(10.18, 2.7, "1 s Signal\n& Reroute\nCommands", ha="center", va="center", fontsize=7.8,
            color="#922b21", fontweight="bold")

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig_ch4_layers.png"), dpi=180)
    plt.close(fig)


def draw_workflow():
    fig, ax = plt.subplots(figsize=(9.8, 5.2))
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.text(5.1, 5.15, "ICTM-Tetris Development, Tuning, and Validation Workflow",
            ha="center", va="center", fontsize=12, fontweight="bold", color="#1a252f")

    # Top row: Map -> E-twin -> SITRA port -> SUMO net
    box(ax, 0.3, 3.6, 2.0, 1.0, "1. Map Ingestion", "OSM Coimbatore\n(Corridor & City)\nosm_fetch.py, city.py", "#eaf2f8", "#1f618d")
    box(ax, 2.8, 3.6, 2.1, 1.0, "2. Electrical Twin", "KCL delay-line plant\nBT v1-v7-final\ncircuit.py", "#f4ecf7", "#6c3483")
    box(ax, 5.4, 3.6, 2.1, 1.0, "3. SITRA Port Check", "MATLAB T1-T14 port\nMax err <= 0.002%\nsitra_bench.py", "#fef9e7", "#b7950b")
    box(ax, 8.0, 3.6, 2.0, 1.0, "4. SUMO Network", "netconvert (LHT)\n31 & 333 TLS\nsumo_net.py", "#e8f8f5", "#117864")

    arrow(ax, 2.3, 4.1, 2.8, 4.1)
    arrow(ax, 4.9, 4.1, 5.4, 4.1)
    arrow(ax, 7.5, 4.1, 8.0, 4.1)

    # Bottom row: Tuning -> Frozen Test Corridor -> Full City -> Stats & Report
    box(ax, 7.5, 1.55, 2.5, 1.15, "5. Iterative Tuning (Seeds 1-6)", "42 runs/variant (7 events x 6 seeds)\nv8-v13 ablations; reject v8 default,\nv9 dyn green (sumo_tune.py)", "#fdf2e9", "#ba4a00")
    box(ax, 4.5, 1.55, 2.5, 1.15, "6. Unseen Corridor Test", "Seeds 11-13 (21 pairs/ctrl)\nDemand 0.07 & 0.10\nEqual phase sets (sumo_experiments.py)", "#e8f8f5", "#117864")
    box(ax, 1.8, 1.55, 2.2, 1.15, "7. Full-City Test", "333 signals, demand 0.03\nSeeds 11-12 (14 pairs)\n7 real-time events", "#eaf2f8", "#1f618d")
    box(ax, 0.3, 0.15, 9.7, 0.9, "8. Statistical Verification & Reproducible Reporting",
        "Paired Wilcoxon signed-rank tests (report_stats.py -> stats.json) | Automated tables, figures & pandoc DOCX/PDF build",
        "#f2f4f4", "#2c3e50")

    arrow(ax, 9.0, 3.6, 9.0, 2.7)
    arrow(ax, 7.5, 2.12, 7.0, 2.12, label="freeze v13-final", ly=0.25)
    arrow(ax, 4.5, 2.12, 4.0, 2.12)
    arrow(ax, 2.9, 1.55, 2.9, 1.05)
    arrow(ax, 5.75, 1.55, 5.75, 1.05)
    arrow(ax, 8.75, 1.55, 8.75, 1.05)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig_ch4_workflow.png"), dpi=180)
    plt.close(fig)


def draw_dataflow():
    fig, ax = plt.subplots(figsize=(10.0, 6.0))
    ax.set_xlim(0, 10.2)
    ax.set_ylim(-0.3, 5.8)
    ax.axis("off")
    ax.text(5.1, 5.55, "Real-Time 1-Second Closed-Loop Data and Control Flow",
            ha="center", va="center", fontsize=12, fontweight="bold", color="#1a252f")

    # Left: Sensors
    box(ax, 0.3, 3.9, 2.2, 1.1, "60 m Stop-Line CCTV", "Visible queue z, heavy count\n8% noise, 2% outliers,\nfrozen/dead faults", "#fdf2e9", "#ba4a00")
    box(ax, 0.3, 2.3, 2.2, 1.1, "Neighbour Counts", "Upstream entry & stop-line\ndepartures (3% miss)\nDelayed by travel time D", "#fdf2e9", "#ba4a00")
    box(ax, 0.3, 0.7, 2.2, 1.1, "Nav-App Travel Time", "Edge travel time T_nav\nFused every 60 s into\nrerouting edge costs", "#fdf2e9", "#ba4a00")

    # Middle-Left: Estimator + Network State
    box(ax, 3.0, 3.1, 2.3, 1.9, "Robust Queue Estimator", "Scalar Kalman per lane\nKCL predict + chi-sq gate\nHuber weight + lower bound\nTurn-mix & HOL attribution", "#fef9e7", "#b7950b")
    box(ax, 3.0, 0.7, 2.3, 1.9, "Network State & Relay", "Edge fill f_e & rise df_e/dt\nPredictive Schmitt relay\n0.5/hop upstream pressure\nInterior acc A & block area", "#eaf2f8", "#1f618d")

    # Middle-Right: Junction & Network Decisions
    box(ax, 5.8, 3.1, 2.2, 1.9, "Junction Placement", "Phase score s_m\nRolling re-placement (2x)\n120 s service guarantee\nOnline tau_j & signal-off", "#e8f8f5", "#117864")
    box(ax, 5.8, 0.7, 2.2, 1.9, "Rerouting & Failsafe", "Hot-edge cost c_e (60 s)\n50% driver reroute\nSpecial mode (300 s)\nPolice dispatch (3 officers)", "#f4ecf7", "#6c3483")

    # Right: Plant
    box(ax, 8.4, 1.7, 1.5, 2.5, "Traffic Plant\n(SUMO / Field)", "3 s amber\n2 s all-red\nInterlock\nVehicle\ndynamics", "#f2f4f4", "#2c3e50")

    arrow(ax, 2.5, 4.45, 3.0, 4.35)
    arrow(ax, 2.5, 2.85, 3.0, 3.55)
    arrow(ax, 1.4, 0.7, 6.4, 0.7, label="T_nav (60 s)", color="#ba4a00", lw=1.3, rad=0.14, ly=-0.42)
    arrow(ax, 5.3, 4.05, 5.8, 4.05, label="V_m", ly=0.18)
    arrow(ax, 5.3, 1.8, 5.8, 3.5, label="p_e, f_e, mu", lx=-0.1, ly=0.15)
    arrow(ax, 5.3, 1.4, 5.8, 1.4, label="f_e, Q_e", ly=0.18)
    arrow(ax, 8.0, 4.05, 8.4, 3.4, label="Phase", ly=0.2)
    arrow(ax, 8.0, 1.65, 8.4, 2.3, label="Routes /\nOfficer", ly=-0.25)

    # Feedback arrow at bottom
    arrow(ax, 9.15, 1.7, 1.4, 0.7, label="Next-step vehicle positions & occupancies (t + 1 s)",
          color="#566573", lw=1.2, rad=-0.22, ly=-0.95)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig_ch4_dataflow.png"), dpi=180)
    plt.close(fig)


def draw_code_hierarchy():
    fig, ax = plt.subplots(figsize=(9.8, 5.4))
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    ax.text(5.1, 5.35, "Software Architecture and Code Execution Hierarchy (blocktetris/)",
            ha="center", va="center", fontsize=12, fontweight="bold", color="#1a252f")

    # Column 1: Data & Network Builders
    box(ax, 0.3, 3.8, 2.2, 1.0, "OSM & Geometry", "osm_fetch.py\ncity.py\ngeometry.py", "#eaf2f8", "#1f618d")
    box(ax, 0.3, 2.3, 2.2, 1.0, "SUMO Conversion", "sumo_net.py\n(netconvert, TLS layout)\nsumo/peelamedu, sumo/city", "#eaf2f8", "#1f618d")
    box(ax, 0.3, 0.8, 2.2, 1.0, "Parameters & Models", "params.py, model.py\nnetwork_state.py\ncontrollers.py", "#eaf2f8", "#1f618d")

    # Column 2: Simulation Engines
    box(ax, 3.0, 3.8, 2.5, 1.0, "Electrical Twin & SITRA", "circuit.py (v1-v7-final)\nrealtime_experiments.py\nsitra_bench.py (T1-T14)", "#f4ecf7", "#6c3483")
    box(ax, 3.0, 2.2, 2.5, 1.2, "SUMO Experiment Runner", "sumo_experiments.py\n(Baselines + BT v7..v13-final)\nsumo_estimator.py (Kalman)", "#e8f8f5", "#117864")
    box(ax, 3.0, 0.8, 2.5, 1.0, "Tuning & Ablations", "sumo_tune.py\n(Seeds 1-6, 42 runs/var)\ndelay_breakdown.py", "#fef9e7", "#b7950b")

    # Column 3: Data Stores
    box(ax, 6.0, 2.7, 1.9, 2.1, "Committed Results", "Results/BlockTetris/\n- sitra/results.json\n- realtime/\n- sumo_peelamedu/\n- sumo_city/\n- sumo_tune/jobs/", "#fdf2e9", "#ba4a00")
    box(ax, 6.0, 0.8, 1.9, 1.4, "Media & Bundle", "Results/BlockTetris/\nBUNDLE/\n- figures/*.png\n- video/frame_*.png\nexplainer_video.py", "#fdf2e9", "#ba4a00")

    # Column 4: Analysis & Report
    box(ax, 8.3, 2.9, 1.6, 1.9, "Stats & Plots", "report_stats.py\n-> stats.json\n-> Report/\nICTM_Tetris/\nfigures/*.png", "#f2f4f4", "#2c3e50")
    box(ax, 8.3, 0.8, 1.6, 1.6, "Report Builder", "build_final_report.py\n& pandoc\n-> DOCX + PDF\n(Reference styles)", "#f2f4f4", "#2c3e50")

    arrow(ax, 2.5, 4.3, 3.0, 4.3)
    arrow(ax, 2.5, 2.8, 3.0, 2.8)
    arrow(ax, 2.5, 1.3, 3.0, 2.5)
    arrow(ax, 4.25, 1.8, 4.25, 2.2)
    arrow(ax, 5.5, 4.3, 6.0, 4.1)
    arrow(ax, 5.5, 2.8, 6.0, 3.5)
    arrow(ax, 5.5, 1.3, 6.0, 3.0)
    arrow(ax, 7.9, 3.8, 8.3, 3.8)
    arrow(ax, 7.9, 1.5, 8.3, 1.5)
    arrow(ax, 9.1, 2.9, 9.1, 2.4)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "fig_ch4_code_hierarchy.png"), dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    draw_layers()
    draw_workflow()
    draw_dataflow()
    draw_code_hierarchy()
    print("Generated 4 Chapter 4 diagrams in", OUT_DIR)
