from telethon import TelegramClient
import pandas as pd
import asyncio
import re
import csv
import os
from dotenv import load_dotenv

load_dotenv()

api_id = int(os.getenv('API_ID'))
api_hash = os.getenv('API_HASH')
phone_number = os.getenv('PHONE_NUMBER')

client = TelegramClient('session_name', api_id, api_hash)

def is_english(text):
    return bool(re.match(r'^[A-Za-z0-9\s.,!?\'"()]*$', text))

def save_message_real_time(channel, message):
    file_name = 'telegram_english_messages.csv'
    file_exists = os.path.isfile(file_name)

    with open(file_name, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        if not file_exists:
            writer.writerow(['Channel', 'Message ID', 'Date', 'Sender ID', 'Text'])

        writer.writerow([channel, message.id, message.date, message.sender_id, message.text])

async def fetch_messages(channel_usernames):
    await client.start(phone=phone_number)

    if not await client.is_user_authorized():
        print("login failed.")
        return
    
    print("login successful.")

    for channel_username in channel_usernames:
        print(f"📢 Fetching messages from: {channel_username}")

        async for message in client.iter_messages(channel_username, limit=1000000): 
            if message.text and is_english(message.text):
                print(f"[{channel_username}] {message.text}")  
                save_message_real_time(channel_username, message)

async def main():
    channel_usernames = ['Israelhamasnews', 'HamasIsraeli']  
 
    await fetch_messages(channel_usernames) 

with client:
    client.loop.run_until_complete(main())
