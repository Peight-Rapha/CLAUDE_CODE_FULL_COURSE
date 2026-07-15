"""Create and display a sample pandas DataFrame with 3 columns and 5 rows."""

import pandas as pd


def create_sample_dataframe() -> pd.DataFrame:
    """Create a sample DataFrame with 3 columns and 5 rows.

    Returns:
        pd.DataFrame: DataFrame containing name, age, and city columns.
    """
    data = {
        "name": ["Alice", "Bob", "Charlie", "Diana", "Eve"],
        "age": [25, 30, 35, 40, 45],
        "city": ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"],
    }
    return pd.DataFrame(data)


def main() -> None:
    """Build the sample DataFrame and print it to stdout."""
    df = create_sample_dataframe()
    print(df)


if __name__ == "__main__":
    main()
