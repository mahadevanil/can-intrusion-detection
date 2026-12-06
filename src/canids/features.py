"""Per-frame features that only look backwards in time.

Every feature uses frames at or before the current one, so the same code
can run on a live bus: nothing here peeks at the future.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .data import BYTE_COLS

FEATURES = ["can_id", "dlc", *BYTE_COLS, "dt_prev", "dt_same_id", "load_10ms", "bytes_changed"]


def add_features(df: pd.DataFrame, window: float = 0.010) -> pd.DataFrame:
    """Return a copy of a capture with timing and payload features added.

    dt_prev        seconds since the previous frame on the bus
    dt_same_id     seconds since the previous frame with this CAN ID
                   (NaN for the first frame of each ID)
    load_10ms      earlier frames less than `window` seconds old (bus load)
    bytes_changed  data bytes that differ from the previous frame with this
                   ID (8 for the first frame of each ID)
    """
    df = df.sort_values("t", kind="stable").reset_index(drop=True).copy()
    t = df["t"].to_numpy()
    df["dt_prev"] = np.diff(t, prepend=np.nan)
    df["dt_same_id"] = df.groupby("can_id", sort=False)["t"].diff()
    df["load_10ms"] = np.arange(len(t)) - np.searchsorted(t, t - window, side="right")
    prev = df.groupby("can_id", sort=False)[BYTE_COLS].shift()
    df["bytes_changed"] = (df[BYTE_COLS].to_numpy() != prev.to_numpy()).sum(axis=1).astype(np.int8)
    return df
