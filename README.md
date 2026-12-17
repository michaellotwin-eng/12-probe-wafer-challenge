# Fixed and Adaptive Sampling for Wafer Screening

**[Read the full paper (PDF)](paper.pdf)** · [Original single-grid report and replays](The-12-Probe-Wafer-Challenge.pdf) · [Study protocol](PLAN.md) · [Grid A](reference/center_grid/) · [Grid B](reference/center_second/) · [Reproduction instructions](#reproduce-from-scratch)

**Finding.** Giving every policy the same first probe reversed the original ranking on one grid. On the second grid, fixed rings and both center-first designs missed almost no above-threshold wafers. At the primary operating point, adaptive follow-up changed no decisions on either grid.

## Introduction

A semiconductor wafer contains individual chips, called dies. Electrical probes test each die for failure. With a limited sample, testing near a failed die can reveal a local cluster while reducing coverage elsewhere on the wafer.

This retrospective study uses completed WM-811K wafer maps to compare three sampling strategies for deciding when to inspect an entire wafer. Each policy sees the same wafer outline and only the outcomes at the sites it visits. A separate evaluator sees the full map. It counts two kinds of errors, releasing a wafer that met the study threshold and requesting a full scan on one that did not.

## Methodology

The study compared a fixed center-and-rings pattern, randomized sampling across angular sectors, and a two-stage policy that redirects probes toward failures. The primary threshold was 71 failures among 710 sites. A lot is a group of wafers processed together. Keeping lots intact and removing duplicate maps prevented the same wafer pattern or lot from appearing in both calibration and test data.

After the original comparison, both randomized policies were given the same center site as fixed rings. The full comparison was repeated on the second most frequent exact outline, with 515 sites and a threshold of 52 failures. The second grid uses its own validation rules. Both grids use the original lot hash and duplicate exclusions.

## Results

### Shared-center extension

Miss rates among above-threshold wafers at a matched 10% unnecessary-scan rate, with 12 probes and a 10% failed-die study threshold.

| Policy | A · 710 sites | B · 515 sites |
|---|---:|---:|
| Fixed center and rings | 7.03% | 0.00% |
| Balanced | 11.81% | 2.70% |
| Adaptive | 11.81% | 2.70% |
| Center + balanced | 5.48% | 0.02% |
| Center + adaptive | 5.48% | 0.02% |

**Grid A** contained 10,112 test wafers from 823 lots. Adding the center reduced adaptive misses by 6.33 percentage points (95% paired lot-bootstrap interval 6.04 to 6.64). Center-balanced sampling beat rings by 1.54 points (1.04 to 2.05). Both randomized policies made identical primary decisions once their first six sites were shared.

**Grid B** contained 6,160 test wafers from 713 lots. Center-adaptive minus rings was +0.021 percentage points (0.000 to 0.061). The center alone failed on 5,519 of 5,530 above-threshold wafers and none of the 630 below the threshold. Zero observed misses for rings gives no guarantee on future lots.

The [four-page paper](paper.pdf) compares locked and matched rates and plots both grids. With validation rules held fixed, unnecessary scans for rings and center-balanced sampling were 9.96% and 9.74% on A, and 8.15% and 10.78% on B. Matching interpolates test curves for comparison only.

### Original single-grid comparison

At 12 probes, the fixed pattern missed **7.03%** of above-threshold wafers against **11.81%** for each randomized policy at the same 10% unnecessary-scan rate. The adaptive-minus-fixed difference was **+4.79 percentage points** (95% paired lot-bootstrap interval +4.21 to +5.40). The comparison used 10,112 held-out wafers from 823 lots.

![Miss rate versus unnecessary scans at 10% and 20% study thresholds](tradeoff.png)

One failed probe already guaranteed a scan under the primary rule. When the first six sites all passed, both randomized policies kept their original plans. That left no opportunity for local follow-up to change a primary decision.

At the secondary 20% threshold, a single failure no longer settled the decision. In the left example, follow-ups found two more failures. On the right, all three follow-ups passed while broader sampling found two more failures. Numbers show probe order. The full map is revealed only for explanation.

[![Two pairs of annotated wafer replays, one favoring local follow-up and one favoring broad sampling](replays.png)](replays.png)

## Discussion

The original result confounded the center location with the sampling strategy. Replacing just the center of the fixed pattern raised misses to 15.60% after recalibration in an exploratory check. The extension tests the converse by adding the center to the randomized plans. The first grid is a post hoc analysis. The second is a different outline from the same archive.

At the 5% and 10% study thresholds a first-stage failure already guaranteed escalation. With no first-stage failure the adaptive policy kept the balanced plan. At the 20% threshold those decisions could diverge. At matched scans, center-adaptive minus center-balanced misses were −0.15 points on A (95% interval −1.14 to +0.82) and −2.26 on B (−5.41 to +0.20). On B the improvement over rings was 5.67 points, but that comparison changes both coverage and follow-up. Secondary intervals are exploratory.

## Conclusion

At the primary operating point, center-balanced sampling is preferable on A. Fixed rings remain a simple choice on B. Neither grid supports adding adaptive follow-up to the shared-center plan at this operating point. The archive cannot establish how a new production lot will behave.

## Shared-center experiment

The extension tests whether the original ranking depended on where sampling began. It was designed after inspecting the first grid. The second grid was selected by outline frequency and lot availability, without using policy performance. All comparisons use 12 distinct tests per decision.

- **Selection.** Rank exact masks by raw frequency, with source order breaking ties. Apply the same global duplicate exclusions as the original study. Continue in frequency order to the first mask with at least 12 sites and 60 distinct remaining lots, the minimum possible for disjoint validation and test sets with 30 lots each. Check both classes separately for at least 30 lots in each split at each threshold. The second-ranked outline met these criteria. Report unsupported cells without estimates. See [second-grid audit](second_audit.json).
- **Pairing.** Preserve the original rings, balanced and adaptive replays. Take the fixed design’s first valid site nearest the normalized centroid, with row-major tie breaking. For each randomized plan replace its first site with that center, swapping if the center already occurs. Center-balanced retains the other scheduled sites. Center-adaptive receives the same six observations and applies the original redirection rule. The modification can displace one sector sample. It tests a center-first design at constant cost.
- **Inference.** Use identical lot assignments, maps and 16 paired starts. Recalibrate separately on validation lots for every grid, policy and study threshold. Store tie probabilities before test scoring. Report validation-locked test rates and the matched diagnostic separately. Recompute the matched operating point in each of 2,000 paired lot resamples. Intervals condition on the observed random starts. No grid pooling, cross-grid transfer of fitted cutoffs or production claims.
- **Reading the files.** [Original grid](reference/center_grid/) and [second grid](reference/center_second/) contain support counts, frozen rules, rates, full curves and paired intervals. Rates are fractions. In paired.csv each delta is policy minus baseline, so a negative miss difference favors the first policy. In support.csv center_bad and center_good count failures of the center site in the two full-map classes.

## Data and use

- Cite M.-J. Wu, J.-S. R. Jang and J.-L. Chen, [Wafer Map Failure Pattern Recognition and Similarity Ranking for Large-Scale Data Sets](https://ieeexplore.ieee.org/document/6932449/), IEEE Transactions on Semiconductor Manufacturing 28(1), 1–12 (2015), [DOI](https://doi.org/10.1109/TSM.2014.2364237). That paper describes the source data. The sampling experiment is separate.
- Download [LSWMD.pkl from the pinned Hugging Face mirror](https://huggingface.co/datasets/lslattery/wafer-defect-detection/resolve/dc40583e5d08bbb44e4ac6162c8825a2095c600c/LSWMD.pkl) or use the [file page](https://huggingface.co/datasets/lslattery/wafer-defect-detection/blob/main/LSWMD.pkl). This run used that mirror. The exact 2,095,505,977-byte pickle must have SHA-256 `1d04fccb3dd3176b276878b926b20fead7e077c5751e4d353ea9741a5e7b5c65`.
- [Kaggle's QINGYI v1 listing](https://www.kaggle.com/datasets/qingyi/wm811k-wafer-map) offers a compressed alternative and displays [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Sign-in may be required. Extract LSWMD.pkl first. The listing says 46,393 lots, but the bytes analyzed here contain 46,293 distinct lot names. Use file counts. A mirror's designation does not independently establish the original rights holder's terms. Keep this a cited research analysis and check source terms before republishing data. No raw dataset, wafer cache, or downloadable map arrays are bundled. The illustrations show two selected outcomes for review.
- Cell semantics follow the [published encoding](https://link.springer.com/article/10.1007/s10845-026-02906-3). The audit checks the value range, nonempty masks, lot strings, wafer indices and agreement with dieSize. Values alone cannot establish the pass/fail convention. No pattern class defines quality. Even a map labeled “none” must be scored from its cells.
- Pickles can execute code. Do not call pickle.load or pandas.read_pickle on downloaded files. The loader requires the published hash and maps legacy classes to inert local data containers. Its block positions are specific to that file. The numeric block stores dieSize then waferIndex. The object block stores maps, lots, the original split tag and failure type. It respects Fortran order. Never weaken the digest check.

## Reproduce from scratch

Use a clean folder with the repository contents. Tested with 64-bit Python 3.12 on Windows. Allow several GB of free memory and disk space. Use normal Python with assertions enabled. No network is needed after dependencies and data are available.

```sh
python -m venv .venv
# Activate .venv in your shell, then run
python -m pip install -r requirements.txt
python audit.py /path/to/LSWMD.pkl
python checks.py
python study.py
python diagnostics.py
python verify.py
python report.py

# Two-grid extension
python audit.py /path/to/LSWMD.pkl --second
python center.py
python check_center.py
```

The numeric analysis needs only NumPy. The last three packages support PDF and PNG output. Run from the repository root. The original report.py reproduces the five-page single-grid supplement for this exact protocol, with pinned prose and numerical checks. If changing an experiment, review the new CSVs and write new conclusions. The report is not a general-purpose result generator.

The current [paper](paper.pdf) uses Latin Modern Roman. To rebuild it after the checks, set the environment variable `LM_DIR` to a directory containing [LM-regular.ttf, LM-bold.ttf and LM-italic.ttf](https://github.com/vincentdoerig/latex-css/tree/master/fonts) and run `python center_paper.py`. The script draws tables and curves from the results. The text interprets this specific run.

The original single-grid supplement uses 12-point Times New Roman for body text. On Windows the script checks the system font directory. Elsewhere, set `TNR_DIR` to a local folder containing licensed Times New Roman regular and bold fonts (times.ttf and timesbd.ttf, or the corresponding long names). Without them, the script announces a fallback to Times. No font files are redistributed.

## Design and files

[PLAN.md](PLAN.md) records the pre-replay design. It is a local protocol, not an externally registered study. The original analysis uses one grid without resizing. The extension runs separately on each native grid. [audit.json](audit.json) contains the audit. Split assignment uses the first byte of SHA-256 of `probe12-v1/` followed by the lot name, modulo four. Buckets 0 and 1 are development, 2 validation, 3 test. Development data were inspected for support only. No fitted model or pattern labels are needed. Exact duplicates need not be erroneous records. Removing them changes the target population, so do not use these class frequencies as production prevalence.

- `audit.py` creates grid.npz and unique.npz locally. It hashes shape and row-major cells before splitting. The main population excludes every cross-lot match. The secondary population takes the first source occurrence of each distinct map, 44,188 rows. Both use one representative per retained map. The sensitivity analysis changes the population and randomized draws, with fresh calibration.
- `policies.py` takes only an outline, random numbers and observed first-stage bits. Fixed sites are snapped to the nearest valid coordinate in normalized axes, at radii 0, 0.52 and 0.90. Middle and outer counts are B/2 minus one and B/2. Balanced sampling draws from equal-population angular sectors with a random circular offset and alternates sectors. Adaptation redirects min(2 × first-stage hits, ceil(B/4)) final sites to nearest untested neighbors by Euclidean distance in grid cells, using row-major ties. This is a two-stage policy. No second-stage outcomes are used to redirect later probes. Probes are distinct within each replay. All policies use the full budget even when an early call is possible.
- `study.py` freezes settings and calibration in results/grid12/freeze.json before scoring test lots. The public split tags are ignored. Seeds 9100+B and 9200+B generate validation and test designs. Within each batch of 512 wafers the randomized policies share 16 starts per map. Each draw is a separate B-probe replay, never a pooled decision. All labels, lot identities and unobserved outcomes stay in the evaluator. Only the count of observed failures scores a replay. Local oversampling can distort that count as an estimate of prevalence. It is a ranking score only.
- For each threshold and policy, choose a hit count c so that escalating above c and escalating with probability p at c gives a 10% validation false-positive rate. With G good-wafer mass, p = (0.10 G − mass above c) / mass at c. Ties are integrated exactly. The probabilities in freeze.json are indexed by hit count starting at zero. Validation support lists bad rows, bad lots, good rows, good lots. The 12-probe primary rules escalate even with no hits about 4.5–4.7% of the time. A deterministic “any failure” rule instead gives 5.71% extra scans and 7.36% misses for rings, versus 5.25% and 12.44% for both randomized designs.
- `rates.csv` shows locked test expectations and a separate matched_miss diagnostic. `curve.csv` sweeps integer hit cutoffs from never to always escalate. Connecting adjacent points represents a random decision at equality. Matching uses the test curve only to compare rankings at the same x. No such cutoff feeds back into the locked decisions. `paired.csv` subtracts each baseline from adaptive. Multiply fractional differences by 100 for percentage points. Bootstrap weights resample whole lots uniformly with replacement, applying the same weights to all policies. Each draw recomputes wafer-weighted class ratios and the matched point. Intervals condition on calibration and the random paths. They exclude between-grid variation, validation selection uncertainty and additional simulation noise. No multiplicity correction.
- `groups.csv` is exploratory. Scale row and column by half their respective spans about the valid-site centroid. Edge-heavy means at least 60% of failures at normalized radius ≥0.85. Of the rest, compact means at least 45% of failures in a radius-0.35 disk centered on any valid die. Diffuse means neither and no more than 1.25 times the failed orthogonal neighbor pairs expected from uniform placement without replacement at the same count. Other cases stay unclassified. A missing estimate indicates insufficient support, not zero misses.
- `diagnostics.py` adds the secondary 20% examples because there are no primary adaptive-versus-balanced reversals. It also tests 72 orientations in five-degree steps (locked misses 5.37–8.32%, extra scans 8.43–11.07%) and averages a center replacement over all 698 unused sites. These are explanatory checks after seeing the result. No angle was selected. `examples.csv` records steps and coordinates with zero-based source rows, draws, rows and columns. `stage.csv` records primary stage-one strata. The 20% examples isolate site choice against balanced sampling, not the stronger fixed comparator.
- `checks.py` exhausts every possible first-stage bit pattern on a separate synthetic grid and tests all-pass, all-fail, probe uniqueness, nearest-site logic and tie calibration. `verify.py` checks uniqueness, split isolation, the saved real replays and numeric agreement with reference tables. The latter are stored under reference/. The separate results/ folder is generated on rerun. The original data do not establish what untested die would do under a different test sequence or whether lots are temporally independent.

## Scope

On grid A, the most common outline is only about 8.3% of the dataset. Among the 1,960 below-threshold test wafers, 1,917 had at most seven failures. The primary problem therefore mostly separates very low failure rates from much higher ones. The 20% comparison is harder. The full-map study endpoint is known only retrospectively. No throughput, escape cost, device reliability or fab process diagnosis follows from the replay.
