import numpy as np
import pandas as pd
import pytest

import canids
from canids.data import read_attack_csv, read_normal_txt

SHIFTED = """\
1478198376.389427,0316,8,05,21,68,09,21,21,00,6f,R
1478198376.389636,018f,8,fe,5b,00,00,00,3c,00,00,R
1478198376.389864,0260,2,19,21,R
1478198376.390000,0000,8,00,00,00,00,00,00,00,00,T
"""
PADDED = """\
Timestamp,CAN ID,DLC,DATA[0],DATA[1],DATA[2],DATA[3],DATA[4],DATA[5],DATA[6],DATA[7],Flag
1478198376.389864,0260,2,19,21,,,,,,,R
1478198376.390000,0000,0,,,,,,,,,T
"""
NORMAL = """\
Timestamp: 1479121434.850202        ID: 0350    000    DLC: 8    05 28 84 66 6d 00 00 a2
Timestamp: 1479121434.850423        ID: 02c0    000    DLC: 2    14 00
"""


def write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text)
    return p


def test_attack_csv_with_flag_after_last_byte(tmp_path):
    df = read_attack_csv(write(tmp_path, "a.csv", SHIFTED))
    assert list(df.columns) == ["t", "can_id", "dlc", *canids.BYTE_COLS, "attack"]
    assert df["attack"].tolist() == [False, False, False, True]
    short = df[df["can_id"] == 0x260].iloc[0]
    assert (short["dlc"], short["b0"], short["b1"], short["b2"]) == (2, 0x19, 0x21, -1)
    assert df["t"].iloc[0] == 0.0


def test_attack_csv_with_padded_columns_and_header(tmp_path):
    df = read_attack_csv(write(tmp_path, "a.csv", PADDED))
    assert df["attack"].tolist() == [False, True]
    assert df[canids.BYTE_COLS].iloc[1].tolist() == [-1] * 8


def test_attack_csv_without_flag_is_an_error(tmp_path):
    with pytest.raises(ValueError):
        read_attack_csv(write(tmp_path, "a.csv", "1.0,0316,2,05,21,X\n"))


def test_normal_log(tmp_path):
    df = read_normal_txt(write(tmp_path, "n.txt", NORMAL))
    assert df["can_id"].tolist() == [0x350, 0x2C0]
    assert df.loc[1, ["b0", "b1", "b2"]].tolist() == [0x14, 0, -1]
    assert not df["attack"].any()


def test_find_raw_dir_searches_down(tmp_path):
    deep = tmp_path / "kaggle" / "input" / "car-hacking"
    deep.mkdir(parents=True)
    write(deep, "normal_run_data.txt", NORMAL)
    assert canids.find_raw_dir(tmp_path) == deep
    assert canids.available(deep) == ["normal"]


def frames(rows):
    """rows of (t, can_id, attack) with a constant payload."""
    df = pd.DataFrame(rows, columns=["t", "can_id", "attack"])
    df["dlc"] = 8
    for c in canids.BYTE_COLS:
        df[c] = 0
    return df


def periodic(ids_periods, seconds):
    rows = [(k * p + i * 1e-4, cid, False)
            for i, (cid, p) in enumerate(ids_periods) for k in range(int(seconds / p))]
    return frames(rows)


def test_features_look_only_backwards():
    df = canids.add_features(frames([(0.0, 1, False), (0.004, 2, False),
                                      (0.010, 1, False), (0.030, 1, False)]))
    assert np.isnan(df["dt_same_id"].iloc[0])
    assert df["dt_same_id"].iloc[2] == pytest.approx(0.010)
    assert df["dt_prev"].iloc[1] == pytest.approx(0.004)
    assert df["load_10ms"].tolist() == [0, 1, 1, 0]
    assert df["bytes_changed"].tolist() == [8, 8, 0, 0]


def test_rate_rule_flags_unknown_ids_and_bursts():
    normal = canids.add_features(periodic([(0x100, 0.010), (0x200, 0.020)], 2.0))
    rule = canids.RateRule().fit(normal)
    assert rule.known_ids == {0x100, 0x200}

    attack = periodic([(0x100, 0.010)], 1.0)
    injected = frames([(0.5 + k * 0.001, 0x100, True) for k in range(1, 4)]
                      + [(0.7, 0x000, True)])
    df = canids.add_features(pd.concat([attack, injected], ignore_index=True))
    flagged = rule.predict(df)
    assert flagged[df["attack"].to_numpy()].all()
    s = canids.scores(df["attack"], flagged)
    assert s["recall"] == 1.0 and s["fpr"] < 0.02


def test_scores():
    s = canids.scores([1, 1, 0, 0], [1, 0, 1, 0])
    assert (s["precision"], s["recall"], s["f1"], s["fpr"]) == (0.5, 0.5, 0.5, 0.5)


def test_leave_one_attack_out():
    caps = {k: frames([(0.0, 1, k == "dos")]) for k in ("dos", "fuzzy", "normal")}
    train, test = canids.leave_one_attack_out(caps, "dos")
    assert set(train["capture"]) == {"fuzzy", "normal"} and set(test["capture"]) == {"dos"}


def test_time_split_keeps_order():
    df = frames([(t, 1, False) for t in np.linspace(0, 10, 101)])
    train, test = canids.time_split(df, 0.7)
    assert train["t"].max() < test["t"].min()
