import json
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

service = Service('C:/Users/Meriem/Downloads/chromedriver-win64/chromedriver-win64/chromedriver.exe')
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
driver = webdriver.Chrome(service=service, options=options)

hashtags = [
    "GazaGenocide", "palestine", "FreePalestine", "Gaza", "Hamas", 
    "PalestinianHasRights", "Palestinians", "Genocide", "GazaHolocaust", 
    "GazaStarving", "GazaWar", "GazaUnderFire", "GazaBleedsSilently"
]

query = "%20OR%20".join([f"%23{tag}" for tag in hashtags])
target_url = f"https://x.com/search?q={query}&src=typed_query&f=top&l=en"  

driver.get(target_url)

wait = WebDriverWait(driver, 10)
wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

tweets_data = []
scroll_attempts = 0
row_id = 1  

while len(tweets_data) < 500 and scroll_attempts < 100: 
    driver.find_element(By.TAG_NAME, "body").send_keys(Keys.PAGE_DOWN)
    time.sleep(2) 
    scroll_attempts += 1
    
    tweets = driver.find_elements(By.XPATH, "//article[@data-testid='tweet']")
    
    for tweet in tweets:
        try:
            content = tweet.text.split("\n")
            tweet_text = " ".join(content[2:]) if len(content) > 2 else " ".join(content)
            tweet_text = " ".join(tweet_text.split(" ")[2:]) if tweet_text.startswith("·") else tweet_text
            
            tweet_link_element = tweet.find_element(By.XPATH, ".//a[contains(@href, '/status/')]")
            tweet_url = tweet_link_element.get_attribute("href")
            
            user_element = tweet.find_element(By.XPATH, ".//div[@data-testid='User-Name']")
            user_id = user_element.text.split("\n")[0]
            
            time_element = tweet.find_element(By.XPATH, ".//time")
            tweet_date = time_element.get_attribute("datetime")
            
            tweets_data.append({
                "row_id": row_id,
                "source": "Twitter",
                "post_url": tweet_url,
                "comment": tweet_text.strip(),
                "date": tweet_date,
                "user_id": user_id.strip()
            })
            row_id += 1
            
            if len(tweets_data) >= 500:
                break 
        
        except Exception as e:
            print(f"Error scraping tweet: {e}")

df = pd.DataFrame(tweets_data, columns=["row_id", "source", "post_url", "comment", "date", "user_id"])

csv_filename = "filtered_tweets_english.csv"
df.to_csv(csv_filename, index=False, encoding="utf-8")

json_filename = "filtered_tweets_english.json"
df.to_json(json_filename, orient="records", force_ascii=False, indent=4)

print(f"✅ Scraped {len(df)} tweets in English. Saved to {csv_filename} and {json_filename}")

driver.quit()

print("Scraping completed.")
