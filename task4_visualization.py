
import os
import pandas as pd
import matplotlib.pyplot as plt

# Input and output paths
INPUT_FILE = "data/trends_clean_20261218.csv"
OUTPUT_DIR = "output"


# Load cleaned data
def load_data():
    try:
        df = pd.read_csv(INPUT_FILE)
        print("Cleaned data loaded successfully!")
        print("Total stories:", len(df))
        return df

    except FileNotFoundError:
        print("Error: Cleaned CSV file not found!")
        return pd.DataFrame()


# Create category distribution pie chart
def plot_category_distribution(df):
    category_counts = df["category"].value_counts()

    plt.figure(figsize=(8, 6))
    plt.pie(
        category_counts,
        labels=category_counts.index,
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Trending News Distribution by Category")
    plt.tight_layout()

    plt.savefig(
        os.path.join(OUTPUT_DIR, "category_distribution.png"),
        dpi=300
    )
    plt.close()

    print("Category distribution chart saved.")


# Create category-wise average score bar chart
def plot_category_scores(df):
    category_scores = df.groupby("category")["score"].mean()

    plt.figure(figsize=(9, 6))
    category_scores.plot(kind="bar")

    plt.title("Average Story Score by Category")
    plt.xlabel("Category")
    plt.ylabel("Average Score")
    plt.xticks(rotation=30)
    plt.tight_layout()

    plt.savefig(
        os.path.join(OUTPUT_DIR, "category_scores.png"),
        dpi=300
    )
    plt.close()

    print("Category score chart saved.")


# Create score vs comments scatter plot
def plot_score_vs_comments(df):
    plt.figure(figsize=(9, 6))

    plt.scatter(
        df["score"],
        df["num_comments"],
        alpha=0.7
    )

    plt.title("Story Score vs Number of Comments")
    plt.xlabel("Story Score")
    plt.ylabel("Number of Comments")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        os.path.join(OUTPUT_DIR, "score_vs_comments.png"),
        dpi=300
    )
    plt.close()

    print("Score vs comments chart saved.")


# Create top 10 stories horizontal bar chart
def plot_top_stories(df):
    top_stories = df.nlargest(10, "score").sort_values("score")

    plt.figure(figsize=(12, 8))

    plt.barh(
        top_stories["title"],
        top_stories["score"]
    )

    plt.title("Top 10 Trending News Stories")
    plt.xlabel("Story Score")
    plt.ylabel("Story Title")
    plt.tight_layout()

    plt.savefig(
        os.path.join(OUTPUT_DIR, "top_10_stories.png"),
        dpi=300
    )
    plt.close()

    print("Top 10 stories chart saved.")


# Main execution
def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("===================================")
    print("       TRENDPULSE - TASK 4")
    print("         DATA VISUALIZATION")
    print("===================================")

    df = load_data()

    if df.empty:
        print("No data available for visualization.")
        return

    print("\nGenerating visualizations...")

    plot_category_distribution(df)
    plot_category_scores(df)
    plot_score_vs_comments(df)
    plot_top_stories(df)

    print("\nAll visualizations saved in the output folder.")

    print("\n===================================")
    print("          TASK 4 COMPLETED")
    print("===================================")


if __name__ == "__main__":
    main()

