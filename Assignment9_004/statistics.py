"""Utilities for loading CSV files and computing column summary statistics."""

from pathlib import Path

import pandas as pd


def load_csv_data(csv_path: str | Path) -> pd.DataFrame:
    """Load a non-empty CSV file into a pandas DataFrame.

    Args:
        csv_path: Path to the input CSV file.

    Returns:
        A pandas DataFrame containing the parsed CSV rows.

    Raises:
        FileNotFoundError: If the CSV file does not exist.
        ValueError: If the CSV file is empty or has no data rows.
    """
    file_path = Path(csv_path)
    if not file_path.is_file():
        raise FileNotFoundError(f"CSV file not found: '{file_path}'.")

    try:
        dataframe = pd.read_csv(file_path)
    except FileNotFoundError as exc:
        raise FileNotFoundError(
            f"CSV file not found: '{file_path}'."
        ) from exc
    except pd.errors.EmptyDataError as exc:
        raise ValueError(
            f"CSV file '{file_path}' is empty and has no columns."
        ) from exc

    if dataframe.empty:
        raise ValueError(
            f"CSV file '{file_path}' contains headers but no data rows."
        )

    return dataframe


def compute_mean_and_median(
    dataframe: pd.DataFrame,
    column_name: str,
) -> tuple[float, float]:
    """Compute the mean and median for a numeric column in a DataFrame.

    Args:
        dataframe: Input DataFrame containing the target column.
        column_name: Name of the numeric column to analyze.

    Returns:
        A tuple of (mean_value, median_value) as Python floats.

    Raises:
        ValueError: If the DataFrame is empty, the column is missing,
            values cannot be parsed as numeric, or no valid numeric
            values remain.
    """
    if dataframe.empty:
        raise ValueError("Cannot compute statistics on an empty dataset.")

    if column_name not in dataframe.columns:
        available = ", ".join(map(str, dataframe.columns))
        raise ValueError(
            f"Column '{column_name}' not found. "
            f"Available columns: {available}."
        )

    raw_series = dataframe[column_name]
    if pd.api.types.is_bool_dtype(raw_series):
        raise ValueError(
            f"Column '{column_name}' contains boolean data, "
            "expected numeric values."
        )

    try:
        numeric_series = pd.to_numeric(raw_series, errors="raise")
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"Column '{column_name}' contains non-numeric values that "
            "cannot be parsed."
        ) from exc

    valid_values = numeric_series.dropna()
    if valid_values.empty:
        raise ValueError(
            f"Column '{column_name}' contains no valid numeric values."
        )

    mean_value = float(valid_values.mean())
    median_value = float(valid_values.median())
    return mean_value, median_value


def calculate_column_statistics(
    csv_path: str | Path,
    column_name: str,
) -> tuple[float, float]:
    """Load a CSV file and calculate the mean and median of a column.

    Args:
        csv_path: Path to the input CSV file.
        column_name: Name of the column to analyze.

    Returns:
        A tuple of (mean_value, median_value) as Python floats.
    """
    dataframe = load_csv_data(csv_path)
    return compute_mean_and_median(dataframe, column_name)


def main() -> None:
    """Load 'data.csv' and print mean and median for the 'score' column."""
    data_file = Path("data.csv")
    target_column = "score"

    try:
        mean_score, median_score = calculate_column_statistics(
            data_file,
            target_column,
        )
    except (FileNotFoundError, ValueError) as error:
        print(f"Error calculating statistics: {error}")
    else:
        print(f"Statistics for '{target_column}' in '{data_file}':")
        print(f"Mean: {mean_score}")
        print(f"Median: {median_score}")


if __name__ == "__main__":
    main()
