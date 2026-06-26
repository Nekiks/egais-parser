import requests
import json
import os

from src.paths import get_main_path

def read_notification_config():
    with open(os.path.join(get_main_path(), "configs", "notifications.json"), 'r', encoding='utf-8') as file:
        data = json.load(file)
        return data

def send_telegram_alert(message, bot_token:str = None, chats_id:str = None, photo_path:str = None):
    if bot_token is None or chats_id is None:
        config_data = read_notification_config()
        if bot_token is None:
            bot_token = config_data['bot_token']
        if chats_id is None:
            chats_id = config_data['chat_id']
    
    if isinstance(chats_id, list):
        chat_list = chats_id
    else:
        chat_list = [chats_id]

    for chat_id in chat_list:
        try:
            if photo_path and os.path.exists(photo_path):
                url = f"https://api.telegram.org/bot{bot_token}/sendPhoto"
                payload = {
                    "chat_id": chat_id,
                    "caption": message,
                }
                with open(photo_path, 'rb') as photo_file:
                    files = {
                        "photo": photo_file
                    }
                    requests.post(url, data=payload, files=files)
            else:
                url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                payload = {
                    "chat_id": chat_id,
                    "text": message,
                }
                requests.post(url, json=payload)
        except Exception as e:
            print(f"Ошибка отправки в Telegram: {e}")
