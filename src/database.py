import sqlite3
import gspread
import os

from oauth2client.service_account import ServiceAccountCredentials

from src.paths import get_main_path

class Database:
    _instance = None
    
    def __new__(cls, db_name:str = os.path.join(get_main_path(), "storage", "database.db")):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    def __init__(self, db_name:str = os.path.join(get_main_path(), "storage", "database.db")):
        if not self._initialized:
            self.db_name = db_name
            db_dir = os.path.dirname(self.db_name)
            if db_dir:
                os.makedirs(db_dir, exist_ok=True)
            self.connection = sqlite3.connect(self.db_name)
            self.cursor = self.connection.cursor()
            self._initialized = True
            self._init_schema()
            
    def _init_schema(self):
        schema = {
            "date_doc" : "TEXT",
            "number_doc" : "TEXT PRIMARY KEY",
            "truck_number" : "TEXT",
            "contract_buyer" : "TEXT",
            "wood_volume" : "TEXT",
            "contract_seller" : "TEXT",
            "organization_shipper" : "TEXT",
            "contract_number" : "TEXT",
            "contract_date" : "TEXT",
            "contract_max_volume" : "TEXT",
            "contract_volume" : "TEXT",
            "contract_type" : "TEXT",
            "unloading_point" : "TEXT",
            "loading_point" : "TEXT",
            "geo_location" : "TEXT",
            "truck_label" : "TEXT",
            "trailer_number" : "TEXT",
            "trailer_label" : "TEXT",
            "driver_name" : "TEXT",
            "contract_sum" : "TEXT",
            "sent_time" : "TEXT",
        }
        self.create_table(schema, "trips")
    
    def create_table(self, columns:dict[str, str], table_name:str = "trips"):
        columns_ = ", ".join([f"{name} {type_}" for name, type_ in columns.items()])
        query = f"CREATE TABLE IF NOT EXISTS {table_name} ({columns_})"
        self.cursor.execute(query)
        self.connection.commit()

    def insert_records(self, data:dict[str, any], table_name:str = "trips") -> int:
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))

        query = f"INSERT OR REPLACE INTO {table_name} ({columns}) VALUES ({placeholders})"
        self.cursor.execute(query, tuple(data.values()))
        self.connection.commit()
        return self.cursor.lastrowid
    
    def sort_table_by_date_and_truck(self, table_name:str = "trips"):
        try:
            self.cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}'")
            if not self.cursor.fetchone():
                raise ValueError(f"Таблица '{table_name}' не существует")

            self.cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}'")
            create_table_result = self.cursor.fetchone()
            
            if not create_table_result or not create_table_result[0]:
                raise ValueError(f"Не удалось получить структуру таблицы '{table_name}'")
                
            create_table_sql = create_table_result[0]
            
            self.cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='index' AND tbl_name='{table_name}' AND sql IS NOT NULL")
            indexes_sql = [row[0] for row in self.cursor.fetchall()]
            
            temp_table_name = f"{table_name}_temp_sort"
            self.cursor.execute(create_table_sql.replace(table_name, temp_table_name))
            
            self.cursor.execute(f"""
            INSERT INTO {temp_table_name} 
            SELECT * FROM {table_name} 
            ORDER BY 
                date_doc ASC NULLS LAST, 
                truck_number ASC NULLS LAST
            """)
            
            self.cursor.execute(f"DROP TABLE {table_name}")

            self.cursor.execute(f"ALTER TABLE {temp_table_name} RENAME TO {table_name}")
            
            for index_sql in indexes_sql:
                if index_sql: 
                    try:
                        new_index_sql = index_sql.replace(table_name, temp_table_name).replace(temp_table_name, table_name)
                        self.cursor.execute(new_index_sql)
                    except Exception as index_error:
                        print(f"Не удалось восстановить индекс: {index_error}")
            
            self.connection.commit()
            return True
        
        except Exception as e:
            self.connection.rollback()
            print(f"Ошибка при сортировке таблицы: {str(e)}")
            return False

    def _copy_trips(self, search_string, target_table, source_table:str = "trips"):
        try:
            # Создаем таблицу, если ее нет (с такой же структурой как trips)
            self.cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {target_table} AS
            SELECT * FROM {source_table} WHERE 0
            """)
            
            self.cursor.execute(f"""
            INSERT OR REPLACE INTO {target_table}
            SELECT * FROM {source_table}
            WHERE contract_buyer LIKE '%' || ? || '%'
            """, (search_string,))
            
            self.connection.commit()
            return True
        
        except Exception as e:
            self.connection.rollback()
            print(f"Ошибка: {e}")
            return False

    def copy_needed_trips(self, companies_list = None):
        if companies_list is None:
            from src.configs import read_settings
            settings = read_settings()
            companies_list = settings.get("companies", [])

        if isinstance(companies_list, dict):
            for company, target_table in companies_list.items():
                self._copy_trips(company, target_table)
        elif isinstance(companies_list, list):
            for company in companies_list:
                search_string = company.get("search_string")
                table_name = company.get("table_name")
                if search_string and table_name:
                    self._copy_trips(search_string, table_name)

    def get_tables(self):
        try:
            self.cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' 
            AND name NOT LIKE '%\\_temp' ESCAPE '\\'
            """)
            
            return [row[0] for row in self.cursor.fetchall()]
        
        except Exception as e:
            print(f"Ошибка при получении списка таблиц: {e}")
            return []

    def sort_all(self):
        tables = self.get_tables()
        for table in tables:
            self.sort_table_by_date_and_truck(table)

    def export_to_google_sheets(self, table_name:str = "trips", spreadsheet_name:str = "ТД-Лес", worksheet_name:str = "Лист"):
        from src.configs import read_settings
        settings = read_settings()
        db_config = settings.get("database", {})
        
        creds_file_rel = db_config.get("credentials_file", "configs/google_credentials.json")
        creds_path = os.path.join(get_main_path(), creds_file_rel)
        scopes = db_config.get("scopes", [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ])
    
        self.cursor.execute(f"SELECT * FROM {table_name}")
        data = self.cursor.fetchall()
        
        self.cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [column[1] for column in self.cursor.fetchall()]
        
        credentials = ServiceAccountCredentials.from_json_keyfile_name(creds_path, scopes)
        gc = gspread.authorize(credentials)
        
        try:
            spreadsheet = gc.open(spreadsheet_name)
        except gspread.SpreadsheetNotFound:
            spreadsheet = gc.create(spreadsheet_name)  
        try:
            worksheet = spreadsheet.worksheet(worksheet_name)
            existing_headers = worksheet.row_values(1)
            if existing_headers != columns:
                worksheet.update('A1', [columns])
        except gspread.WorksheetNotFound:
            worksheet = spreadsheet.add_worksheet(title=worksheet_name, rows="100", cols="20")
            worksheet.update('A1', [columns])
        
        if len(worksheet.get_all_values()) > 1:
            worksheet.delete_rows(2, len(worksheet.get_all_values()))
        
        if data:
            cell_list = worksheet.range(f'A2:{chr(65 + len(columns) - 1)}{len(data) + 1}')
            
            for i, row in enumerate(data):
                for j, value in enumerate(row):
                    cell_list[i * len(columns) + j].value = str(value) if value is not None else ''
            
            worksheet.update_cells(cell_list)
