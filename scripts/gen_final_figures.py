#!/usr/bin/env python3
"""
Generate plain black-and-white engineering figures for the Final Report:
  1. fig_arch_6blocks.png      - Updated 6-block hierarchical architecture
  2. fig_opt_comparison.png    - Baseline v0 vs Optimized v1 (hier & flat) bar charts
  3. fig_floorplan_6blocks.png - 6-block (>= 5 required) die floorplan layout
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 8.5
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "figures"
PD_DIR = Path(__file__).resolve().parent.parent / "physical_design" / "reports"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PD_DIR.mkdir(parents=True, exist_ok=True)


def box(ax, x, y, w, h, title="", sub="", fc="white", lw=1.2, fs=8.3, sfs=6.4, ls="-"):
    ax.add_patch(Rectangle((x, y), w, h, lw=lw, ec="black", fc=fc, ls=ls, zorder=3))
    if title and sub:
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center",
                fontsize=fs, fontweight="bold", zorder=4)
        ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center",
                fontsize=sfs, color="#222222", zorder=4)
    elif title:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=fs, fontweight="bold", zorder=4)


def arrow(ax, x1, y1, x2, y2, lw=1.0, ls="-"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color="black", lw=lw, ls=ls,
                                mutation_scale=9, shrinkA=0, shrinkB=0), zorder=2)


def slash(ax, x, y, lbl, dx=0.0, dy=0.18, orient="h", fs=6.1):
    if orient == "h":
        ax.plot([x - 0.08, x + 0.08], [y - 0.09, y + 0.09], color="black", lw=0.85, zorder=5)
    else:
        ax.plot([x - 0.09, x + 0.09], [y - 0.08, y + 0.08], color="black", lw=0.85, zorder=5)
    ax.text(x + dx, y + dy, lbl, ha="center", va="center", fontsize=fs, zorder=5)


def fig_arch_6blocks():
    fig, ax = plt.subplots(figsize=(7.6, 4.3), dpi=300)
    ax.set_xlim(-1.0, 12.6)
    ax.set_ylim(0.0, 6.6)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")

    # Outer viterbi_top frame
    ax.add_patch(Rectangle((0.95, 0.35), 9.95, 5.85, lw=1.2, ec="black", fc="none", ls="--", zorder=1))
    ax.text(1.15, 6.00, "viterbi_top  (6 khối chức năng phân cấp ≥ 5 blocks)", fontsize=9.0, fontweight="bold", va="center")

    # External inputs/outputs
    arrow(ax, -0.75, 4.42, 1.55, 4.42, lw=1.0)
    ax.text(0.80, 4.58, "input_data[15:0]", ha="right", va="bottom", fontsize=6.6, family="DejaVu Sans Mono")

    arrow(ax, -0.75, 1.15, 1.55, 1.15, lw=1.0)
    ax.text(0.80, 1.30, "viterbi_enable", ha="right", va="bottom", fontsize=6.6, family="DejaVu Sans Mono")

    arrow(ax, -0.75, 0.72, 1.55, 0.72, lw=1.0)
    ax.text(0.80, 0.87, "clk, rstn", ha="right", va="bottom", fontsize=6.6, family="DejaVu Sans Mono")

    # 6 functional blocks (generous inner padding)
    box(ax, 1.55, 3.82, 2.02, 1.24, "Block 2: u_pmu", "viterbi_pmu\nin_shift[15:0]\npm0..pm3[2:0]", fc="white", fs=6.2, sfs=5.2)
    box(ax, 4.15, 3.82, 1.62, 1.24, "Block 3: u_bmu", "viterbi_bmu\nHamming 2-bit", fc="#F2F2F2", fs=5.7, sfs=5.2)
    box(ax, 6.36, 3.68, 1.80, 1.50, "Block 4: u_acs", "viterbi_acs\n4-state parallel\ncand 4b → pm 3b", fc="#F2F2F2", fs=6.0, sfs=5.2)
    box(ax, 8.75, 3.82, 1.75, 1.24, "Block 5: u_min", "viterbi_min\nCây min 2 tầng\n(3-bit PM)", fc="#F2F2F2", fs=5.8, sfs=5.1)

    box(ax, 1.55, 2.02, 4.22, 1.10, "Block 6: u_tb (viterbi_traceback)",
        "LIFO surv_mem[31:0]  •  tb_state[1:0]\noutput_data[7:0] (shift left)", fc="white", fs=6.4, sfs=5.2)

    box(ax, 1.55, 0.55, 8.95, 0.88, "Block 1: u_ctrl (viterbi_fsm)",
        "FSM 4 trạng thái (2-bit: IDLE, ACS, MIN, TB) • cnt[2:0] • en_load/acs/min/tb",
        fc="#F2F2F2", fs=7.0, sfs=5.5)

    # Interconnects
    # u_pmu -> u_bmu (sym_in)
    arrow(ax, 3.57, 4.42, 4.15, 4.42, lw=1.0)
    slash(ax, 3.86, 4.42, "2", dy=0.18)

    # u_bmu -> u_acs (bm_00..11)
    arrow(ax, 5.77, 4.42, 6.36, 4.42, lw=1.0)
    slash(ax, 6.06, 4.42, "4×2", dy=-0.21, fs=5.8)
    ax.text(6.06, 4.62, "bm", ha="center", va="bottom", fontsize=5.8)

    # u_pmu -> u_acs feedback (pm0..3) and u_acs -> u_pmu (next_pm)
    ax.plot([2.55, 2.55, 7.26, 7.26], [5.06, 5.66, 5.66, 5.18], color="black", lw=0.95)
    arrow(ax, 7.26, 5.34, 7.26, 5.18, lw=0.95)
    ax.text(4.90, 5.72, "pm0..pm3 (4×3 bit)", ha="center", va="bottom", fontsize=6.0)

    ax.plot([6.88, 6.88, 2.98, 2.98], [5.18, 5.42, 5.42, 5.06], color="black", lw=0.95, ls="--")
    arrow(ax, 2.98, 5.22, 2.98, 5.06, lw=0.95, ls="--")
    ax.text(4.90, 5.46, "next_pm0..3 (4×3 bit)", ha="center", va="bottom", fontsize=5.8)

    # pm0..3 -> u_min
    ax.plot([7.26, 9.62, 9.62], [5.66, 5.66, 5.06], color="black", lw=0.95)
    arrow(ax, 9.62, 5.22, 9.62, 5.06, lw=0.95)

    # u_acs -> u_tb (surv_row)
    ax.plot([7.26, 7.26, 5.77], [3.68, 2.75, 2.75], color="black", lw=1.0)
    arrow(ax, 5.95, 2.75, 5.77, 2.75, lw=1.0)
    ax.text(6.55, 2.86, "surv_row[3:0]", ha="center", va="bottom", fontsize=5.8)

    # u_min -> u_tb (best_state)
    ax.plot([9.62, 9.62, 5.77], [3.82, 2.30, 2.30], color="black", lw=1.0)
    arrow(ax, 5.95, 2.30, 5.77, 2.30, lw=1.0)
    ax.text(7.70, 2.39, "best_state[1:0]", ha="center", va="bottom", fontsize=5.9)

    # u_tb -> external output_data
    arrow(ax, 1.55, 2.57, -0.75, 2.57, lw=1.0)
    ax.text(0.80, 2.72, "output_data[7:0]", ha="right", va="bottom", fontsize=6.6, family="DejaVu Sans Mono")

    # u_ctrl -> external output_done
    arrow(ax, 10.50, 0.99, 12.35, 0.99, lw=1.0)
    ax.text(11.05, 1.15, "output_done", ha="left", va="bottom", fontsize=6.6, family="DejaVu Sans Mono")

    # Control strobes dotted
    ax.plot([3.66, 3.66], [1.43, 2.02], color="black", lw=0.85, ls=":")
    ax.text(3.78, 1.72, "en_acs, en_min, en_tb", fontsize=5.7, va="center")
    ax.plot([1.35, 1.35, 1.55], [1.43, 4.10, 4.10], color="black", lw=0.85, ls=":")
    ax.text(1.42, 3.45, "en_load,\nen_acs", fontsize=5.2, ha="left", va="center")

    path = OUT_DIR / "fig_arch_6blocks.png"
    fig.savefig(path, bbox_inches="tight", pad_inches=0.08, facecolor="white", dpi=300)
    plt.close(fig)
    print("Saved:", path)


def fig_opt_comparison():
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.85), dpi=300)
    fig.patch.set_facecolor("white")

    labels = ["Baseline\nv0", "Tối ưu v1\n(6 blocks)", "Tối ưu v1\n(flatten)"]
    x = np.arange(len(labels))
    fills = ["#FFFFFF", "#CCCCCC", "#666666"]

    datasets = [
        ("Tổng số cell (Yosys cmos2)", [890, 704, 598], "cells"),
        ("Số Flip-Flop (DFF)", [93, 76, 76], "DFF"),
        ("Đường tới hạn (LTP)", [25, 18, 18], "levels"),
    ]

    for ax, (title, vals, unit) in zip(axes, datasets):
        bars = ax.bar(x, vals, width=0.58, color=fills, edgecolor="black", linewidth=1.0, zorder=3)
        ax.set_title(title, fontsize=8.3, fontweight="bold", pad=8)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=7.2)
        ax.set_ylim(0, max(vals) * 1.24)
        ax.grid(axis="y", linestyle=":", color="#AAAAAA", linewidth=0.6, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(axis="y", labelsize=7.2)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + max(vals) * 0.03,
                    f"{v}", ha="center", va="bottom", fontsize=7.6, fontweight="bold")

    fig.tight_layout(w_pad=1.8)
    path = OUT_DIR / "fig_opt_comparison.png"
    fig.savefig(path, bbox_inches="tight", pad_inches=0.08, facecolor="white", dpi=300)
    plt.close(fig)
    print("Saved:", path)


def fig_floorplan_6blocks():
    fig, ax = plt.subplots(figsize=(6.9, 4.55), dpi=300)
    ax.set_xlim(-1.5, 11.5)
    ax.set_ylim(-1.15, 7.55)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("white")

    # Die boundary & Core boundary
    ax.add_patch(Rectangle((0.0, 0.0), 10.0, 6.4, lw=1.6, ec="black", fc="white", zorder=1))
    ax.text(5.0, 7.06, "Sơ đồ Floorplan phân cấp viterbi_top (6 blocks ≥ 5 yêu cầu)",
            ha="center", va="center", fontsize=9.1, fontweight="bold")
    ax.text(5.0, 6.72, "Die ước lượng ~85 µm × 75 µm (≈ 6,375 µm² ≤ 7,000 µm² giới hạn Sky130 HD)",
            ha="center", va="center", fontsize=6.8, color="#333333")

    # Core ring
    ax.add_patch(Rectangle((0.45, 0.45), 9.10, 5.50, lw=1.0, ec="black", fc="#FAFAFA", ls="--", zorder=2))
    ax.text(0.55, 5.75, "Core Area (~5,636 µm² @ ~70% util) — Power/Ground Ring (VDD/VSS)",
            fontsize=6.1, color="#333333", va="center")

    # 6 macro/block regions scaled proportionally to real Yosys cell area
    box(ax, 0.65, 3.30, 2.80, 2.25, "Block 2: u_pmu",
        "viterbi_pmu\n103 cells | 28 DFF\n~905 µm²", fc="#EFEFEF", fs=7.3, sfs=6.1)
    # Custom clean spacing for smaller Block 3 (u_bmu)
    ax.add_patch(Rectangle((3.63, 4.00), 1.40, 1.55, lw=1.2, ec="black", fc="#FFFFFF", zorder=3))
    ax.text(4.33, 5.18, "Block 3:", ha="center", va="center", fontsize=6.3, fontweight="bold", zorder=4)
    ax.text(4.33, 4.88, "u_bmu", ha="center", va="center", fontsize=6.6, fontweight="bold", zorder=4)
    ax.text(4.33, 4.41, "13 cells\n0 DFF\n~43 µm²", ha="center", va="center", fontsize=5.7, color="#222222", zorder=4)

    box(ax, 5.22, 3.00, 4.13, 2.55, "Block 4: u_acs",
        "viterbi_acs\n312 cells | 0 DFF\n~1,110 µm²\n(critical path block)", fc="#E3E3E3", fs=8.0, sfs=6.2)

    # Row Bottom
    box(ax, 0.65, 0.68, 2.38, 2.35, "Block 1: u_ctrl",
        "viterbi_fsm\n41 cells | 6 DFF\n~255 µm²", fc="#FFFFFF", fs=7.1, sfs=6.0)
    box(ax, 3.22, 0.68, 3.85, 2.15, "Block 6: u_tb",
        "viterbi_traceback\n160 cells | 42 DFF\n~1,375 µm² (LIFO 32-bit)", fc="#EFEFEF", fs=7.7, sfs=6.1)
    box(ax, 7.27, 0.68, 2.08, 2.15, "Block 5: u_min",
        "viterbi_min\n75 cells | 0 DFF\n~265 µm²", fc="#FFFFFF", fs=6.7, sfs=6.0)

    # Left pins
    for py, lbl in [(4.8, "input_data[15:0]"), (2.3, "viterbi_enable"), (1.6, "clk"), (1.0, "rstn")]:
        ax.plot([-0.22, 0.0], [py, py], color="black", lw=1.2)
        ax.plot([0.0], [py], marker="s", ms=3.5, color="black")
        ax.text(-0.30, py, lbl, ha="right", va="center", fontsize=6.6, family="DejaVu Sans Mono")

    # Right pins
    for py, lbl in [(2.1, "output_data[7:0]"), (1.2, "output_done")]:
        ax.plot([10.0, 10.22], [py, py], color="black", lw=1.2)
        ax.plot([10.0], [py], marker="s", ms=3.5, color="black")
        ax.text(10.30, py, lbl, ha="left", va="center", fontsize=6.6, family="DejaVu Sans Mono")

    # Monochrome black internal flow arrows
    arrow(ax, 3.45, 4.72, 3.63, 4.72, lw=0.9)
    arrow(ax, 5.03, 4.72, 5.22, 4.72, lw=0.9)
    arrow(ax, 8.31, 3.00, 8.31, 2.83, lw=0.9)
    arrow(ax, 6.15, 3.00, 6.15, 2.83, lw=0.9)

    ax.text(5.0, -0.55,
            "Lưu ý: Sơ đồ floorplan đề xuất dựa trên tỷ lệ số cell & DFF thực tế từ Yosys 0.33 (bản phân cấp 6 blocks).\n"
            "File GDSII cuối cùng sẽ được sinh tại physical_design/viterbi.gds khi chạy Innovus/OpenROAD với PDK SkyWater 130nm.",
            ha="center", va="center", fontsize=6.3, style="italic", color="#333333")

    p1 = OUT_DIR / "fig_floorplan_6blocks.png"
    p2 = PD_DIR / "floorplan_6blocks.png"
    fig.savefig(p1, bbox_inches="tight", pad_inches=0.08, facecolor="white", dpi=300)
    fig.savefig(p2, bbox_inches="tight", pad_inches=0.08, facecolor="white", dpi=300)
    plt.close(fig)
    print("Saved:", p1, "and", p2)


if __name__ == "__main__":
    fig_arch_6blocks()
    fig_opt_comparison()
    fig_floorplan_6blocks()
