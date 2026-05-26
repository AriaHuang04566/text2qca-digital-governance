"""Calibration utilities for converting raw scores into QCA memberships."""
from __future__ import annotations

import numpy as np
import pandas as pd


def crisp_calibrate(values: pd.Series, threshold: float = 0.60) -> pd.Series:
    """Convert raw scores to crisp-set membership using a threshold."""
    return (pd.to_numeric(values, errors="coerce") >= threshold).astype(int)


def fuzzy_direct_calibrate(
    values: pd.Series,
    full_out: float = 0.25,
    crossover: float = 0.50,
    full_in: float = 0.75,
) -> pd.Series:
    """Piecewise direct calibration into fuzzy-set membership.

    Values below full_out are assigned 0; values above full_in are assigned 1.
    Values between full_out and crossover are linearly mapped to 0-0.5; values
    between crossover and full_in are linearly mapped to 0.5-1.
    """
    if not (full_out < crossover < full_in):
        raise ValueError("Calibration anchors must satisfy full_out < crossover < full_in.")

    x = pd.to_numeric(values, errors="coerce").astype(float)
    y = pd.Series(np.nan, index=x.index, dtype=float)

    y[x <= full_out] = 0.0
    y[x >= full_in] = 1.0

    lower = (x > full_out) & (x < crossover)
    y[lower] = 0.5 * (x[lower] - full_out) / (crossover - full_out)

    upper = (x >= crossover) & (x < full_in)
    y[upper] = 0.5 + 0.5 * (x[upper] - crossover) / (full_in - crossover)

    return y.clip(0, 1).round(3)


def calibrate_score_table(
    score_df: pd.DataFrame,
    prototype_df: pd.DataFrame,
    mode: str = "crisp",
    threshold: float = 0.60,
    full_out: float = 0.25,
    crossover: float = 0.50,
    full_in: float = 0.75,
    include_types: tuple[str, ...] = ("condition",),
) -> pd.DataFrame:
    """Create calibrated membership columns for selected prototype types."""
    if "type" not in prototype_df.columns:
        prototype_df = prototype_df.copy()
        prototype_df["type"] = "condition"

    selected = prototype_df[prototype_df["type"].astype(str).str.lower().isin(include_types)]
    out = pd.DataFrame(index=score_df.index)

    for _, row in selected.iterrows():
        condition = str(row["condition_name"]).strip()
        score_col = f"{condition}_score"
        if score_col not in score_df.columns:
            continue
        if mode == "crisp":
            out[condition] = crisp_calibrate(score_df[score_col], threshold)
        elif mode == "fuzzy":
            out[condition] = fuzzy_direct_calibrate(score_df[score_col], full_out, crossover, full_in)
        else:
            raise ValueError("mode must be either 'crisp' or 'fuzzy'.")
    return out


def prepare_existing_outcome(values: pd.Series, threshold: float = 0.5) -> pd.Series:
    """Convert an existing outcome column to 0/1 or fuzzy numeric membership."""
    numeric = pd.to_numeric(values, errors="coerce")
    if numeric.notna().all():
        # If values are already between 0 and 1, keep them; otherwise threshold.
        if numeric.min() >= 0 and numeric.max() <= 1:
            return numeric.round(3)
        return (numeric >= threshold).astype(int)

    truthy = {"1", "yes", "y", "true", "positive", "responsive", "有效", "是", "有"}
    return values.astype(str).str.strip().str.lower().isin(truthy).astype(int)
