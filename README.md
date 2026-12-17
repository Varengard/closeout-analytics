# Closeout | Who closed the gap?

A defender may look aggressive when the shooter actually moved closer. Can we predict makes better by separating those movements? Closeout pairs game-held-out estimates with a frame-by-frame review tool for coaches.

## Evidence
SkillCorner ACB 2025–26: 1,459 shots across ten games. Excluding fouled shots and incomplete event fields leaves 1,290. We follow the same defender identified at release over 16 consecutive frames (25 Hz), requiring one period, at least 13 joint detections and both players detected at release. This leaves 1,101 shots; hollow markers show estimated positions. The defender need not be nearest throughout. In 27 cases event and tracking distances disagree by over 25 cm (maximum 3.76 m). We retain these and label both sources.

| Logistic model | Log loss ↓ | Brier ↓ | AUC ↑ |
|---|---:|---:|---:|
| A: basket distance and shot value | .64899 | .22865 | .61771 |
| B: A + event defender distance | .64238 | .22560 | .64713 |
| C: B + relative closing | .64334 | .22603 | .64595 |
| D: B + separate motion | .64274 | .22569 | .64461 |

Each game was held out once; spline transforms, scaling and logistic regression were fitted on the other nine. Scores pool held-out shots. C uses the negative slope of separation. D uses each player's net speed and signed velocity toward the other's initial position, plus closing over the last 200 ms. The displayed angle is derived from defender velocity and initial direction toward the shooter; it is not body orientation.

B wins on all three pooled metrics. C and D improve log loss over B in only three and four games respectively. Keep B for estimates; use motion to review plays. Compare similar shot distances and gaps with contrasting trajectories. Do not infer defensive causation or evaluate players by a single outcome. This small, previously explored sample is not independent confirmation. The bootstrap resamples games with fixed predictions. Validate on new games before deployment.

## Reproduce
Python 3.11 or 3.12, Git LFS and Jupyter in VS Code. In the project directory:
```
python -m pip install -r requirements.txt
git clone https://github.com/SkillCorner/opendata-basketball.git source
git -C source checkout 4bbed2e35e8fdd2cf083e8c8b280b3e5381a2c66
git -C source lfs pull
python prepare.py source
```
Run all cells of Closeout_Analytics.ipynb. Open results/Closeout_Analytics.html locally. Filter by game, points and outcome; scrub or replay. Outcome filters are for review only. The template panel.html needs the notebook to inject data. Do not publish generated data or the source checkout.

## Compare two plays
Switch PL/EN and use Zoom with the shared timeline. Matching uses the same point value and the smallest Euclidean distance in basket and defender gaps (metres), ignoring outcome within the active filters. Clear the outcome filter for unbiased selection by these features. Matching is illustrative, not causal. Signed motion toward the other player projects net velocity onto their initial line. Negative values mean moving away. The grid uses full-court tracking at release; two out-of-bounds locations are excluded from the grid only. Cells below five attempts are grey. Expected points sum model B probabilities times shot values over the filtered sample. Totals exclude all shots outside the analysis sample.

## Reuse
The motion function accepts two 16×2 arrays in metres at 25 Hz. It can be extracted into a tracking package. MIT code; data credited to SkillCorner and governed separately. ChatGPT assisted with implementation, analysis and drafting.

## Version 3
Model E adds DPI to B: average proximity percentile over 16 frames relative to training games only. Higher scores indicate sustained proximity, not defensive skill. The last run measures uninterrupted closing up to release. E log loss 0.642820, Brier 0.225742, AUC 0.647731. E improves log loss in 5/10 games; the pooled difference +0.000441 (approximate 95% game bootstrap interval −0.001355 to +0.002493) provides no clear evidence of improvement. The what-if slider varies only the event gap in B. It describes the fitted model, not an intervention.
Install reusable code with python -m pip install . and run python -m unittest discover. Local bundles already contain prepared data: skip Git and prepare.py.

## Competition edition
Coach mode samples without replacement from the full set until exhausted. Compare your make probabilities with B by mean squared error (Brier; lower is better). This is a practice tool, not a controlled experiment. Glow follows defender motion; size reflects speed, opacity reflects gap and closing. The dashed ring projects velocity from four detected frames (120 ms) forward 200 ms. Median error against release tracking from −200 ms: 6.3 cm versus 41.1 cm stationary (1,101 shots). Tracking smoothing may inflate agreement. Beyond release this is illustrative only. Line colours mark gaps below 1 m, below 2 m and larger gaps. Live speeds are frame differences divided by 0.04 seconds and may amplify noise. Team markers require prepare.py on the original source; local pair-only extracts omit them.

Exploratory results: for open vs plus only (662 attempts, plus positive), AUC was 0.840 for negative event gap, 0.795 for DPI and 0.846 for standardized logistic regression combining event gap and net closing speeds over 200, 400 and 600 ms, holding out games. These labels may use related inputs and are not independent ground truth. Blocked attempts are described separately. Restricting existing predictions to 1,087 fully detected pairs preserves B’s log-loss advantage over D and E.

The secondary windows.csv comparison uses linear logistic regression (LR, no splines) and gradient boosting (GB) on the same three baseline inputs. LR+ adds one closing window in milliseconds. All models train on nine games; 2PT and 3PT split evaluation only. GB has slightly lower pooled loss than B but does worse than LR on threes. Differences are exploratory and need replication.
