"""Scores for a detector, reported per capture."""

from __future__ import annotations

import numpy as np
import pandas as pd


def scores(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    """Precision, recall, F1 and false-positive rate, with attack as positive.

    The false-positive rate matters most in a car: at ~2,000 frames a second,
    even 0.1% means two false alarms every second.
    """
    y_true, y_pred = np.asarray(y_true, bool), np.asarray(y_pred, bool)
    tp = int((y_true & y_pred).sum())
    fp = int((~y_true & y_pred).sum())
    fn = int((y_true & ~y_pred).sum())
    tn = int((~y_true & ~y_pred).sum())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    fpr = fp / (fp + tn) if fp + tn else 0.0
    return {"frames": len(y_true), "attacks": tp + fn, "precision": precision,
            "recall": recall, "f1": f1, "fpr": fpr}


def table(rows: dict[str, dict[str, float]]) -> pd.DataFrame:
    """One row per capture, rounded for a README."""
    df = pd.DataFrame.from_dict(rows, orient="index")
    for col in ("precision", "recall", "f1"):
        df[col] = df[col].round(4)
    df["fpr"] = df["fpr"].round(6)
    return df
