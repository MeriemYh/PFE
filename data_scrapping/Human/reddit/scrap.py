import praw
import pandas as pd
import time
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

reddit = praw.Reddit(
    client_id=os.getenv("REDDIT_CLIENT_ID"),
    client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
    user_agent=os.getenv("REDDIT_USER_AGENT"),
    username=os.getenv("REDDIT_USERNAME")
)

KEYWORDS = [
    "palestine", 
    "gaza", 
    "israelpalestine", 
    "gazainvasionfootage", 
    "palestinenews",
    "Hamas"
]

SUBREDDITS = [
    "Palestine", "hamasnews", "palestinenews",
    "Gaza", "IsraelPalestine", "GazaInvasionFootage",
    "Jewish", "worldnews"
]

dataset = []
COMMENTS_PER_POST = 1000  
POSTS_PER_SUBREDDIT = 100  

def contains_keyword(text):
    text_lower = text.lower()
    for keyword in KEYWORDS:
        if keyword in text_lower:
            return keyword
    return None

def process_submission(submission, keyword, subreddit):
    if not submission.is_self:
        return  

    dataset.append({
        "source": "Reddit",
        "subreddit": subreddit,
        "keyword": keyword,
        "post_url": submission.url,
        "comment": None,
        "date": submission.created_utc,
        "user_id": str(submission.author) if submission.author else "[deleted]"
    })

    submission.comments.replace_more(limit=0)
    comments = submission.comments.list()[:COMMENTS_PER_POST]

    for comment in comments:
        dataset.append({
            "source": "Reddit",
            "subreddit": subreddit,
            "keyword": keyword,
            "post_url": submission.url,
            "comment": comment.body,
            "date": comment.created_utc,
            "user_id": str(comment.author) if comment.author else "[deleted]"
        })

try:
    print("Scraping recent posts...")

    for subreddit in SUBREDDITS:
        for keyword in KEYWORDS:
            print(f"Searching '{keyword}' in r/{subreddit}...")

            submissions = reddit.subreddit(subreddit).search(
                keyword,
                sort="new",
                time_filter="year",
                limit=POSTS_PER_SUBREDDIT
            )

            for submission in submissions:
                matched_keyword = contains_keyword(
                    submission.title + (submission.selftext or "")
                )

                if matched_keyword:
                    process_submission(submission, matched_keyword, subreddit)
                    time.sleep(1)  # avoid rate limit

except Exception as e:
    print(f"Error: {e}")

if dataset:
    df = pd.DataFrame(dataset)
    df["date"] = pd.to_datetime(df["date"], unit="s")
    df.to_csv("reddit.csv", index=False)

    print(f"Saved {len(df)} entries "
          f"({len(df[df['comment'].isna()])} posts).")
else:
    print("No data collected.")