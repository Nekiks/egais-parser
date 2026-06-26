import os

from src.paths import get_main_path
from src.notifications import send_telegram_alert

def read_trucks(filename = os.path.join(get_main_path(), "configs", "trucks.txt")) -> list:
    words_list = []
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            for line in file:
                word = line.strip() 
                if word: 
                    words_list.append(word)
    except FileNotFoundError:
        print(f"Ошибка: Файл '{filename}' не найден.")
        send_telegram_alert(f"Произошла ошибка при чтении {filename}: файл не существует.")

    except Exception as e:
        print(f"Произошла ошибка при чтении файла: {e}")
        send_telegram_alert(f"Произошла ошибка при чтении {filename}: {e}")

    return words_list


import json

def read_settings(filename = os.path.join(get_main_path(), "configs", "settings.json")) -> dict:
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            return json.load(file)
    except Exception as e:
        print(f"Ошибка при чтении файла настроек {filename}: {e}")
        return {
            "companies": [
                {"search_string": "000000000", "table_name": "company_trips", "spreadsheet_name": "CompanyName", "worksheet_name": "Sheet1"}
            ],
            "app": {
                "package_name": "by.erpbel.egais2",
                "login": "",
                "password": ""
            },
            "database": {
                "main_table_name": "trips",
                "main_spreadsheet_name": "ТД-Лес",
                "main_worksheet_name": "Лист"
            }
        }