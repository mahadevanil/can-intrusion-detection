"""Train/test splits that do not leak.

CAN frames are strongly correlated in time: a random row split puts nearly
identical neighbouring frames on both sides and inflates every score. So we
split by time, and for the main experiment we hold out a whole attack type.
"""

from __future__ import annotations

import pandas as pd


def time_split(df: pd.DataFrame, train_frac: float = 0.7) -> tuple[pd.DataFrame, pd.DataFrame]:
    """First train_frac of the capture's duration for training, the rest for testing."""
    cut = df["t"].min() + train_frac * (df["t"].max() - df["t"].min())
    return df[df["t"] < cut], df[df["t"] >= cut]


def leave_one_attack_out(captures: dict[str, pd.DataFrame],
                         held_out: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Train on every capture except held_out; test on held_out alone.

    This asks the real question: does the detector catch an attack type it
    has never seen? Each capture keeps its own name in a `capture` column.
    """
    if held_out not in captures:
        raise KeyError(held_out)
    train = pd.concat([d.assign(capture=k) for k, d in captures.items() if k != held_out],
                      ignore_index=True)
    return train, captures[held_out].assign(capture=held_out)
