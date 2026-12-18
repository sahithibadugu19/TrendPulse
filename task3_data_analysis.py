
import os
import re
import pandas as pd
import numpy as np

# Input and output paths
INPUT_FILE = "data/trends_clean_20261218.csv"
OUTPUT_DIR = "data"


# Load cleaned data
def load_data():
    try:
        df = pd.read_csv(INPUT_FILE)
        print("Cleaned data loaded successfully!")
        print("Total records:", len(df))
        return df

    except FileNotFoundError:
        print("Error: Cleaned CSV file not found!")
        return pd.DataFrame()


# Category-wise analysis
def analyze_categories(df):
    print("\n========== CATEGORY ANALYSIS ==========")

    category_summary = df.groupby("category").agg(
        story_count=("post_id", "count"),
        mean_score=("score", "mean"),
        median_score=("score", "median"),
        mean_comments=("num_comments", "mean"),
        total_comments=("num_comments", "sum")
    ).reset_index()

    category_summary["mean_score"] = category_summary["mean_score"].round(2)
    category_summary["mean_comments"] = category_summary["mean_comments"].round(2)

    print(category_summary)

    return category_summary


# Find top authors
def analyze_authors(df):
    print("\n========== TOP AUTHORS ==========")

    top_authors = (
        df.groupby("author")
        .agg(
            story_count=("post_id", "count"),
            total_score=("score", "sum")
        )
        .sort_values(
            by=["story_count", "total_score"],
            ascending=False
        )
        .head(5)
        .reset_index()
    )

    print(top_authors)

    return top_authors


# Keyword frequency analysis
def analyze_keywords(df):
    print("\n========== KEYWORD FREQUENCY ==========")

    stop_words = {
        "the", "and", "for", "with", "from", "this",
        "that", "are", "was", "were", "has", "have",
        "had", "into", "about", "after", "before",
        "you", "your", "how", "why", "what", "when",
        "where", "who", "will", "can", "its", "their",
        "they", "them", "not", "but", "all", "new",
        "one", "out", "get", "our", "his", "her",
        "she", "him", "been", "being", "than", "more",
        "over", "under", "also", "only", "some", "most",
        "a", "an", "of", "to", "in", "on", "at", "by",
        "is", "it", "as", "be", "or", "if", "we", "i"
    }

    all_words = []

    for title in df["title"].dropna():
        words = re.findall(r"\b[a-zA-Z]{3,}\b", str(title).lower())

        for word in words:
            if word not in stop_words:
                all_words.append(word)

    keyword_counts = (
        pd.Series(all_words)
        .value_counts()
        .head(20)
        .rename_axis("keyword")
        .reset_index(name="frequency")
    )

    print(keyword_counts)

    return keyword_counts


# NumPy-based overall statistics
def analyze_overall(df):
    print("\n========== OVERALL STATISTICS ==========")

    scores = df["score"].to_numpy()
    comments = df["num_comments"].to_numpy()

    print("Total stories:", len(df))
    print("Average score:", round(np.mean(scores), 2))
    print("Median score:", np.median(scores))
    print("Average comments:", round(np.mean(comments), 2))
    print("Total comments:", np.sum(comments))


# Main execution
def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("===================================")
    print("       TRENDPULSE - TASK 3")
    print("          DATA ANALYSIS")
    print("===================================")

    df = load_data()

    if df.empty:
        print("No data available. Stopping analysis.")
        return

    # Perform analysis
    category_summary = analyze_categories(df)
    top_authors = analyze_authors(df)
    keyword_frequency = analyze_keywords(df)

    analyze_overall(df)

    # Export analysis results
    category_summary.to_csv(
        os.path.join(OUTPUT_DIR, "category_analysis.csv"),
        index=False
    )

    top_authors.to_csv(
        os.path.join(OUTPUT_DIR, "top_authors.csv"),
        index=False
    )

    keyword_frequency.to_csv(
        os.path.join(OUTPUT_DIR, "keyword_frequency.csv"),
        index=False
    )

    print("\nAnalysis files saved successfully!")
    print("1. data/category_analysis.csv")
    print("2. data/top_authors.csv")
    print("3. data/keyword_frequency.csv")

    print("\n===================================")
    print("          TASK 3 COMPLETED")
    print("===================================")


if __name__ == "__main__":
    main()

