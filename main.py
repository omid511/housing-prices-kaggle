import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.datasets import fetch_openml
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import root_mean_squared_log_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder


def main():
    parser = argparse.ArgumentParser(description="Evaluate an Ames Housing price baseline.")
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--train-csv", type=Path, default=Path("data/train.csv"))
    inputs.add_argument("--openml", action="store_true", help="Use OpenML dataset 42165")
    args = parser.parse_args()

    if args.openml:
        source = "OpenML (dataset 42165)"
        frame = fetch_openml(data_id=42165, as_frame=True).frame
    else:
        source = str(args.train_csv)
        try:
            frame = pd.read_csv(args.train_csv)
        except FileNotFoundError:
            parser.error(f"Training CSV not found: {source}; supply --train-csv or use --openml.")

    if "SalePrice" not in frame:
        parser.error("The training data must contain a SalePrice column.")
    prices = pd.to_numeric(frame.pop("SalePrice"), errors="coerce")
    if not np.isfinite(prices).all() or (prices < 0).any():
        parser.error("SalePrice must contain only finite, nonnegative numbers (no missing values).")

    X_train, X_holdout, y_train, y_holdout = train_test_split(
        frame.drop(columns="Id", errors="ignore"), prices, test_size=0.2, random_state=42
    )
    preprocessing = ColumnTransformer([
        ("numeric", SimpleImputer(strategy="median"), make_column_selector(dtype_include=np.number)),
        ("categorical", make_pipeline(
            SimpleImputer(strategy="constant", fill_value="__missing__"),
            OneHotEncoder(handle_unknown="ignore"),
        ), make_column_selector(dtype_exclude=np.number)),
    ])
    model = make_pipeline(preprocessing, Ridge(alpha=10, solver="lsqr"))
    model.fit(X_train, np.log1p(y_train))
    predictions = np.expm1(model.predict(X_holdout)).clip(min=0)
    median_predictions = np.full(len(y_holdout), y_train.median())

    print(f"Dataset: {source}")
    print(f"Rows: {len(y_train)} train, {len(y_holdout)} holdout")
    print(f"Training median RMSLE: {root_mean_squared_log_error(y_holdout, median_predictions):.6f}")
    print(f"Ridge RMSLE: {root_mean_squared_log_error(y_holdout, predictions):.6f}")


if __name__ == "__main__":
    main()
