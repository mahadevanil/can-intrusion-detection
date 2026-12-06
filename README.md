# CAN bus intrusion detection

Detects injected frames on a car's CAN bus, small and fast enough to run on
the in-vehicle hardware that would have to run it.

ECUs in a car talk over CAN, a bus with no sender authentication: any node
can send any message ID. An attacker with access to one node (through the
OBD-II port, a telematics unit or a compromised ECU) can flood the bus or
spoof messages such as engine RPM or the selected gear. UN Regulation 155
now requires carmakers to detect attacks like these.

**Status:** week 1 of 4, data loading and the rule-based baseline.

## What this project measures

Most published results on this dataset report around 99.9% accuracy. That
number mostly shows that a model recognises attacks it was trained on. This
project asks three harder questions:

1. **Unseen attacks.** Train on three attack types, test on the fourth
   (leave-one-attack-out), and compare with a model trained only on normal
   driving.
2. **False alarms per hour.** A bus carries about 2,000 frames a second, so a
   0.1% false-positive rate means two false alarms every second. Results are
   reported as false-positive rate, not accuracy.
3. **Latency on edge hardware.** At full bus load a frame arrives every
   ~250 µs, so per-frame inference has to fit inside that. Measured on a
   laptop CPU with INT8 ONNX models, later on a Jetson with TensorRT.

## Plan

| Week | Work | Result |
|---|---|---|
| 1 | Parse the captures, timing features, rule baseline learned from normal driving only | Baseline table per attack |
| 2 | 1D-CNN / GRU over frame windows; autoencoder trained on normal traffic only | Leave-one-attack-out table |
| 3 | ONNX export, INT8 quantisation, per-frame latency | Size and latency, FP32 vs INT8 |
| 4 | Write-up and diagrams | This README, finished |

## Data

The [Car-Hacking Dataset](https://ocslab.hksecurity.net/Datasets/car-hacking-dataset)
from the Hacking and Countermeasure Research Lab (HCRL), Korea University:
about 30 to 40 minutes of traffic per capture from a real vehicle, with
DoS, fuzzy, gear-spoofing and RPM-spoofing attacks (300 injections each)
plus attack-free driving.

The data is not in this repository. Download it from the HCRL page (or
attach a Kaggle copy) and point the scripts at the folder that holds it.

## Run it

```
pip install -e ".[dev]"
pytest
python scripts/baseline.py path/to/car-hacking-dataset
```

On Kaggle, open [notebooks/01_explore_and_baseline.ipynb](notebooks/01_explore_and_baseline.ipynb),
attach the dataset and run all cells.

## Layout

```
src/canids/
  data.py       parse the captures into one table format
  features.py   timing and payload features that only look backwards
  baseline.py   rate rule: unknown IDs and too-frequent frames
  splits.py     time split and leave-one-attack-out
  evaluate.py   precision, recall, F1, false-positive rate
scripts/        command-line runs
notebooks/      Kaggle notebooks, one per week
tests/          pytest, on small synthetic captures
```

## Citation

The dataset authors ask that work using it cite:

> Hyun Min Song, Jiyoung Woo, Huy Kang Kim. *In-vehicle network intrusion
> detection using deep convolutional neural network.* Vehicular
> Communications 21 (2020): 100198.

> Eunbi Seo, Hyun Min Song, Huy Kang Kim. *GIDS: GAN based Intrusion
> Detection System for In-Vehicle Network.* PST 2018.
> [arXiv:1907.07377](https://arxiv.org/abs/1907.07377)

## Licence

Code: MIT. The dataset belongs to HCRL and is not redistributed here.
