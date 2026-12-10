import csv
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class HousingBaselineTest(unittest.TestCase):
    def test_cli_scores_seeded_holdout_without_training_on_its_prices(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "synthetic-train.csv"
            with path.open("w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["Id", "LotArea", "Neighborhood", "SalePrice"])
                for i in range(10):
                    # The seed holds out rows 8 and 1; only row 8 has this neighborhood.
                    writer.writerow([
                        i + 1,
                        "" if i in (0, 1) else 5000 + 300 * i,
                        "HoldoutOnly" if i == 8 else "" if i in (1, 2) else "NAmes",
                        {1: 10_000, 8: 20_000}.get(i, 100_000 + 10_000 * i),
                    ])
            result = subprocess.run(
                [sys.executable, str(Path(__file__).resolve().parents[1] / "main.py"),
                 "--train-csv", str(path)],
                check=True, capture_output=True, text=True, timeout=15,
            )

        self.assertIn(f"Dataset: {path}", result.stdout.splitlines())
        self.assertIn("Rows: 8 train, 2 holdout", result.stdout.splitlines())
        metrics = dict(line.split(": ", 1) for line in result.stdout.splitlines() if "RMSLE:" in line)
        median, ridge = (float(metrics[name]) for name in ("Training median RMSLE", "Ridge RMSLE"))
        for score in (median, ridge):
            self.assertTrue(math.isfinite(score))
            self.assertGreaterEqual(score, 0)
        expected = math.sqrt(sum(
            (math.log1p(145_000) - math.log1p(price)) ** 2 for price in (10_000, 20_000)
        ) / 2)
        self.assertAlmostEqual(median, expected, places=6)
