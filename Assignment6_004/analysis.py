"""Simple data analysis script demonstrating pandas, numpy, and matplotlib."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def analyze_sample_metrics() -> dict[str, float]:
    """Compute basic descriptive statistics on sample monthly metrics."""
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    revenue = np.array([1200.0, 1450.0, 1380.0, 1620.0, 1790.0, 1950.0])
    df = pd.DataFrame({"month": months, "revenue": revenue})

    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(df["month"], df["revenue"], marker="o")
    ax.set_title("Monthly Revenue Trend")
    plt.close(fig)

    return {
        "mean": float(df["revenue"].mean()),
        "std": float(np.std(df["revenue"].to_numpy(), ddof=1)),
        "max": float(df["revenue"].max()),
    }


if __name__ == "__main__":
    summary = analyze_sample_metrics()
    print(
        f"Summary -> mean={summary['mean']:.2f}, "
        f"std={summary['std']:.2f}, max={summary['max']:.2f}"
    )
