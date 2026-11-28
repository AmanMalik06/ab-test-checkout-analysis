# One-Page Checkout A/B Test

An online shop tested a new one-page checkout (**B**) against its existing 3-step checkout (**A**) for four weeks, with 48k users split 50/50. The product team wants to know whether to ship it.

Short answer: **B gets more people to buy, but they spend less per order, so revenue is flat.** It's worth shipping on mobile, where nearly all the gain is, while running a follow-up test to win back order value.

> **About the data:** simulated ([`data/generate_data.py`](data/generate_data.py)), with a known true effect built in. That makes it a good sandbox for checking whether the methods recover the truth. Real experiment data almost never gets published, for obvious reasons.

## Results

| Metric | A (3-step) | B (one-page) | Difference | p-value |
|---|---|---|---|---|
| Conversion rate | 12.61% | 13.36% | **+0.75pp** (95% CI +0.15 to +1.35) | 0.015 |
| Average order value | £76.21 | £71.99 | **−5.5%** | <0.001 |
| Revenue per user | £9.61 | £9.62 | ~£0 | 0.92 |

Bayesian check (Beta-Binomial): **P(B beats A on conversion) = 99.3%**, with about a 79% chance the lift is bigger than 0.5pp.

![Segment lift](images/segment_lift.png)

- **The gain is all on mobile** (+1.7pp, still significant after a Holm correction). Desktop is flat. A 3-step checkout is a lot more painful on a phone, so this makes sense.
- **New users get the lift, returning users don't.** Returning users are used to the old flow.
- **AOV drops.** The one-page design removes the "frequently bought together" step, and that probably explains it.

## How I analysed it

1. **Sanity checks.** Removed 60 internal QA accounts (40+ sessions each). Ran a sample ratio mismatch test (p = 0.61, fine) and checked that the groups are balanced on pre-test variables.
2. **Power.** With ~24k users per arm and a ~12% baseline, the smallest lift the test could reliably detect (80% power) was about 0.9pp. The observed lift is close to that, so the test was only just big enough.
3. **Conversion.** Two-proportion z-test plus a Bayesian Beta-Binomial model. I reported both because stakeholders find "99% chance B is better" easier to act on than a p-value.
4. **Revenue with CUPED.** Revenue per user is very noisy (most users spend £0). CUPED uses each user's pre-experiment spend to remove some of that noise. Here it cut variance by about 7%, which is modest because only returning users have any pre-period history. Bootstrap CIs are in the notebook.
5. **Segments.** Only the pre-planned ones (device, new vs returning), with a multiple-testing correction. No fishing.
6. **Novelty and peeking.** The lift was largest in week 1 (+1.2pp) and settled to about +0.5pp by weeks 3-4. If someone had stopped the test the first day the p-value dipped below 0.05 (day 6), they'd have reported a lift of about +1.65pp, more than double the real one.

![Peeking](images/peeking.png)

## Recommendation

1. Roll out the one-page checkout **on mobile**.
2. Keep desktop on the current checkout, since there's no evidence B helps there.
3. Run a follow-up test of the one-page checkout with a small "add-ons" row put back in, to try to recover AOV.
4. For future UI tests, decide the sample size up front and don't trust week-1 numbers.

## Repo layout

```
├── data/
│   ├── generate_data.py          # simulator
│   ├── experiment_users.csv      # 48,060 rows, one per user (incl. 60 QA rows to clean)
│   ├── results_summary.csv
│   └── segment_results.csv
├── notebooks/ab_test_analysis.ipynb
├── src/
│   ├── stats_helpers.py          # z-test, sample size, bootstrap, CUPED
│   └── plot_style.py
└── images/
```

## Running it

```bash
pip install -r requirements.txt
jupyter notebook notebooks/ab_test_analysis.ipynb
```
