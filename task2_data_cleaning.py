
import json
import os
from datetime import datetime

import pandas as pd

# Input and output file paths
INPUT_FILE = "data/trends_20261218.json"
OUTPUT_DIR = "data"

# Required columns
REQUIRED_COLUMNS = [
    "post_id",
    "title",
    "category",
    "score",
    "num_comments",
    "author",
    "collected_at"
]


# Load collected JSON data
def load_data():
    try:
        with open(INPUT_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except FileNotFoundError:
        print("Error: Input JSON file not found!")
        return []

    except json.JSONDecodeError:
        print("Error: Invalid JSON file!")
        return []


# Clean and preprocess the data
def clean_data(data):

    if not data:
        print("No data available for cleaning.")
        return pd.DataFrame(columns=REQUIRED_COLUMNS)

    df = pd.DataFrame(data)

    # Handle missing columns
    for column in REQUIRED_COLUMNS:
        if column not in df.columns:
            df[column] = None

    # Keep only required columns
    df = df[REQUIRED_COLUMNS].copy()

    # Clean post IDs
    df["post_id"] = pd.to_numeric(
        df["post_id"], errors="coerce"
    )
    df = df.dropna(subset=["post_id"])
    df["post_id"] = df["post_id"].astype("int64")

    # Clean titles
    df["title"] = df["title"].fillna("").astype(str).str.strip()
    df = df[df["title"] != ""]

    # Clean scores and comments
    for column in ["score", "num_comments"]:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )
        df[column] = df[column].fillna(0).clip(lower=0)
        df[column] = df[column].astype("int64")

    # Clean author names
    df["author"] = (
        df["author"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )
    df.loc[df["author"] == "", "author"] = "Unknown"

    # Normalize categories
    valid_categories = [
        "technology",
        "worldnews",
        "sports",
        "science",
        "entertainment"
    ]

    df["category"] = (
        df["category"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df = df[df["category"].isin(valid_categories)]

    # Convert timestamps into datetime format
    df["collected_at"] = pd.to_datetime(
        df["collected_at"], errors="coerce"
    )

    # Remove rows with invalid timestamps
    df = df.dropna(subset=["collected_at"])

    # Remove duplicate posts
    df = df.drop_duplicates(
        subset=["post_id"], keep="first"
    )

    # Format timestamps
    df["collected_at"] = df["collected_at"].dt.strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    return df.reset_index(drop=True)


# Main execution
def main():

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("===================================")
    print("       TRENDPULSE - TASK 2")
    print("          DATA CLEANING")
    print("===================================")

    print("\nLoading collected news data...")

    data = load_data()

    print("Records loaded:", len(data))

    print("\nCleaning data...")

    cleaned_df = clean_data(data)

    # Generate output filename
    output_file = os.path.join(
        OUTPUT_DIR,
        f"trends_clean_{datetime.now().strftime('%Y%m%d')}.csv"
    )

    # Save cleaned data
    cleaned_df.to_csv(output_file, index=False)

    print("\nData cleaning completed successfully!")

    print("Clean records:", len(cleaned_df))

    print("Output saved to:", output_file)

    print("\nCleaned data preview:")
    print(cleaned_df.head())

    print("\nFinal columns:")
    print(cleaned_df.columns.tolist())

    print("\n===================================")
    print("          TASK 2 COMPLETED")
    print("===================================")


if __name__ == "__main__":
    main()

