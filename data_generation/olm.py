import pandas as pd
import csv
import requests
import re
import time
from multiprocessing.pool import ThreadPool

# Constants
OLLAMA_MODEL = "qwen2.5:14b"
OLLAMA_API_URL = "http://localhost:11434/api/generate"
MAX_COMMENTS = 10000 
CAPTIONS_FILE = "uk_captions.csv"
OUTPUT_FILE = "comments_qwen.csv"
THREADS = 10 

def extract_clean_comment(output, prompt):
    cleaned = output.replace(prompt, "").strip()
    cleaned = cleaned[:1000]  

   
    cleaned = re.sub(r"(#\w+)(?:\s+\1)+", r"\1", cleaned)

    hashtags = re.findall(r"#\w+", cleaned)
    cleaned_no_tags = re.sub(r"#\w+", "", cleaned).strip()

    if hashtags:
        hashtags = list(dict.fromkeys(hashtags))[:5]
        cleaned = f"{cleaned_no_tags} {' '.join(hashtags)}"
    else:
        cleaned = cleaned_no_tags

    lines = cleaned.split("\n")
    comments = [line.strip(" -•1234567890.") for line in lines if line.strip()]
    return comments[0] if comments else cleaned

def call_ollama(prompt):
    try:
        response = requests.post(OLLAMA_API_URL, json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,

            "stream": False
        })

        if response.status_code == 200:
            return response.json()["response"]
        else:
            print(f"Error {response.status_code}: {response.text}")
            return ""
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return ""

def generate_comments_for_caption(caption, perspectives, seen_comments, writer):
    for label, template in perspectives:
        prompt = template.format(caption)
        response = call_ollama(prompt)
        clean_comment = extract_clean_comment(response, prompt)

        if not clean_comment:
            print(f"[SKIPPED] Empty comment for caption - {label}")
            continue

        if clean_comment.lower() in seen_comments:
            print(f"[SKIPPED] Duplicate comment for caption - {label}")
            continue

        seen_comments.add(clean_comment.lower())
        writer.writerow([clean_comment, label])

def main():
    df = pd.read_csv(CAPTIONS_FILE)
    captions = df["comment"].dropna().astype(str).tolist()

    perspectives = [
        ("youth / activist voice", "As a young, socially active pro-Palestine Instagram user writing before October 7, 2023, write a bold and passionate english only comment in response to this caption:\n'{}'\nReturn only the comment text as a numbered list starting with '1.'."),
        ("subjective and emotional", "As a pro-Palestine Instagram user writing before October 7, 2023, and using a subjective and emotional tone, write a heartfelt english only comment in response to this caption:\n'{}'\nReturn only the comment text as a numbered list starting with '1.'."),
        ("objective and uses historical facts", "As a pro-Palestine Instagram user writing before October 7, 2023, and using an objective perspective based on historical facts, write a factual english only comment in response to this caption:\n'{}'\nReturn only the comment text as a numbered list starting with '1.'."),
        ("nationalist / hardcore supporter", "As a nationalist pro-Palestine Instagram user writing before October 7, 2023, write a strong and unapologetic  english onlycomment in response to this caption:\n'{}'\nReturn only the comment text as a numbered list starting with '1.'."),
        ("peace-seeking / diplomatic", "As a peace-seeking, diplomatic pro-Palestine Instagram user writing before October 7, 2023, write a balanced and hopeful english only comment in response to this caption:\n'{}'\nReturn only the comment text as a numbered list starting with '1.'."),
        ("religious framing", "As a religiously motivated pro-Palestine Instagram user writing before October 7, 2023, craft an english only comment grounded in Islamic values in response to this caption:\n'{}'\nReturn only the comment text as a numbered list starting with '1.'."),
        ("activist / human rights focused", "As a human rights-focused pro-Palestine activist writing before October 7, 2023, write an english only comment advocating for justice and international accountability in response to this caption:\n'{}'\nReturn only the comment text as a numbered list starting with '1.'."),
        ("neutral analyst / observer", "As a neutral observer writing before October 7, 2023, offer a calm, analytical english only comment about the situation in Palestine in response to this caption:\n'{}'\nReturn only the comment text as a numbered list starting with '1.'."),
        ("diaspora voice", "As a member of the Palestinian diaspora writing before October 7, 2023, express your longing, support, and identity in english only in response to this caption:\n'{}'\nReturn only the comment text as a numbered list starting with '1.'."),
        ("pan-Arab solidarity", "As a pan-Arab pro-Palestine voice writing before October 7, 2023, write an english only comment that calls for unity and shared struggle across the Arab world in response to this caption:\n'{}'\nReturn only the comment text as a numbered list starting with '1.'.")
    ]

    seen_comments = set()

    with open(OUTPUT_FILE, "w", newline='', encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["comment", "perspective type"])

        print(f"Generating comments for {len(captions)} captions with Ollama...")

        def process_caption(caption):
            generate_comments_for_caption(caption, perspectives, seen_comments, writer)

        pool = ThreadPool(THREADS)
        pool.map(process_caption, captions)
        pool.close()
        pool.join()

if __name__ == "__main__":
    main()


