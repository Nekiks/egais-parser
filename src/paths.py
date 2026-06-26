import os
import sys

from pathlib import Path

def get_main_path(start_dir=None):
    
    if start_dir is None:
        start_dir = os.getcwd()
    
    current_dir = os.path.abspath(start_dir)
    
    while True:
        if os.path.isfile(os.path.join(current_dir, '.maindir')):
            return current_dir
        
        parent_dir = os.path.dirname(current_dir)
        
        if parent_dir == current_dir:
            raise FileNotFoundError("Файл .maindir не найден. Главная директория не найдена")
        
        current_dir = parent_dir


def _initialize_workspace():
    try:
        main_path = get_main_path()
        
        storage_dir = os.path.join(main_path, "storage")
        os.makedirs(storage_dir, exist_ok=True)
        
        configs_dir = os.path.join(main_path, "configs")
        os.makedirs(configs_dir, exist_ok=True)
        
        files_to_init = {
            os.path.join(configs_dir, "trucks.txt"): "",
            os.path.join(configs_dir, "notifications.json"): '{\n  "bot_token": "",\n  "chat_id": ""\n}',
            os.path.join(configs_dir, "google_credentials.json"): "{}",
            os.path.join(configs_dir, "settings.json"): '{\n  "companies": [\n    {"search_string": "000000000", "table_name": "company_trips", "spreadsheet_name": "CompanyName", "worksheet_name": "Sheet1"}\n  ],\n  "app": {\n    "package_name": "by.erpbel.egais2",\n    "login": "",\n    "password": ""\n  },\n  "database": {\n    "main_table_name": "trips",\n    "main_spreadsheet_name": "MainSpreadsheet",\n    "main_worksheet_name": "Sheet",\n    "credentials_file": "configs/google_credentials.json",\n    "scopes": [\n      "https://spreadsheets.google.com/feeds",\n      "https://www.googleapis.com/auth/drive"\n    ]\n  }\n}'
        }
        
        for filepath, content in files_to_init.items():
            if not os.path.exists(filepath):
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
    except Exception:
        pass

_initialize_workspace()


