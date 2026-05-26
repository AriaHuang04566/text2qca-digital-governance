"""Visualization helpers for Text2QCA."""
from __future__ import annotations

import textwrap

import matplotlib.pyplot as plt
import pandas as pd


def add_configuration_ids(solution_df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of solution_df with short configuration IDs C1, C2, ..."""
    df = solution_df.copy()
    if df.empty:
        return df
    if "config_id" not in df.columns:
        df.insert(0, "config_id", [f"C{i + 1}" for i in range(len(df))])
    return df


def plot_membership_heatmap(
    qca_df: pd.DataFrame,
    condition_cols: list[str],
    case_id_col: str = "case_id",
):
    """Create a membership heatmap figure."""
    data = qca_df[condition_cols].astype(float)
    fig, ax = plt.subplots(figsize=(max(7, len(condition_cols) * 1.4), max(4, len(qca_df) * 0.25)))
    im = ax.imshow(data.values, aspect="auto", vmin=0, vmax=1)
    ax.set_xticks(range(len(condition_cols)))
    ax.set_xticklabels(condition_cols, rotation=45, ha="right")
    labels = qca_df[case_id_col].astype(str).tolist() if case_id_col in qca_df.columns else [str(i + 1) for i in range(len(qca_df))]
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels)
    ax.set_xlabel("QCA conditions and outcome")
    ax.set_ylabel("Cases")
    ax.set_title("Calibrated membership heatmap")
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Membership")
    fig.tight_layout()
    return fig


def plot_consistency_coverage(solution_df: pd.DataFrame, label_mode: str = "short"):
    """Create a consistency-coverage scatter plot.

    label_mode:
    - "short": annotate points with C1, C2, ... using small offsets.
    - "none": do not annotate points; recommended when configurations overlap.
    """
    fig, ax = plt.subplots(figsize=(8, 5.5))
    if solution_df.empty:
        ax.text(0.5, 0.5, "No solution configuration meets the selected thresholds.", ha="center", va="center")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
    else:
        df = add_configuration_ids(solution_df)
        sizes = df["n_cases"].astype(float).clip(lower=1) * 90
        ax.scatter(df["coverage"], df["consistency"], s=sizes, alpha=0.7)

        if label_mode == "short":
            # Offset labels within identical/similar coordinates to reduce collisions.
            offsets = [(8, 8), (8, -12), (-18, 8), (-18, -12), (18, 18), (18, -22), (-28, 18), (-28, -22)]
            coord_counts = {}
            for _, row in df.iterrows():
                key = (round(float(row["coverage"]), 3), round(float(row["consistency"]), 3))
                idx = coord_counts.get(key, 0)
                coord_counts[key] = idx + 1
                xytext = offsets[idx % len(offsets)]
                ax.annotate(
                    row["config_id"],
                    (row["coverage"], row["consistency"]),
                    xytext=xytext,
                    textcoords="offset points",
                    fontsize=9,
                    weight="bold",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", alpha=0.75, lw=0),
                )

        ax.set_xlim(0, 1.05)
        ax.set_ylim(0, 1.05)
    ax.set_xlabel("Coverage")
    ax.set_ylabel("Consistency")
    ax.set_title("Solution configurations: consistency and coverage")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def plot_configuration_key(solution_df: pd.DataFrame):
    """Create a readable text figure mapping C1/C2 labels to full configurations."""
    df = add_configuration_ids(solution_df)
    height = max(2.5, 0.75 * max(len(df), 1) + 1.2)
    fig, ax = plt.subplots(figsize=(11, height))
    ax.axis("off")

    if df.empty:
        text = "No solution configuration meets the selected thresholds."
    else:
        lines = []
        for _, row in df.iterrows():
            line = (
                f"{row['config_id']}: {row['configuration']}  "
                f"[n={row['n_cases']}, consistency={row['consistency']:.3f}, coverage={row['coverage']:.3f}]"
            )
            lines.append(textwrap.fill(line, width=120, subsequent_indent="    "))
        text = "Configuration key\n\n" + "\n\n".join(lines)

    ax.text(0.01, 0.98, text, va="top", ha="left", fontsize=10, family="monospace")
    fig.tight_layout()
    return fig
