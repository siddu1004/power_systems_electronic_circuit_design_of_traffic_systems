"""Draws a clean, balanced top-level diagram of SITRA_S5_Physical.slx (short arrows, 320 dpi).
Exact blocks, signals, and port names match build_SITRA_S5_Physical.m.
Original MATLAB export Fig_025 remains untouched in figures/originals/.
Usage: python tools/make_top_diagram.py"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams.update({
    "font.family": "Arial",
    "text.color": "#1b1b1b",
    "savefig.dpi": 320,
})

BLUE_FC = "#e4eefb"
BLUE_EC = "#2a5fb8"
ORG_FC = "#fdebe3"
ORG_EC = "#c4501f"
SUB_FC = "#ffffff"
SUB_EC = "#2a5fb8"
ARR_COL = "#3d4652"
MUTED = "#4a5568"
NOTE_FC = "#f4f7fb"


def rbox(ax, x, y, w, h, fc, ec, lw=1.1, r=0.10, z=3):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        fc=fc, ec=ec, lw=lw, zorder=z,
    ))


def arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=3.4,head_width=2.0",
        color=ARR_COL, lw=0.95, mutation_scale=1.0,
        shrinkA=0, shrinkB=0, zorder=4,
    ))


def draw():
    fig, ax = plt.subplots(figsize=(6.8, 4.45))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 6.9)
    ax.axis("off")

    # Header note band for Layer A
    rbox(ax, 0.25, 6.12, 10.10, 0.52, NOTE_FC, "#d0dbe8", lw=0.75, r=0.08, z=1)
    ax.text(5.30, 6.38,
            "SITRA_S5_Physical.slx — Top-Level Model  (1 V = 1 veh, 1 A = 1 veh/s, C = 1 F)",
            ha="center", va="center", fontsize=7.6, fontweight="bold", color="#123c74")

    x_in, w_in = 0.28, 2.32
    x_sub, w_sub = 3.22, 7.10  # short, clean arrow gap: 0.62 units

    # Layer A Subsystem (right)
    rbox(ax, x_sub, 2.86, w_sub, 2.94, SUB_FC, SUB_EC, lw=1.25, r=0.11, z=2)
    ax.add_patch(FancyBboxPatch(
        (x_sub, 5.30), w_sub, 0.50,
        boxstyle="round,pad=0,rounding_size=0.09",
        fc=BLUE_FC, ec=SUB_EC, lw=1.0, zorder=3,
    ))
    ax.text(x_sub + w_sub / 2, 5.55, "Traffic_Equivalent_Circuit  (Layer A)",
            ha="center", va="center", fontsize=8.4, fontweight="bold", color="#123c74", zorder=4)

    # Mini internal blocks inside Layer A (generous margins inside each box)
    bx1, bw1 = x_sub + 1.48, 2.52
    bx2, bw2 = x_sub + 4.38, 2.46
    rbox(ax, bx1, 4.18, bw1, 0.86, "#f8fafc", "#6c8ab5", lw=0.85, r=0.08, z=3)
    ax.text(bx1 + bw1 / 2, 4.74, "Approach Capacitors", ha="center", va="center",
            fontsize=6.9, fontweight="bold", color="#1b1b1b", zorder=4)
    ax.text(bx1 + bw1 / 2, 4.42, "C_B1, C_B2, C_B3\n(1 F each)", ha="center", va="center",
            fontsize=6.0, color=MUTED, linespacing=1.18, zorder=4)

    rbox(ax, bx2, 4.18, bw2, 0.86, "#f8fafc", "#6c8ab5", lw=0.85, r=0.08, z=3)
    ax.text(bx2 + bw2 / 2, 4.74, "Exit Road Node (B4)", ha="center", va="center",
            fontsize=6.9, fontweight="bold", color="#1b1b1b", zorder=4)
    ax.text(bx2 + bw2 / 2, 4.42, "C_B4 (1 F) &\nI_exit_Goldwins", ha="center", va="center",
            fontsize=6.0, color=MUTED, linespacing=1.18, zorder=4)

    rbox(ax, bx1, 3.09, (bx2 + bw2) - bx1, 0.80, "#fff8f4", "#d9825b", lw=0.85, r=0.08, z=3)
    ax.text((bx1 + bx2 + bw2) / 2, 3.63, "Interlock & Sampled Departure Law", ha="center", va="center",
            fontsize=6.9, fontweight="bold", color="#8f3612", zorder=4)
    ax.text((bx1 + bx2 + bw2) / 2, 3.31,
            "g1 + g2 + g3 <= 1   |   min(s_i, v_i / dt)   |   Logs: vC, exitQ, violations",
            ha="center", va="center", fontsize=5.85, color=MUTED, zorder=4)

    arrow(ax, bx1 + bw1, 4.61, bx2, 4.61)
    arrow(ax, bx1 + bw1 / 2, 3.89, bx1 + bw1 / 2, 4.18)

    # Layer A workspace inputs (left) & short arrows
    a_inputs = [
        (4.52, "S5.arrivals", "Arrivals_veh_per_s", "Arrivals", BLUE_FC, BLUE_EC),
        (3.74, "S5.gates",    "S4_Gates",           "Gates",    ORG_FC,  ORG_EC),
        (2.96, "S5.capB",     "Capacity_veh_per_s", "Capacity", BLUE_FC, BLUE_EC),
    ]
    for y0, label, sub, port, fc, ec in a_inputs:
        bh = 0.56
        yc = y0 + bh / 2
        rbox(ax, x_in, y0, w_in, bh, fc, ec, lw=1.0, r=0.08, z=3)
        ax.text(x_in + w_in / 2, yc + 0.09, label, ha="center", va="center",
                fontsize=7.8, fontweight="bold", color="#1b1b1b", zorder=4)
        ax.text(x_in + w_in / 2, yc - 0.14, sub, ha="center", va="center",
                fontsize=6.0, color=MUTED, zorder=4)
        arrow(ax, x_in + w_in, yc, x_sub, yc)
        ax.text(x_sub + 0.16, yc, port, ha="left", va="center",
                fontsize=6.9, fontweight="bold", color="#123c74", zorder=4)

    # Subtle italic note between layers (no divider line)
    ax.text(0.28, 2.54, "Separate hardware validation test (0.7 s scripted gate sequence):",
            ha="left", va="center", fontsize=6.5, style="italic", color=MUTED)

    # Layer B Subsystem (right)
    rbox(ax, x_sub, 0.84, w_sub, 1.48, SUB_FC, SUB_EC, lw=1.25, r=0.11, z=2)
    ax.add_patch(FancyBboxPatch(
        (x_sub, 1.84), w_sub, 0.48,
        boxstyle="round,pad=0,rounding_size=0.09",
        fc=BLUE_FC, ec=SUB_EC, lw=1.0, zorder=3,
    ))
    ax.text(x_sub + w_sub / 2, 2.08, "Power_Path  (Layer B)",
            ha="center", va="center", fontsize=8.4, fontweight="bold", color="#123c74", zorder=4)

    chain_specs = [
        (x_sub + 1.48, "230 V AC\nRectifier", 1.15),
        (x_sub + 2.86, "47 V\nDC-Link",       1.08),
        (x_sub + 4.17, "24 V Buck\nPI PWM",   1.22),
        (x_sub + 5.62, "3 MOSFET\nHeads",     1.22),
    ]
    for i, (sx, txt, sw) in enumerate(chain_specs):
        rbox(ax, sx, 1.04, sw, 0.60, "#f8fafc", "#6c8ab5", lw=0.85, r=0.07, z=3)
        ax.text(sx + sw / 2, 1.34, txt, ha="center", va="center",
                fontsize=6.2, color="#1b1b1b", linespacing=1.18, zorder=4)
        if i < len(chain_specs) - 1:
            nx = chain_specs[i + 1][0]
            arrow(ax, sx + sw, 1.34, nx, 1.34)

    # Layer B workspace input (left) & short arrow
    yb, bh = 1.06, 0.56
    ybc = yb + bh / 2
    rbox(ax, x_in, yb, w_in, bh, ORG_FC, ORG_EC, lw=1.0, r=0.08, z=3)
    ax.text(x_in + w_in / 2, ybc + 0.09, "S5.hwGates", ha="center", va="center",
            fontsize=7.8, fontweight="bold", color="#1b1b1b", zorder=4)
    ax.text(x_in + w_in / 2, ybc - 0.14, "HW_Gates", ha="center", va="center",
            fontsize=6.0, color=MUTED, zorder=4)
    arrow(ax, x_in + w_in, ybc, x_sub, ybc)
    ax.text(x_sub + 0.16, ybc, "HW_Gates", ha="left", va="center",
            fontsize=6.9, fontweight="bold", color="#123c74", zorder=4)

    # Footer note band for Layer B
    rbox(ax, 0.25, 0.18, 10.10, 0.44, NOTE_FC, "#d0dbe8", lw=0.75, r=0.08, z=1)
    ax.text(5.30, 0.40,
            "Layer B: 230 V AC Mains → Transformer → Bridge Rectifier → 47 V DC-Link → 24 V Buck Converter → MOSFET Signal Channels",
            ha="center", va="center", fontsize=6.05, color=MUTED)

    out = os.path.join(H, "figures", "model_top.png")
    fig.savefig(out, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    plt.close(fig)
    print("saved", out)


if __name__ == "__main__":
    draw()
