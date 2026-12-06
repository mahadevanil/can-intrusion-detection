"""A rule-based detector that learns only from attack-free traffic.

Each CAN ID on a real bus is sent on a fixed schedule (every 10 ms, 20 ms,
100 ms ...). The rule learns, from normal driving only:

  * which IDs exist on this car, and
  * the shortest gap normally seen between two frames of each ID.

A frame is flagged when its ID was never seen, or when it arrives much
sooner after the previous frame with the same ID than normal traffic ever
does. It needs no attack data, which makes it the honest baseline for every
learned model that comes later: a model has to beat this to be worth it.

Known limitation: when an attacker injects frames between genuine ones, the
genuine frame right after an injected one also arrives "too soon" and gets
flagged. That shows up as false positives on the spoofing captures.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd


@dataclass
class RateRule:
    slack: float = 0.5        # flag gaps shorter than slack x the normal minimum
    quantile: float = 0.001   # "normal minimum" ignores the fastest 0.1% as jitter
    known_ids: set[int] = field(default_factory=set)
    min_gap: dict[int, float] = field(default_factory=dict)

    def fit(self, normal: pd.DataFrame) -> "RateRule":
        """Learn from frames with the feature column dt_same_id (see features.py).
        Injected frames, if any are present, are ignored."""
        normal = normal[~normal["attack"]]
        self.known_ids = set(normal["can_id"].unique().tolist())
        gaps = normal.dropna(subset=["dt_same_id"]).groupby("can_id")["dt_same_id"]
        self.min_gap = gaps.quantile(self.quantile).to_dict()
        return self

    def predict(self, df: pd.DataFrame) -> np.ndarray:
        """True for frames the rule flags as injected."""
        if not self.known_ids:
            raise RuntimeError("call fit() first")
        unknown = ~df["can_id"].isin(self.known_ids)
        limit = df["can_id"].map(self.min_gap) * self.slack
        too_fast = (df["dt_same_id"] < limit).fillna(False)
        return (unknown | too_fast).to_numpy()
