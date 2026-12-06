# Week 1 checklist (7 to 13 December 2026)

Goal: know the data well enough to explain it in an interview, and have a
baseline table that every later model must beat.

## Project blocks

- [ ] **Mon:** create a Kaggle account if needed, find a copy of the HCRL Car-Hacking
      Dataset with all five files, attach it to a new notebook, import
      `notebooks/01_explore_and_baseline.ipynb`
- [ ] **Mon:** run the first three cells; confirm all five captures load
- [ ] **Tue:** fill in the numbers below from the overview table
- [ ] **Wed:** look at the timing histograms; write two lines per attack on what
      makes it detectable
- [ ] **Thu:** run the baseline; paste the table below
- [ ] **Sat:** slack sweep; pick a slack value and say why (recall vs false alarms)
- [ ] **Sat:** look at the false positives on gear/RPM: are they the genuine frames
      right after injected ones? (see the note in `baseline.py`)
- [ ] **Sun:** read the GIDS paper (arXiv 1907.07377), section on the dataset and results
- [ ] **Sun:** write a LinkedIn post: what CAN is, why it has no authentication,
      what you found in the data this week

## Numbers (fill in)

| Capture | Frames | Injected % | Minutes | Frames/s | CAN IDs |
|---|---|---|---|---|---|
| dos | | | | | |
| fuzzy | | | | | |
| gear | | | | | |
| rpm | | | | | |
| normal | | | | | |

## Baseline (slack = ...)

| Capture | Precision | Recall | F1 | FPR |
|---|---|---|---|---|
| dos | | | | |
| fuzzy | | | | |
| gear | | | | |
| rpm | | | | |

## Notes on what makes each attack detectable

- dos:
- fuzzy:
- gear:
- rpm:

## Interview prep this week (6:30 to 7:30)

- [ ] **Mon:** C++ setup (g++ or MSVC, a LeetCode account set to C++); Arrays & Hashing: Two Sum, Contains Duplicate
- [ ] **Tue:** ML: explain precision, recall, F1, ROC vs PR curves, and why accuracy is useless at 1% positives
- [ ] **Wed:** Arrays & Hashing: Valid Anagram, Group Anagrams
- [ ] **Thu:** Domain: the CAN frame (arbitration ID, DLC, data, CRC), priority arbitration, why there is no sender authentication
- [ ] **Fri:** Arrays & Hashing: Top K Frequent Elements, Product of Array Except Self
- [ ] **Sat 16:00:** timed: 2 easy + 1 medium in 60 minutes, in C++
- [ ] **Sun 18:00:** weekly review: what got done, what slipped, plan week 2

## Done when

- The overview and baseline tables are filled in
- You can explain each attack, and why the rule catches it or misses it, in under a minute
