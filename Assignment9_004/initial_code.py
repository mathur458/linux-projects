import pandas as pd


def calculate_mean_and_median(csv_path, column_name):
    """Read a CSV file and return the mean and median of a specified column."""
    df = pd.read_csv(csv_path)

    if column_name not in df.columns:
        raise ValueError(f"Column '{column_name}' not found in {csv_path}.")

    mean_value = float(df[column_name].mean())
    median_value = float(df[column_name].median())

    return mean_value, median_value


if __name__ == "__main__":
    mean_score, median_score = calculate_mean_and_median("data.csv", "score")
    print(f"Mean score: {mean_score}")
    print(f"Median score: {median_score}")
