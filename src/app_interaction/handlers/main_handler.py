import os
import logging
from src.app_interaction.handlers.truck import handle_truck_trips
from src.database import Database
from src.notifications import send_telegram_alert
from src.configs import read_settings
from src.paths import get_main_path

logger = logging.getLogger("main_handler")

def main_handler(trucks_nums):
    db = Database()
    settings = read_settings()
    
    for truck_number in trucks_nums:
        try:
            logger.info(f"Обработка машины {truck_number}...")
            handle_truck_trips(truck_number)
        except Exception as e:
            logger.error(f"Ошибка при обработке машины {truck_number}: {e}")
            photo_path = None
            try:
                from src.device_manager import DeviceManager
                d = DeviceManager.get_instance().get_device()
                photo_path = os.path.join(get_main_path(), "storage", "error_screenshot.png")
                d.screenshot(photo_path)
            except Exception as screenshot_err:
                logger.error(f"Не удалось сделать скриншот: {screenshot_err}")
            
            send_telegram_alert(
                f"Ошибка при обработке машины {truck_number} из списка: {e}",
                photo_path=photo_path
            )
            
            if photo_path and os.path.exists(photo_path):
                try:
                    os.remove(photo_path)
                except Exception:
                    pass
            
    companies = settings.get("companies", [])
    logger.info("Копирование отфильтрованных поездок по компаниям...")
    db.copy_needed_trips(companies)
    
    logger.info("Сортировка таблиц...")
    db.sort_all()
    
    db_config = settings.get("database", {})
    main_table = db_config.get("main_table_name", "trips")
    main_spreadsheet = db_config.get("main_spreadsheet_name", "ТД-Лес")
    main_worksheet = db_config.get("main_worksheet_name", "Лист")
    
    logger.info(f"Экспорт основной таблицы '{main_table}' в '{main_spreadsheet}'...")
    db.export_to_google_sheets(main_table, main_spreadsheet, main_worksheet)
    
    for company in companies:
        table_name = company.get("table_name")
        spreadsheet_name = company.get("spreadsheet_name")
        worksheet_name = company.get("worksheet_name", "Лист1")
        if table_name and spreadsheet_name:
            logger.info(f"Экспорт таблицы '{table_name}' в '{spreadsheet_name}'...")
            db.export_to_google_sheets(table_name, spreadsheet_name, worksheet_name)