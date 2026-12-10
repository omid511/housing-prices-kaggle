# Ames Housing · Price Modeling Baseline

Compare Ridge regression with a training-median predictor on a held-out split of labeled Ames Housing sales.

[![Held-out RMSLE comparison on OpenML's Ames Housing data](docs/demo.webp)](https://github.com/omid511/housing-prices-kaggle/releases/download/v0.1.0/demo.mp4)

[Watch the demo (MP4)](https://github.com/omid511/housing-prices-kaggle/releases/download/v0.1.0/demo.mp4)

In the recorded OpenML run, Ridge scored **0.1825 RMSLE** versus **0.4323** for the training median, on 292 holdout rows.

## Quickstart

From the repository root, install the locked environment with `uv sync --frozen`. Place the Kaggle competition's labeled `train.csv` in `data/train.csv`, then run:

```sh
uv run --frozen python main.py
```

Use `--train-csv /path/to/train.csv` for a different local file or run `uv run --frozen python main.py --openml` to fetch the alternate [OpenML dataset 42165](https://www.openml.org/d/42165). The Kaggle setup helper and [verification notebook](notebooks/verification.ipynb) remain available for local data setup. Data and credentials are not included.

The CLI reports the source, train and holdout row counts, and each model's holdout **root mean squared logarithmic error (RMSLE)**. RMSLE compares `log1p` of predicted and actual prices; lower is better. The 80/20 split uses seed 42. The median baseline, feature preprocessing, and Ridge model are fitted only on the training rows. This is a local comparison, not a Kaggle submission or leaderboard result.

Run the offline synthetic-fixture check with `uv run --frozen python -m unittest discover -s tests`. The fixture checks the pipeline, not Ames model performance.
