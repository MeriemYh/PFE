from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import pandas as pd
from datetime import datetime, timedelta

def convert_date(date_text):
    current_year = datetime.now().year
    if "mo" in date_text:  
        months_ago = int(date_text.replace("mo", "").strip())
        new_date = datetime.now() - timedelta(days=months_ago * 30) 
        return new_date.year
    elif "d" in date_text:  
        return current_year
    elif "y" in date_text: 
        years_ago = int(date_text.replace("y", "").strip())
        return current_year - years_ago
    elif any(month in date_text for month in ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]):
        return current_year  
    else:
        return current_year  

URLS = [

    "https://www.quora.com/topic/Free-Palestine-Movement-organization",
    "https://www.quora.com/topic/Palestine" , 
    "https://www.quora.com/topic/Israel",
    "https://www.quora.com/topic/Hamas",
    "https://www.quora.com/topic/Israel-Gaza-Conflict",
    "https://www.quora.com/topic/Arab-Israel-Conflict",
    "https://www.quora.com/topic/Israeli-Palestinian-Conflict",
    "https://www.quora.com/topic/Israel-Gaza-Conflict",
    "https://www.quora.com/topic/Gaza-Strip",
    "https://www.quora.com/topic/Human-Rights",
    "https://www.quora.com/topic/State-of-Palestine",
    "https://www.quora.com/topic/Israelis",
    "https://www.quora.com/topic/History-of-Palestine",
    "https://www.quora.com/topic/Genocide",
    "https://www.quora.com/topic/Zionists",


]

options = webdriver.ChromeOptions()
options.add_argument('--headless')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')

wd = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

posts = []

for URL in URLS:
    wd.get(URL)
    time.sleep(3) 

    lh = wd.execute_script("return document.body.scrollHeight")
    while True:
        wd.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        nh = wd.execute_script("return document.body.scrollHeight")
        if nh == lh:
            break
        lh = nh

    spans = wd.find_elements("css selector", "span.q-box.qu-userSelect--text")
    dates = wd.find_elements("css selector", "a.q-box.qu-cursor--pointer.qu-hover--textDecoration--underline.answer_timestamp")

    for span, date in zip(spans, dates):
        text = span.text.strip()
        date_text = date.text.strip()
        formatted_date = convert_date(date_text)
        if text:
            posts.append(["Quora", URL, text, formatted_date, "Anonymous"])

if posts:
    df = pd.DataFrame(posts, columns=["Source", "Post_URL", "Comment", "Date", "User_ID"])
    df.to_csv("quora_scraped_data.csv", index=False, encoding='utf-8')
    print("quora.csv")
else:
    print("No data .")

wd.quit()
