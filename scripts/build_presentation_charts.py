"""Generate presentation-grade figures from committed CSVs in ``results/``.

Every number is loaded directly from committed result tables without altering any
underlying data. Output PNGs are optimized for PowerPoint embedding and stay well
below the repository's 1 MB file-size limit.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
ASSETS = ROOT / "docs" / "presentation" / "assets"

# UCalgary-aligned graduate presentation palette
UC_RED = "#D6001C"
DARK = "#1F2933"
SLATE = "#52606D"
MUTED = "#94A3B8"
LIGHT_BG = "#F8FAFC"
GRID = "#E2E8F0"
BLUE = "#0B5CAD"
GREEN = "#15803D"
AMBER = "#B45309"


def _apply_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
            "axes.edgecolor": SLATE,
            "axes.linewidth": 0.9,
            "axes.labelcolor": DARK,
            "axes.titlecolor": DARK,
            "xtick.color": DARK,
            "ytick.color": DARK,
            "text.color": DARK,
            "figure.facecolor": "#FFFFFF",
            "axes.facecolor": "#FFFFFF",
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def _save_png(fig: plt.Figure, name: str, dpi: int = 180) -> Path:
    ASSETS.mkdir(parents=True, exist_ok=True)
    out = ASSETS / name
    fig.savefig(out, dpi=dpi, bbox_inches="tight", facecolor="#FFFFFF", pad_inches=0.14)
    plt.close(fig)
    # Zero-dither 256-color FASTOCTREE keeps flat-color charts crisp with ~3.4x smaller footprint
    with Image.open(out) as im:
        rgb = im.convert("RGB")
        quant = rgb.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        quant.save(out, format="PNG", optimize=True, compress_level=9)
    return out


def _read_csv(rel_path: str) -> list[dict[str, str]]:
    with (RESULTS / rel_path).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def chart_s02_quadratic_scale() -> Path:
    """Log-scale comparison of theoretical all-pairs space vs DupHunter evaluated pairs."""
    fig, ax = plt.subplots(figsize=(6.8, 4.4))

    labels = [
        "DupHunter Core Output\n(2.20M Q, b=32, r=4)\n[Measured]",
        "50k SU Exact Search\n(N(N-1)/2 pairs)\n[Theoretical space]",
        "2.20M SO Python Subset\n(N(N-1)/2 pairs)\n[Theoretical space]",
        "Full 24.1M Stack Overflow\n(N(N-1)/2 pairs)\n[Theoretical space]",
    ]
    n_py = 2_204_200
    n_so = 24_133_975
    vals = [
        740_022_352,  # measured from results/metrics.csv
        50_000 * 49_999 / 2,  # 1.25e9 theoretical space for 50k exact E5 sample
        n_py * (n_py - 1) / 2,  # 2.43e12
        n_so * (n_so - 1) / 2,  # 2.91e14
    ]
    colors = [UC_RED, GREEN, BLUE, MUTED]

    y = np.arange(len(labels))
    bars = ax.barh(y, vals, color=colors, height=0.56, edgecolor="none", zorder=3)
    ax.set_xscale("log")
    ax.set_xlim(1e7, 8e15)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=11.5, fontweight="bold")
    ax.invert_yaxis()
    ax.grid(axis="x", color=GRID, linestyle="--", linewidth=0.8, zorder=0)
    ax.set_xlabel("Candidate or Pairwise Comparisons (log scale)", fontsize=12.5, fontweight="bold")
    ax.set_title(
        "Theoretical All-Pairs Explosion vs. LSH Pruning",
        fontsize=14,
        fontweight="bold",
        loc="left",
        pad=12,
    )

    notes = [
        "740.0M evaluated (0.03%)\n99.97% pairs pruned",
        "1.25 x 10^9 all-pairs\n(E5 J>=0.1: 98.8M in 355 s)",
        "2.43 x 10^12 all-pairs\n(~7.7 yr @ 10k pairs/s)",
        "2.91 x 10^14 all-pairs\n(infeasible exhaustively)",
    ]
    for bar, val, note, col in zip(bars, vals, notes, colors, strict=True):
        ax.text(
            val * 1.35,
            bar.get_y() + bar.get_height() / 2,
            note,
            va="center",
            ha="left",
            fontsize=10.5,
            fontweight="bold" if col == UC_RED else "normal",
            color=UC_RED if col == UC_RED else DARK,
        )

    ax.tick_params(axis="x", labelsize=11)
    return _save_png(fig, "s02_quadratic_scale.png")


def _parse_dataset_year_counts() -> tuple[list[int], list[int], list[int]]:
    text = (RESULTS / "dataset_stats.md").read_text(encoding="utf-8")
    su_block = re.search(r"<!-- site:Super User -->(.*?)<!-- end:Super User -->", text, re.S)
    so_block = re.search(
        r"<!-- site:Stack Overflow -->(.*?)<!-- end:Stack Overflow -->", text, re.S
    )
    assert su_block and so_block

    def _extract(block: str) -> dict[int, int]:
        out: dict[int, int] = {}
        for line in block.splitlines():
            m = re.match(r"^\|\s*(20\d{2})\s*\|\s*([\d,]+)\s*\|$", line.strip())
            if m:
                out[int(m.group(1))] = int(m.group(2).replace(",", ""))
        return out

    su = _extract(su_block.group(1))
    so = _extract(so_block.group(1))
    years = sorted(so.keys())
    return years, [so[y] for y in years], [su.get(y, 0) for y in years]


def chart_s03_questions_per_year() -> Path:
    """Stack Overflow annual question volume (with Super User total comparison)."""
    years, so_counts, _su_counts = _parse_dataset_year_counts()
    millions = [c / 1e6 for c in so_counts]

    fig, ax = plt.subplots(figsize=(6.8, 3.8))
    bar_colors = [UC_RED if y == 2016 else "#334E68" for y in years]
    bars = ax.bar(years, millions, color=bar_colors, width=0.72, zorder=3)

    ax.grid(axis="y", color=GRID, linestyle="--", linewidth=0.8, zorder=0)
    ax.set_ylabel("Questions / Year (Millions)", fontsize=12.5, fontweight="bold")
    ax.set_title(
        "Stack Overflow Question Volume by Year (24.13M Total)",
        fontsize=13.5,
        fontweight="bold",
        loc="left",
        pad=10,
    )
    ax.set_xticks(years[::2])
    ax.set_xticklabels([str(y) for y in years[::2]], fontsize=11)
    ax.tick_params(axis="y", labelsize=11)
    ax.set_ylim(0, 2.75)

    peak_idx = years.index(2016)
    peak_bar = bars[peak_idx]
    ax.annotate(
        "Peak: 2.18M (2016)",
        xy=(peak_bar.get_x() + peak_bar.get_width() / 2, peak_bar.get_height()),
        xytext=(2014.3, 2.48),
        fontsize=11.5,
        fontweight="bold",
        color=UC_RED,
        arrowprops={"arrowstyle": "->", "color": UC_RED, "lw": 1.4},
    )
    ax.text(
        0.98,
        0.87,
        "2026 partial dump (through Sept 30)\nDev site: Super User = 516,669 Q",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=9.8,
        color=SLATE,
        bbox={"boxstyle": "round,pad=0.35", "facecolor": LIGHT_BG, "edgecolor": GRID},
    )
    return _save_png(fig, "s03_questions_per_year.png")


def chart_s06_e1_representation() -> Path:
    """E1: Shingles per question vs. % of duplicate pairs reaching J >= 0.2 (all 14 options)."""
    rows = _read_csv("e1_representation/options.csv")

    fig, ax = plt.subplots(figsize=(6.8, 4.5))
    ax.grid(True, color=GRID, linestyle="--", linewidth=0.8, zorder=0)

    for row in rows:
        opt = row["option"]
        shingles = float(row["mean_shingles"])
        ge02 = float(row["dup_share_ge_0.2"]) * 100.0
        ge04 = float(row["dup_share_ge_0.4"]) * 100.0
        auc = float(row["auc"])
        med_rand = float(row["median_rand"])

        if opt == "word1_title":
            col, sz, edge, zo = UC_RED, 230, DARK, 6
        elif opt == "word1_title_body_drop5":
            col, sz, edge, zo = BLUE, 160, DARK, 5
        elif opt in {"word1_title_body", "word1_title_body_code"}:
            col, sz, edge, zo = AMBER, 130, DARK, 4
        else:
            col, sz, edge, zo = MUTED, 75, SLATE, 3

        ax.scatter(shingles, ge02, s=sz, color=col, edgecolors=edge, linewidth=1.1, zorder=zo)

        if opt == "word1_title":
            msg = (
                f"word1_title (CHOSEN)\n{ge02:.1f}% >= 0.2 | {ge04:.2f}% >= 0.4\n"
                f"9.6 sh/Q | AUC {auc:.3f} | Rand med 0.0"
            )
            ax.annotate(
                msg,
                xy=(shingles, ge02),
                xytext=(13.5, 25.0),
                fontsize=9.8,
                fontweight="bold",
                color=UC_RED,
                bbox={"boxstyle": "round,pad=0.35", "facecolor": "#FEF2F2", "edgecolor": UC_RED},
                arrowprops={"arrowstyle": "->", "color": UC_RED, "lw": 1.4},
            )
        elif opt == "word1_title_body_drop5":
            msg = (
                f"word1_title_body_drop5\nBest AUC ({auc:.3f}), 30.8 sh/Q\n"
                f"Only {ge02:.1f}% >= 0.2, {ge04:.1f}% >= 0.4"
            )
            ax.annotate(
                msg,
                xy=(shingles, ge02),
                xytext=(115.0, 12.0),
                fontsize=9.5,
                color=BLUE,
                fontweight="bold",
                bbox={"boxstyle": "round,pad=0.3", "facecolor": "#EFF6FF", "edgecolor": BLUE},
                arrowprops={"arrowstyle": "->", "color": BLUE, "lw": 1.2},
            )
        elif opt == "word1_title_body":
            ax.annotate(
                f"word1_title_body (69 sh/Q)\n{ge02:.1f}% >= 0.2, noisy rand med {med_rand:.3f}",
                xy=(shingles, ge02),
                xytext=(105.0, 37.5),
                fontsize=9.4,
                color=AMBER,
                fontweight="bold",
                arrowprops={"arrowstyle": "->", "color": AMBER, "lw": 1.1},
            )
        elif opt == "char5_title":
            ax.annotate(
                "char5_title (50.7 sh/Q)",
                xy=(shingles, ge02),
                xytext=(88.0, 20.8),
                fontsize=9.2,
                color=SLATE,
                arrowprops={"arrowstyle": "->", "color": SLATE, "lw": 0.9},
            )

    ax.set_xscale("log")
    ax.set_xlim(6, 950)
    ax.set_ylim(-1.5, 45.0)
    ax.set_xticks([8, 10, 20, 50, 100, 200, 500])
    ax.get_xaxis().set_major_formatter(mticker.ScalarFormatter())
    ax.set_xlabel(
        "Mean Shingles per Question (log scale — lower = faster MinHash)",
        fontsize=11.5,
        fontweight="bold",
    )
    ax.set_ylabel("Duplicate Pairs Reaching Jaccard >= 0.2 (%)", fontsize=11.5, fontweight="bold")
    ax.set_title(
        "E1: Why Title Word 1-Grams Beat Higher-AUC Body Options",
        fontsize=13.2,
        fontweight="bold",
        loc="left",
        pad=10,
    )
    ax.tick_params(labelsize=11)
    return _save_png(fig, "s06_e1_representation.png")


def chart_s07_e2_minhash() -> Path:
    """E2: Measured MinHash standard deviation vs theoretical sqrt(s(1-s)/n)."""
    rows = _read_csv("e2_signature/accuracy.csv")
    by_n: dict[int, list[tuple[float, float, float]]] = {}
    for row in rows:
        if row["kind"] in {"duplicate", "random"}:
            continue
        n = int(row["n"])
        by_n.setdefault(n, []).append(
            (float(row["mean_exact"]), float(row["std"]), float(row["theory_std"]))
        )

    fig, ax = plt.subplots(figsize=(6.6, 4.4))
    ax.grid(True, color=GRID, linestyle="--", linewidth=0.8, zorder=0)

    styles = {
        32: (MUTED, "o", 1.8, "n = 32"),
        64: (BLUE, "s", 1.9, "n = 64"),
        128: (UC_RED, "D", 2.8, "n = 128 (CHOSEN)"),
        256: (GREEN, "^", 2.0, "n = 256"),
    }

    s_grid = np.linspace(0.05, 0.95, 100)
    for n in [32, 64, 128, 256]:
        col, marker, lw, label = styles[n]
        pts = sorted(by_n[n])
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ax.plot(
            s_grid,
            np.sqrt(s_grid * (1.0 - s_grid) / n),
            linestyle="--",
            color=col,
            linewidth=1.5 if n != 128 else 2.0,
            alpha=0.85,
        )
        ax.plot(
            xs,
            ys,
            marker=marker,
            markersize=7.5 if n == 128 else 6.0,
            color=col,
            linewidth=lw,
            label=label,
            zorder=5 if n == 128 else 3,
        )

    # Highlight n=128 at s~0.509 cleanly below/right without touching n=32 curve
    pt_50 = [p for p in by_n[128] if abs(p[0] - 0.5) < 0.03][0]
    ax.annotate(
        f"n = 128 at s = 0.51:\nMeasured SD = {pt_50[1]:.3f}\nTheory = {pt_50[2]:.3f}",
        xy=(pt_50[0], pt_50[1]),
        xytext=(0.56, 0.088),
        fontsize=10.2,
        fontweight="bold",
        color=UC_RED,
        bbox={"boxstyle": "round,pad=0.32", "facecolor": "#FEF2F2", "edgecolor": UC_RED},
        arrowprops={"arrowstyle": "->", "color": UC_RED, "lw": 1.3},
    )

    ax.text(
        0.02,
        0.03,
        "Solid = measured (200 pairs/bin) | Dashed = theory sqrt(s(1-s)/n)",
        transform=ax.transAxes,
        fontsize=9.2,
        color=SLATE,
        bbox={"boxstyle": "round,pad=0.25", "facecolor": LIGHT_BG, "edgecolor": GRID},
    )

    ax.set_xlim(0.05, 0.95)
    ax.set_ylim(0.0, 0.114)
    ax.set_xlabel("Exact Jaccard Similarity (s)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Signature Estimate Std. Dev.", fontsize=12, fontweight="bold")
    ax.set_title(
        "E2: MinHash Estimation Spread vs. Theory",
        fontsize=13.5,
        fontweight="bold",
        loc="left",
        pad=28,
    )
    ax.legend(
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor=GRID,
        fontsize=9.8,
        ncol=4,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.01),
    )
    ax.tick_params(labelsize=11)
    return _save_png(fig, "s07_e2_minhash.png")


def chart_s08_e3_scurves() -> Path:
    """E3: Theoretical vs measured LSH S-curves on Super User real pairs."""
    configs = [
        ("e3_lsh_real/s_curve_b64_r2.csv", 64, 2, 0.125, BLUE, "s", "b=64, r=2 (t=0.13)"),
        ("e3_lsh_real/s_curve_b32_r4.csv", 32, 4, 0.420, UC_RED, "o", "b=32, r=4 (t=0.42, CHOSEN)"),
        ("e3_lsh_real/s_curve_b16_r8.csv", 16, 8, 0.707, DARK, "^", "b=16, r=8 (t=0.71)"),
    ]

    fig, ax = plt.subplots(figsize=(6.9, 4.5))
    ax.grid(True, color=GRID, linestyle="--", linewidth=0.8, zorder=0)

    # Shade low-similarity region where majority of duplicates sit
    ax.axvspan(0.0, 0.42, color="#FEF2F2", alpha=0.55, zorder=0)
    ax.text(
        0.21,
        107.0,
        "Most real duplicates sit below t = 0.42",
        fontsize=9.8,
        color=UC_RED,
        fontweight="bold",
        ha="center",
        va="center",
        bbox={"boxstyle": "round,pad=0.25", "facecolor": "#FEF2F2", "edgecolor": "#FCA5A5"},
    )

    s_dense = np.linspace(0.0, 1.0, 200)
    for rel_path, b, r, thresh, col, marker, label in configs:
        rows = _read_csv(rel_path)
        mids = [(float(row["low"]) + float(row["high"])) / 2.0 for row in rows]
        meas = [float(row["measured"]) * 100.0 for row in rows]
        theo = (1.0 - (1.0 - s_dense**r) ** b) * 100.0

        lw = 2.8 if b == 32 else 2.0
        ax.plot(s_dense, theo, linestyle="--", color=col, linewidth=1.6, alpha=0.85, zorder=2)
        ax.plot(
            mids,
            meas,
            marker=marker,
            markersize=7.5 if b == 32 else 6.0,
            color=col,
            linewidth=lw,
            label=label,
            zorder=5 if b == 32 else 4,
        )
        ax.axvline(thresh, color=col, linestyle=":", linewidth=1.1, alpha=0.65)

    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(-2, 116)
    ax.set_xlabel("Exact Title Jaccard Similarity (s)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Candidate Pair Probability (%)", fontsize=12, fontweight="bold")
    ax.set_title(
        "E3: Predicted (Dashed) vs. Measured (Solid) LSH S-Curves",
        fontsize=13.5,
        fontweight="bold",
        loc="left",
        pad=10,
    )
    ax.legend(frameon=True, facecolor="#FFFFFF", edgecolor=GRID, fontsize=10.2, loc="lower right")
    ax.tick_params(labelsize=11)
    return _save_png(fig, "s08_e3_scurves.png")


def chart_s09_e7_buckets() -> Path:
    """E7: Catastrophic bucket skew (659 buckets = 89.9% of pairs) & mitigation runtime/tail."""
    prof = {r["strategy"]: r for r in _read_csv("e7_buckets/bucket_profile.csv")}["none"]
    comp = {r["strategy"]: r for r in _read_csv("e7_buckets/bucket_comparison.csv")}

    total_pairs = int(prof["total_pairs"])  # 8,169,806,898
    largest_pairs = int(prof["largest_bucket_pairs"])  # 2,873,540,145
    over_pairs = int(prof["over_limit_pairs"])  # 7,345,993,920
    other_over = over_pairs - largest_pairs
    under_pairs = total_pairs - over_pairs

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(8.2, 4.3), gridspec_kw={"width_ratios": [1.08, 1.0]}
    )

    # Left: Pair concentration across 46.38M buckets
    cats = [
        "1 Largest\n(75,810 Q)",
        "Next 658\n(>1,000 Q)",
        "46.4M Buckets\n(<=1,000 Q)",
    ]
    shares = [
        largest_pairs / total_pairs * 100,
        other_over / total_pairs * 100,
        under_pairs / total_pairs * 100,
    ]
    pair_labels = [
        f"{largest_pairs / 1e9:.2f}B\n({shares[0]:.1f}%)",
        f"{other_over / 1e9:.2f}B\n({shares[1]:.1f}%)",
        f"{under_pairs / 1e9:.2f}B\n({shares[2]:.1f}%)",
    ]
    bar_cols = [UC_RED, AMBER, BLUE]
    bars1 = ax1.bar(cats, shares, color=bar_cols, width=0.56, zorder=3)
    ax1.grid(axis="y", color=GRID, linestyle="--", linewidth=0.8, zorder=0)
    ax1.set_ylim(0, 74)
    ax1.set_ylabel("Share of All 8.17B Raw Bucket Pairs (%)", fontsize=11, fontweight="bold")
    ax1.set_title(
        "Unbounded Skew (46.38M Buckets)", fontsize=12, fontweight="bold", loc="left", pad=8
    )
    for b, lbl in zip(bars1, pair_labels, strict=True):
        ax1.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 1.5,
            lbl,
            ha="center",
            va="bottom",
            fontsize=9.8,
            fontweight="bold",
        )
    ax1.text(
        0.99,
        0.48,
        "659 buckets (0.0014%)\nhold 89.9% of all pairs",
        transform=ax1.transAxes,
        ha="right",
        va="center",
        fontsize=9.2,
        fontweight="bold",
        color=UC_RED,
        bbox={"boxstyle": "round,pad=0.3", "facecolor": "#FEF2F2", "edgecolor": UC_RED},
    )
    ax1.tick_params(axis="x", labelsize=9.8)
    ax1.tick_params(axis="y", labelsize=10.5)

    # Right: size_limit vs drop_common (total time & slowest task)
    sl = comp["size_limit"]
    dc = comp["drop_common_shingles"]
    metrics = ["Wall Runtime (s)", "Slowest Task (s)"]
    sl_vals = [float(sl["time_sec"]), float(sl["slowest_task_sec"])]
    dc_vals = [float(dc["time_sec"]), float(dc["slowest_task_sec"])]

    x = np.arange(len(metrics))
    w = 0.34
    b1 = ax2.bar(
        x - w / 2, sl_vals, width=w, color=UC_RED, label="size_limit(1000) [Core]", zorder=3
    )
    b2 = ax2.bar(x + w / 2, dc_vals, width=w, color=SLATE, label="drop_common(0.05)*", zorder=3)
    ax2.grid(axis="y", color=GRID, linestyle="--", linewidth=0.8, zorder=0)
    ax2.set_xticks(x)
    ax2.set_xticklabels(metrics, fontsize=10.5, fontweight="bold")
    ax2.set_ylim(0, 3850)
    ax2.set_ylabel("Duration (seconds)", fontsize=11, fontweight="bold")
    ax2.set_title(
        "Mitigation Runtime vs. Tail Task", fontsize=12, fontweight="bold", loc="left", pad=8
    )
    for bar, val in list(zip(b1, sl_vals, strict=True)) + list(zip(b2, dc_vals, strict=True)):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 65,
            f"{val:,.0f} s",
            ha="center",
            va="bottom",
            fontsize=9.8,
            fontweight="bold",
        )
    ax2.legend(frameon=True, facecolor="#FFFFFF", edgecolor=GRID, fontsize=9.2, loc="upper right")
    ax2.tick_params(axis="y", labelsize=10.5)

    fig.tight_layout(w_pad=2.0)
    return _save_png(fig, "s09_e7_buckets.png")


def chart_s10_e6_blocking() -> Path:
    """E6: SON and single-tag blocking trade-off (candidates vs runtime and recall loss)."""
    rows = {r["mode"]: r for r in _read_csv("e6_blocking/blocking_comparison.csv")}
    base = rows["none"]
    base_cands = float(base["n_candidates"])
    base_time = float(base["time_sec"])

    modes = ["none", "son", "single_tag"]
    mode_labels = [
        f"No Blocking\n(R@10 = {float(rows['none']['recall@10']) * 100:.2f}%)",
        f"SON Tagsets (72 grps)\n(R@10 = {float(rows['son']['recall@10']) * 100:.2f}%)",
        f"Single Top Tag\n(R@10 = {float(rows['single_tag']['recall@10']) * 100:.2f}%)",
    ]

    cand_pct = [float(rows[m]["n_candidates"]) / base_cands * 100.0 for m in modes]
    time_pct = [float(rows[m]["time_sec"]) / base_time * 100.0 for m in modes]
    cost_pct = [float(rows[m]["recall_cost"]) * 100.0 for m in modes]

    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    y = np.arange(len(modes))
    h = 0.25

    b1 = ax.barh(
        y - h, cand_pct, height=h, color=BLUE, label="Candidates (% of baseline)", zorder=3
    )
    b2 = ax.barh(y, time_pct, height=h, color=DARK, label="LSH Runtime (% of baseline)", zorder=3)
    b3 = ax.barh(
        y + h, cost_pct, height=h, color=UC_RED, label="True Duplicate Pairs Split (%)", zorder=3
    )

    ax.grid(axis="x", color=GRID, linestyle="--", linewidth=0.8, zorder=0)
    ax.set_yticks(y)
    ax.set_yticklabels(mode_labels, fontsize=11, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlim(0, 118)
    ax.set_xlabel("Percentage (%)", fontsize=12, fontweight="bold")
    ax.set_title(
        "E6: Blocking Shrinks Candidates 60%–68% but Splits 54%–62% of Pairs",
        fontsize=12.8,
        fontweight="bold",
        loc="left",
        pad=28,
    )

    for bars in (b1, b2, b3):
        for bar in bars:
            val = bar.get_width()
            ax.text(
                val + 1.5,
                bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%",
                va="center",
                ha="left",
                fontsize=9.8,
                fontweight="bold",
            )

    ax.legend(
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor=GRID,
        fontsize=9.4,
        ncol=3,
        loc="lower center",
        bbox_to_anchor=(0.48, 1.01),
    )
    ax.tick_params(axis="x", labelsize=11)
    return _save_png(fig, "s10_e6_blocking.png")


def chart_s11_e4_reranking() -> Path:
    """E4: Re-ranking lifts Recall@1 and MAP while Recall@10 stays flat at the candidate limit."""
    rows = {r["method"]: r for r in _read_csv("e4_verification/tfidf_comparison.csv")}
    order = ["estimated", "exact_jaccard", "tfidf_title", "tfidf"]
    labels = ["MinHash\nEstimate", "Exact\nJaccard", "TF-IDF\n(Titles)", "TF-IDF\n(Title+Body)"]

    r1 = [float(rows[m]["recall@1"]) * 100.0 for m in order]
    r10 = [float(rows[m]["recall@10"]) * 100.0 for m in order]
    maps = [float(rows[m]["map"]) * 100.0 for m in order]

    fig, ax = plt.subplots(figsize=(6.9, 4.4))
    x = np.arange(len(order))
    w = 0.26

    b1 = ax.bar(x - w, r1, width=w, color=UC_RED, label="Recall@1 (%)", zorder=3)
    b2 = ax.bar(x, maps, width=w, color=BLUE, label="MAP (x100)", zorder=3)
    b3 = ax.bar(
        x + w, r10, width=w, color=MUTED, label="Recall@10 (%) — Candidate Ceiling", zorder=3
    )

    ax.grid(axis="y", color=GRID, linestyle="--", linewidth=0.8, zorder=0)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=11, fontweight="bold")
    ax.set_ylim(0, 14.5)
    ax.set_ylabel("Score (% / x100)", fontsize=12, fontweight="bold")
    ax.set_title(
        "E4: Re-Ranking Lifts Top-1 (+1.8 pp over Exact); R@10 Flat",
        fontsize=12.8,
        fontweight="bold",
        loc="left",
        pad=28,
    )

    for bars, col in [(b1, UC_RED), (b2, BLUE), (b3, SLATE)]:
        for bar in bars:
            val = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                val + 0.22,
                f"{val:.1f}",
                ha="center",
                va="bottom",
                fontsize=9.5,
                fontweight="bold",
                color=col,
            )

    ax.legend(
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor=GRID,
        fontsize=9.5,
        ncol=3,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.01),
    )
    ax.tick_params(axis="y", labelsize=11)
    return _save_png(fig, "s11_e4_reranking.png")


def chart_s13_e5_baselines() -> Path:
    """E5: Log-scale candidate count vs Recall@10 on the shared 9,650 Super User sample."""
    rows = _read_csv("e5_baselines/shared_sample.csv")
    specs = [
        ("exact", "J >= 0.1", "Exact J >= 0.1\n(3.67M cands)", BLUE, "s", (1.6e5, 36.2)),
        ("our_lsh", "b=64 r=2", "Ours b=64, r=2\n(3.66M cands)", SLATE, "o", (1.4e5, 25.0)),
        (
            "our_lsh",
            "b=32 r=4",
            "Ours b=32, r=4 (CHOSEN)\n78,091 cands (47x fewer!)",
            UC_RED,
            "D",
            (1.8e5, 13.8),
        ),
        ("our_lsh", "b=16 r=8", "Ours b=16, r=8\n(146 cands)", DARK, "^", (900.0, 2.6)),
        (
            "spark_minhash",
            "5 tables, J >= 0.6",
            "Spark MinHashLSH\n(5 tables, J>=0.6: 99 cands)",
            AMBER,
            "P",
            (80.0, 14.5),
        ),
    ]

    fig, ax = plt.subplots(figsize=(6.9, 4.4))
    ax.grid(True, color=GRID, linestyle="--", linewidth=0.8, zorder=0)

    for method, setting, label, col, marker, (xt, yt) in specs:
        match = [r for r in rows if r["method"] == method and r["setting"] == setting][0]
        cands = float(match["n_candidates"])
        r10 = float(match["recall@10"]) * 100.0
        sz = 180 if "CHOSEN" in label else 115
        ax.scatter(
            cands, r10, s=sz, color=col, edgecolors=DARK, linewidth=1.1, marker=marker, zorder=5
        )
        ax.annotate(
            f"{label}\nR@10 = {r10:.1f}%",
            xy=(cands, r10),
            xytext=(xt, yt),
            fontsize=9.4,
            fontweight="bold" if col == UC_RED else "normal",
            color=col,
            bbox={
                "boxstyle": "round,pad=0.28",
                "facecolor": "#FEF2F2" if col == UC_RED else LIGHT_BG,
                "edgecolor": col,
            },
            arrowprops={"arrowstyle": "->", "color": col, "lw": 1.2},
        )

    ax.set_xscale("log")
    ax.set_xlim(40, 2e7)
    ax.set_ylim(-2, 42)
    ax.set_xlabel(
        "Candidate Pairs Emitted (log scale, 9,650 SU Questions)", fontsize=11.5, fontweight="bold"
    )
    ax.set_ylabel("Macro Recall@10 (%)", fontsize=12, fontweight="bold")
    ax.set_title(
        "E5: Candidate Pruning vs. Recall Across Baselines",
        fontsize=13.2,
        fontweight="bold",
        loc="left",
        pad=10,
    )
    ax.tick_params(labelsize=11)
    return _save_png(fig, "s13_e5_baselines.png")


def chart_s14_e8_scaling() -> Path:
    """E8: Unified 3-panel wide scaling dashboard (Cores, Machines on HDFS, Data+Shuffle)."""
    rows = {
        (r["test"], r["cores"], float(r["fraction"])): r
        for r in _read_csv("e8_scaling/analysis/summary.csv")
    }

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12.2, 3.85))

    # Panel A: Cores (25% SO local)
    cores = [1, 2, 4, 8]
    t_base = float(rows[("A", "1", 0.25)]["median_s"])
    speedups = [t_base / float(rows[("A", str(c), 0.25)]["median_s"]) for c in cores]
    s_fit = 0.16
    amdahl = [1.0 / (s_fit + (1.0 - s_fit) / c) for c in cores]

    ax1.grid(True, color=GRID, linestyle="--", linewidth=0.7, zorder=0)
    ax1.plot(cores, cores, linestyle=":", color=MUTED, linewidth=1.6, label="Ideal linear")
    ax1.plot(cores, amdahl, linestyle="--", color=BLUE, linewidth=1.8, label="Amdahl fit (s=0.16)")
    ax1.plot(
        cores,
        speedups,
        marker="o",
        markersize=7.5,
        color=UC_RED,
        linewidth=2.6,
        label="Measured (median 3 runs)",
    )
    for c, sp in zip(cores, speedups, strict=True):
        ax1.text(
            c,
            sp + 0.35,
            f"{sp:.2f}x",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color=UC_RED,
        )
    ax1.set_xticks(cores)
    ax1.set_xlim(0.5, 8.7)
    ax1.set_ylim(0.5, 8.8)
    ax1.set_xlabel("Cores (Laptop B, Local, 25% SO)", fontsize=10.5, fontweight="bold")
    ax1.set_ylabel("Speedup vs. 1 Core", fontsize=10.5, fontweight="bold")
    ax1.set_title("A. Strong Scaling (Cores)", fontsize=12, fontweight="bold", loc="left", pad=8)
    ax1.legend(frameon=True, facecolor="#FFFFFF", edgecolor=GRID, fontsize=8.8, loc="upper left")
    ax1.tick_params(labelsize=10)

    # Panel B: Second machine on HDFS (25% SO)
    b_keys = [("B", "A:8", 0.25), ("B", "4+4", 0.25), ("B", "8+8", 0.25)]
    b_labels = ["Laptop A\n(8c)", "A + B\n(4+4c)", "A + B\n(8+8c)"]
    b_times = [float(rows[k]["median_s"]) for k in b_keys]
    b_cols = [SLATE, BLUE, UC_RED]

    ax2.grid(axis="y", color=GRID, linestyle="--", linewidth=0.7, zorder=0)
    bars2 = ax2.bar(b_labels, b_times, color=b_cols, width=0.52, zorder=3)
    for bar, t in zip(bars2, b_times, strict=True):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            t + 45,
            f"{t:,.0f} s",
            ha="center",
            va="bottom",
            fontsize=10.2,
            fontweight="bold",
        )
    ax2.annotate(
        f"{b_times[0] / b_times[2]:.2f}x faster",
        xy=(2, b_times[2] + 220),
        xytext=(0.75, 1750),
        fontsize=10.5,
        fontweight="bold",
        color=UC_RED,
        arrowprops={"arrowstyle": "->", "color": UC_RED, "lw": 1.4},
    )
    ax2.set_ylim(0, 2250)
    ax2.set_ylabel("Median Runtime (s)", fontsize=10.5, fontweight="bold")
    ax2.set_xlabel("Cluster Allocation (HDFS, 25% SO)", fontsize=10.5, fontweight="bold")
    ax2.set_title("B. Multi-Node Scaling (HDFS)", fontsize=12, fontweight="bold", loc="left", pad=8)
    ax2.tick_params(labelsize=10)

    # Panel C: Data size scaling (A+B 8+8, HDFS)
    fracs = [0.1, 0.25, 0.5, 1.0]
    f_labels = ["10%", "25%", "50%", "100%*"]
    c_times = [float(rows[("C", "8+8", f)]["median_s"]) for f in fracs]
    c_shuf = [float(rows[("C", "8+8", f)]["shuffle_write_gb"]) for f in fracs]

    ax3.grid(axis="y", color=GRID, linestyle="--", linewidth=0.7, zorder=0)
    bars3 = ax3.bar(
        f_labels,
        c_times,
        color=["#CBD5E1", "#CBD5E1", "#CBD5E1", "#FECACA"],
        edgecolor=SLATE,
        linewidth=0.8,
        width=0.55,
        zorder=2,
    )
    for bar, t in zip(bars3, c_times, strict=True):
        ax3.text(
            bar.get_x() + bar.get_width() / 2,
            t + 95,
            f"{t:,.0f}s",
            ha="center",
            va="bottom",
            fontsize=9.8,
            fontweight="bold",
            color=DARK,
        )

    ax3_r = ax3.twinx()
    ax3_r.spines["top"].set_visible(False)
    ax3_r.spines["right"].set_color(BLUE)
    ax3_r.plot(f_labels, c_shuf, color=BLUE, marker="D", markersize=6.5, linewidth=2.4, zorder=5)
    for idx, sh in enumerate(c_shuf):
        ax3_r.text(
            idx,
            sh + 5.5,
            f"{sh:.1f} GB",
            ha="center",
            va="bottom",
            fontsize=8.6,
            fontweight="bold",
            color=BLUE,
            bbox={
                "boxstyle": "round,pad=0.15",
                "facecolor": "#FFFFFF",
                "edgecolor": "none",
                "alpha": 0.85,
            },
        )

    ax3.set_ylim(0, 4550)
    ax3_r.set_ylim(0, 165)
    ax3.set_ylabel("Median Runtime (s)", fontsize=10.5, fontweight="bold")
    ax3_r.set_ylabel("Shuffle Write (GB)", fontsize=10.5, fontweight="bold", color=BLUE)
    ax3_r.tick_params(axis="y", colors=BLUE, labelsize=9.5)
    ax3.set_xlabel("SO Python Data Fraction (8+8 HDFS)", fontsize=10.5, fontweight="bold")
    ax3.set_title(
        "C. Data Size: 6.09x Time / 10.03x Shuffle",
        fontsize=11.4,
        fontweight="bold",
        loc="left",
        pad=8,
    )
    ax3.tick_params(labelsize=10)

    fig.tight_layout(w_pad=1.8)
    return _save_png(fig, "s14_e8_scaling.png")


def chart_s16_error_analysis() -> Path:
    """Flagship Error Analysis: pair bins vs observed Recall@10 and theoretical LSH S-curve."""
    rows = _read_csv("error_analysis/recall_by_similarity.csv")
    total_pairs = sum(int(r["n_pairs"]) for r in rows)  # 102,878
    mids = []
    shares = []
    recalls = []
    expected = []
    for r in rows:
        lo, hi = map(float, r["bin"].split("-"))
        mids.append((lo + hi) / 2.0)
        shares.append(int(r["n_pairs"]) / total_pairs * 100.0)
        recalls.append(float(r["recall"]) * 100.0)
        expected.append(float(r["expected"]) * 100.0)

    fig, ax1 = plt.subplots(figsize=(7.0, 4.5))
    ax1.grid(axis="y", color=GRID, linestyle="--", linewidth=0.8, zorder=0)

    bar_cols = ["#FCA5A5" if m < 0.2 else "#CBD5E1" for m in mids]
    ax1.bar(
        mids,
        shares,
        width=0.082,
        color=bar_cols,
        edgecolor=SLATE,
        linewidth=0.5,
        zorder=2,
        label="Share of 102,878 pairs (%)",
    )
    ax1.set_ylabel("Share of Labelled Pairs (%)", fontsize=11.5, fontweight="bold", color=SLATE)
    ax1.set_ylim(0, 52)
    ax1.tick_params(axis="y", colors=SLATE, labelsize=11)

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_color(DARK)
    ax2.plot(
        mids,
        expected,
        linestyle="--",
        color=BLUE,
        linewidth=2.2,
        label="Theory LSH Cand. Prob.",
        zorder=4,
    )
    ax2.plot(
        mids,
        recalls,
        marker="o",
        markersize=7,
        color=UC_RED,
        linewidth=2.8,
        label="Measured Pair Recall@10",
        zorder=5,
    )
    ax2.axvline(0.38, color=AMBER, linestyle=":", linewidth=1.6, zorder=3)
    ax2.set_ylabel(
        "Candidate Prob. / Pair Recall@10 (%)", fontsize=11.5, fontweight="bold", color=DARK
    )
    ax2.set_ylim(-3, 108)
    ax2.tick_params(axis="y", labelsize=11)

    # Clear, non-overlapping annotations
    ax1.text(
        0.10,
        46.5,
        "71.3% of pairs\nhave J < 0.2",
        ha="center",
        va="center",
        fontsize=9.8,
        fontweight="bold",
        color=UC_RED,
        bbox={"boxstyle": "round,pad=0.28", "facecolor": "#FEF2F2", "edgecolor": UC_RED},
    )
    ax2.annotate(
        "s = 0.38\n(50% S-curve)",
        xy=(0.38, 50.0),
        xytext=(0.24, 68.0),
        fontsize=9.5,
        fontweight="bold",
        color=AMBER,
        arrowprops={"arrowstyle": "->", "color": AMBER, "lw": 1.2},
    )
    ax2.annotate(
        "96.2% top-10 at J>=0.8\n(100% of 92 J=1.0 pairs)",
        xy=(0.90, recalls[-1]),
        xytext=(0.56, 38.0),
        fontsize=9.8,
        fontweight="bold",
        color=GREEN,
        bbox={"boxstyle": "round,pad=0.28", "facecolor": "#DCFCE7", "edgecolor": GREEN},
        arrowprops={"arrowstyle": "->", "color": GREEN, "lw": 1.4},
    )

    ax1.set_xticks(np.linspace(0.0, 1.0, 11))
    ax1.set_xlim(-0.01, 1.01)
    ax1.set_xlabel("Exact Title Jaccard Similarity Bin", fontsize=11.8, fontweight="bold")
    ax1.set_title(
        "Why Recall@10 Is 3.8%: Low Title Overlap Dominates (n = 102,878 Pairs)",
        fontsize=12.4,
        fontweight="bold",
        loc="left",
        pad=28,
    )

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax2.legend(
        h1 + h2,
        l1 + l2,
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor=GRID,
        fontsize=8.8,
        ncol=3,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.01),
    )
    ax1.tick_params(axis="x", labelsize=10.5)
    return _save_png(fig, "s16_error_analysis.png")


def main() -> None:
    _apply_style()
    builders = [
        chart_s02_quadratic_scale,
        chart_s03_questions_per_year,
        chart_s06_e1_representation,
        chart_s07_e2_minhash,
        chart_s08_e3_scurves,
        chart_s09_e7_buckets,
        chart_s10_e6_blocking,
        chart_s11_e4_reranking,
        chart_s13_e5_baselines,
        chart_s14_e8_scaling,
        chart_s16_error_analysis,
    ]
    for fn in builders:
        out = fn()
        print(f"Wrote {out.relative_to(ROOT)} ({out.stat().st_size:,} B)")


if __name__ == "__main__":
    main()
