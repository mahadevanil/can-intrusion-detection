<picture>
  <source media="(max-width: 543.98px) and (prefers-color-scheme: dark)" srcset="docs/readme/hero-narrow-dark.svg">
  <source media="(max-width: 543.98px)" srcset="docs/readme/hero-narrow-light.svg">
  <source media="(max-width: 1011.98px) and (prefers-color-scheme: dark)" srcset="docs/readme/hero-mid-dark.svg">
  <source media="(max-width: 1011.98px)" srcset="docs/readme/hero-mid-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/hero-wide-dark.svg">
  <img src="docs/readme/hero-wide-light.svg" alt="CAN bus intrusion detection: detects injected frames on a car&#x27;s CAN bus, small and fast enough to run in the vehicle. Animation: frames from the engine, gearbox, ABS and dashboard ECUs travel along the bus; an attacker on the OBD-II port injects a frame with ID 000, and the detector flags it." width="100%">
</picture>

ECUs in a car talk over CAN, a bus with no sender authentication: any node
can send any message ID. An attacker with access to one node (through the
OBD-II port, a telematics unit or a compromised ECU) can flood the bus or
spoof messages such as engine RPM or the selected gear. UN Regulation 155
now requires carmakers to detect attacks like these.

**Status:** week 1 of 4, data loading and the rule-based baseline.

<picture>
  <source media="(max-width: 543.98px) and (prefers-color-scheme: dark)" srcset="docs/readme/glance-narrow-dark.svg">
  <source media="(max-width: 543.98px)" srcset="docs/readme/glance-narrow-light.svg">
  <source media="(max-width: 1011.98px) and (prefers-color-scheme: dark)" srcset="docs/readme/glance-mid-dark.svg">
  <source media="(max-width: 1011.98px)" srcset="docs/readme/glance-mid-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/glance-wide-dark.svg">
  <img src="docs/readme/glance-wide-light.svg" alt="At a glance: 5 captures, 4 with attacks and 1 of normal driving; 300 injections per attack, each 3 to 5 seconds; DoS injects a frame every 0.3 ms; and the per-frame budget is about 250 microseconds at full load on a 500 kbit/s bus." width="100%">
</picture>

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

<picture>
  <source media="(max-width: 543.98px) and (prefers-color-scheme: dark)" srcset="docs/readme/plan-narrow-dark.svg">
  <source media="(max-width: 543.98px)" srcset="docs/readme/plan-narrow-light.svg">
  <source media="(max-width: 1011.98px) and (prefers-color-scheme: dark)" srcset="docs/readme/plan-mid-dark.svg">
  <source media="(max-width: 1011.98px)" srcset="docs/readme/plan-mid-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/plan-wide-dark.svg">
  <img src="docs/readme/plan-wide-light.svg" alt="The pipeline and plan. Week 1: parse the captures. Week 1: timing and payload features that only look backwards. Weeks 1 and 2: detectors, from the rule baseline to a 1D-CNN or GRU and an autoencoder trained on normal traffic. Week 3: ONNX export and INT8 quantisation, measured against the 250 microsecond budget. Week 1 is in progress." width="100%">
</picture>

| Week | Work | Result |
|---|---|---|
| 1 | Parse the captures, timing features, rule baseline learned from normal driving only | Baseline table per attack |
| 2 | 1D-CNN / GRU over frame windows; autoencoder trained on normal traffic only | Leave-one-attack-out table |
| 3 | ONNX export, INT8 quantisation, per-frame latency | Size and latency, FP32 vs INT8 |
| 4 | Write-up and diagrams | This README, finished |

## The attacks

Each attack capture mixes normal driving with 300 short injection bursts.
Plotted as CAN ID against time, normal traffic is a set of IDs repeating on
fixed schedules; each attack breaks that pattern in its own way.

<picture>
  <source media="(max-width: 543.98px) and (prefers-color-scheme: dark)" srcset="docs/readme/attacks-narrow-dark.svg">
  <source media="(max-width: 543.98px)" srcset="docs/readme/attacks-narrow-light.svg">
  <source media="(max-width: 1011.98px) and (prefers-color-scheme: dark)" srcset="docs/readme/attacks-mid-dark.svg">
  <source media="(max-width: 1011.98px)" srcset="docs/readme/attacks-mid-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/attacks-wide-dark.svg">
  <img src="docs/readme/attacks-wide-light.svg" alt="The four attacks, plotted as CAN ID against time. Normal traffic is a set of IDs repeating on fixed schedules. DoS floods the bus with ID 000, the highest priority. Fuzzy injects random IDs with random data. Gear and RPM spoofing inject frames with a real ID, much faster than that ID is normally sent." width="100%">
</picture>

## The baseline

Before any neural network, a two-line rule learned from normal driving
only. Every model in this project has to beat it to be worth its cost.

<picture>
  <source media="(max-width: 543.98px) and (prefers-color-scheme: dark)" srcset="docs/readme/rule-narrow-dark.svg">
  <source media="(max-width: 543.98px)" srcset="docs/readme/rule-narrow-light.svg">
  <source media="(max-width: 1011.98px) and (prefers-color-scheme: dark)" srcset="docs/readme/rule-mid-dark.svg">
  <source media="(max-width: 1011.98px)" srcset="docs/readme/rule-mid-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/rule-wide-dark.svg">
  <img src="docs/readme/rule-wide-light.svg" alt="How the baseline rule decides, learning only from normal driving. First: a frame whose ID never appears in normal driving is flagged. Second: ID 316 normally arrives every 10 ms; a frame arriving 1 ms after the previous one is sooner than half the normal gap, so it is flagged." width="100%">
</picture>

Its weak spot: when an attacker injects a frame between two genuine ones,
the genuine frame that follows also looks too soon. Measuring how much that
costs on real traffic is part of week 1.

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
docs/readme/    diagrams, drawn by scripts/repo_art/can_ids.py in mahadevanil/mahadevanil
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
