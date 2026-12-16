# 12-Probe Wafer Screening
## Protocol recorded before replay

Use the most frequent exact valid mask (shape plus all nonzero locations) with at least 24 sites. Keep all labels, including missing. Audit globally. Remove every copy of cross-lot duplicates from the experiment and keep the first occurrence of within-lot copies. Target unique maps on this grid only. Partition surviving lots by seeded hash 50/25/25 for development, calibration and test. Never split a lot. Stop for missing lot IDs. Require at least 30 distinct lots per class on validation and test for comparative inference.

Bad means 100 × failed sites ≥ 10 × valid sites. Repeat separately at 5 and 20. These are study cutoffs. A miss is a release among bad wafers. An unnecessary scan is escalation among below-cutoff wafers. Target 10% unnecessary scans. Estimate expected rates with randomized ties. Freeze validation cutoffs before opening test scores. Also compare the held-out curves at an exactly common x by interpolation, a descriptive ranking diagnostic only. Do not use test cutoffs to make decisions.

Run 12 first. Repeat with 6 and 24 if checks pass. Compare a center plus two rings, randomized angular strata, and the same randomized design with half the budget observed before redirecting two remaining tests per failed first-stage probe up to half the second stage (round up). Follow nearest untested sites, rotating among failed anchors. Keep other probes broad. Rank by total failures for all, so the question isolates site selection under a common count rule. Average over 16 coupled random designs per wafer. Select the better nonadaptive comparator by validation miss rate, breaking ties in favor of the fixed rings. Compare against both. Bootstrap lots in pairs across policies, with 2,000 replicates and percentile intervals. Primary inference conditional on the frozen rules. Report exploratory subgroups for at least 30 bad wafers across 10 lots. Show the first clear win and loss against the shared-start design when available. Recommend switching only if misses fall convincingly at matched burden and the locked operating point supports the same direction.

This is a historical replay. No process cause, timing savings, or release qualification is inferred. Synthetic cases exercise software separately.

<!-- Wafer screening study protocol and lot-level validation plan. -->
