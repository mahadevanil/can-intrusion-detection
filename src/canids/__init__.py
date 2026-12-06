"""CAN bus intrusion detection, built to run on in-vehicle edge hardware."""

from .baseline import RateRule
from .data import ATTACKS, BYTE_COLS, available, find_raw_dir, load
from .evaluate import scores, table
from .features import FEATURES, add_features
from .splits import leave_one_attack_out, time_split

__all__ = ["ATTACKS", "BYTE_COLS", "FEATURES", "RateRule", "add_features", "available",
           "find_raw_dir", "leave_one_attack_out", "load", "scores", "table", "time_split"]
__version__ = "0.1.0"
