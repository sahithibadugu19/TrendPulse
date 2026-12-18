
import requests
import json
import os
from datetime import datetime

# HackerNews API URLs
BASE_URL = "https://hacker-news.firebaseio.com/v0"
TOP_STORIES_URL = f"{BASE_URL}/topstories.json"
ITEM_URL = f"{BASE_URL}/item/{{}}.json"

# Identify our application to the API
HEADERS = {"User-Agent": "TrendPulse/1.0"}

MAX_PER_CATEGORY = 25

# Keywords used to classify news stories
CATEGORY_KEYWORDS = {
    "technology": [
        "ai", "artificial intelligence", "software",
        "technology", "tech", "computer", "python",
        "programming", "robot", "machine learning",
        "google", "microsoft", "apple", "cybersecurity",
        "startup", "internet", "chip"
    ],

    "worldnews": [
        "world", "global", "government", "politics",
        "president", "election", "war", "country",
        "international", "minister", "china", "india",
        "ukraine", "russia", "economy", "diplomacy"
    ],

    "sports": [
        "sports", "football", "cricket", "basketball",
        "tennis", "olympics", "fifa", "nba",
        "player", "match", "championship", "athlete",
        "tournament", "soccer", "formula 1"
    ],

    "science": [
        "science", "research", "scientist", "space",
        "nasa", "physics", "biology", "chemistry",
        "climate", "discovery", "study", "experiment",
        "planet", "universe", "quantum"
    ],

    "entertainment": [
        "movie", "film", "music", "actor", "actress",
        "celebrity", "netflix", "game", "gaming",
        "entertainment", "series", "tv", "album",
        "concert", "anime", "festival"
    ]
}


def classify_category(title):
    # Convert title to lowercase for case-insensitive matching
    title = title.lower()

    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in title:
                return category

    return None


def fetch_top_story_ids():
    # Fetch the latest top story IDs from HackerNews
    try:
        response = requests.get(
            TOP_STORIES_URL,
            headers=HEADERS,
            timeout=15
        )

        response.raise_for_status()

        story_ids = response.json()

        if not isinstance(story_ids, list):
            print("Invalid response received from HackerNews.")
            return []

        print("Total story IDs fetched:", len(story_ids))
        return story_ids

    except requests.exceptions.RequestException as error:
        print("Network error:", error)

    except ValueError:
        print("Invalid JSON response received.")

    return []


def fetch_story(story_id):
    # Retrieve the details of an individual story
    try:
        url = ITEM_URL.format(story_id)

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=15
        )

        response.raise_for_status()

        story = response.json()

        if isinstance(story, dict):
            return story

    except requests.exceptions.RequestException:
        print("Unable to fetch story:", story_id)

    except ValueError:
        print("Invalid story response:", story_id)

    return None


def collect_trending_stories():

    # Create an empty list for each required category
    categories = {
        category: []
        for category in CATEGORY_KEYWORDS
    }

    story_ids = fetch_top_story_ids()

    # Use the same collection timestamp for this run
    collected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for story_id in story_ids:

        # Stop when all categories have reached 25 stories
        if all(
            len(stories) >= MAX_PER_CATEGORY
            for stories in categories.values()
        ):
            break

        story = fetch_story(story_id)

        if not story:
            continue

        title = story.get("title")

        # Skip records without a valid title
        if not isinstance(title, str) or not title.strip():
            continue

        category = classify_category(title)

        # Ignore stories that do not match our categories
        if category is None:
            continue

        # Enforce the maximum limit for each category
        if len(categories[category]) >= MAX_PER_CATEGORY:
            continue

        # Create a record using the seven required fields
        record = {
            "post_id": story.get("id", story_id),
            "title": title.strip(),
            "category": category,
            "score": story.get("score", 0) or 0,
            "num_comments": story.get("descendants", 0) or 0,
            "author": story.get("by", "Unknown") or "Unknown",
            "collected_at": collected_at
        }

        categories[category].append(record)

        print(f"[{category}] {title}")

    # Combine all category records into one list
    all_stories = []

    for records in categories.values():
        all_stories.extend(records)

    return all_stories, categories


def save_data(stories):

    # Create the data folder if it does not exist
    os.makedirs("data", exist_ok=True)

    # Generate a date-based filename
    date_string = datetime.now().strftime("%Y%m%d")

    filename = f"data/trends_{date_string}.json"

    try:
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(
                stories,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nData saved successfully!")
        print("Output file:", filename)
        print("Total stories:", len(stories))

        return True

    except OSError as error:
        print("File saving error:", error)
        return False


def main():

    print("===== TREND PULSE DATA COLLECTION =====")

    stories, categories = collect_trending_stories()

    # Display the number of stories collected per category
    print("\nCATEGORY SUMMARY")

    for category, records in categories.items():
        print(category, ":", len(records))

    # Save the collected dataset
    save_data(stories)

    print("\nTask 1 execution completed!")


if __name__ == "__main__":
    main()
