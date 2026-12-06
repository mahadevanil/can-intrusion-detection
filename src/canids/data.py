"""Load the HCRL Car-Hacking dataset into one tidy table per capture.

Attack captures are CSV rows:
    Timestamp, CAN ID (hex), DLC, DATA[0..7] (hex), Flag
Flag is "T" for an injected frame and "R" for a normal one. A frame with
DLC < 8 has fewer byte fields; depending on the copy, the flag either moves
left (right after the last byte) or stays in the last column with the unused
byte fields empty. Both layouts are handled.

The attack-free capture is a text log, one frame per line:
    Timestamp: 1479121434.850202  ID: 0350  000  DLC: 8  05 28 84 66 6d 00 00 a2

Every loader returns the same columns:
    t        float64  seconds since the first frame of the capture
    can_id   int32
    dlc      int8
    b0..b7   int16    byte value, or -1 when the byte is not in the frame
    attack   bool     True for injected frames
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

ATTACKS = {
    "dos": "DoS_dataset.csv",
    "fuzzy": "Fuzzy_dataset.csv",
    "gear": "gear_dataset.csv",
    "rpm": "RPM_dataset.csv",
}
NORMAL = "normal_run_data.txt"
BYTE_COLS = [f"b{i}" for i in range(8)]
COLUMNS = ["t", "can_id", "dlc", *BYTE_COLS, "attack"]

_HEX = {f"{i:02x}": i for i in range(256)}
_LINE = re.compile(
    r"Timestamp:\s*([\d.]+)\s+ID:\s*([0-9a-fA-F]+)\s+(?:\S+\s+)?DLC:\s*(\d)[ \t]*([0-9a-fA-F \t]*)"
)


def _hex_ids(ids: pd.Series) -> np.ndarray:
    """Hex strings to ints, parsing each distinct ID once (there are few)."""
    ids = ids.str.strip().str.lower()
    lookup = {s: int(s, 16) for s in ids.unique()}
    return ids.map(lookup).to_numpy(np.int32)


def _tidy(t: np.ndarray, can_id: np.ndarray, dlc: np.ndarray,
          data: np.ndarray, attack: np.ndarray) -> pd.DataFrame:
    df = pd.DataFrame({"t": t - t.min() if len(t) else t, "can_id": can_id,
                       "dlc": dlc.astype(np.int8)})
    for i, col in enumerate(BYTE_COLS):
        df[col] = data[:, i].astype(np.int16)
    df["attack"] = attack.astype(bool)
    return df.sort_values("t", kind="stable").reset_index(drop=True)[COLUMNS]


def read_attack_csv(path: str | Path) -> pd.DataFrame:
    """One attack capture (DoS, fuzzy, gear or RPM spoofing)."""
    raw = pd.read_csv(path, header=None, names=range(12), dtype=str,
                      skipinitialspace=True, keep_default_na=False)
    t = pd.to_numeric(raw[0], errors="coerce")
    raw, t = raw[t.notna()], t[t.notna()].to_numpy(np.float64)  # drops a header row if present
    dlc = raw[2].astype(int).to_numpy()
    if ((dlc < 0) | (dlc > 8)).any():
        raise ValueError(f"{path}: DLC outside 0..8")

    cells = raw.to_numpy(object)
    rows = np.arange(len(raw))
    # Flag sits in the last column when it is filled, otherwise right after the last byte.
    flag = np.where(cells[:, 11] != "", cells[:, 11], cells[rows, 3 + dlc])
    bad = ~np.isin(flag, ["T", "R"])
    if bad.any():
        raise ValueError(f"{path}: {bad.sum()} rows with no T/R flag")

    data = np.full((len(raw), 8), -1, np.int16)
    for i in range(8):
        present = dlc > i
        data[present, i] = raw[3 + i][present].str.lower().map(_HEX).fillna(-1).to_numpy(np.int16)
    return _tidy(t, _hex_ids(raw[1]), dlc, data, flag == "T")


def read_normal_txt(path: str | Path) -> pd.DataFrame:
    """The attack-free capture (text log)."""
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    rows = _LINE.findall(text)
    if not rows:
        raise ValueError(f"{path}: no 'Timestamp: ... ID: ... DLC: ...' lines found")
    t = np.array([r[0] for r in rows], np.float64)
    dlc = np.array([int(r[2]) for r in rows], np.int8)
    data = np.full((len(rows), 8), -1, np.int16)
    for j, r in enumerate(rows):
        values = r[3].split()[: dlc[j]]
        data[j, : len(values)] = [int(v, 16) for v in values]
    ids = _hex_ids(pd.Series([r[1] for r in rows]))
    return _tidy(t, ids, dlc, data, np.zeros(len(rows), bool))


def find_raw_dir(root: str | Path) -> Path:
    """The folder holding the capture files, searched for under root
    (on Kaggle the dataset sits a few levels down in /kaggle/input)."""
    root = Path(root)
    for name in (*ATTACKS.values(), NORMAL):
        hits = sorted(root.rglob(name))
        if hits:
            return hits[0].parent
    raise FileNotFoundError(f"no Car-Hacking capture files under {root}")


def load(raw_dir: str | Path, name: str) -> pd.DataFrame:
    """Load one capture by short name: dos, fuzzy, gear, rpm or normal."""
    raw_dir = Path(raw_dir)
    if name == "normal":
        return read_normal_txt(raw_dir / NORMAL)
    if name not in ATTACKS:
        raise KeyError(f"unknown capture {name!r}; use one of {[*ATTACKS, 'normal']}")
    return read_attack_csv(raw_dir / ATTACKS[name])


def available(raw_dir: str | Path) -> list[str]:
    """Short names of the captures present in raw_dir."""
    raw_dir = Path(raw_dir)
    names = [k for k, f in ATTACKS.items() if (raw_dir / f).exists()]
    return names + (["normal"] if (raw_dir / NORMAL).exists() else [])
