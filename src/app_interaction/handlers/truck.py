import os
import time
import logging
from pprint import pprint

from src.device_manager import DeviceManager
from src.app_interaction.page_objects.main_page import MainPage
from src.app_interaction.page_objects.trip_page import TripPage
from src.app_interaction.page_objects.trips_list_page import TripsListPage
from src.database import Database
from src.notifications import send_telegram_alert
from src.paths import get_main_path

logger = logging.getLogger("truck")

def check_trips_exists(attemps:int = 15, delay_attemps:int = 0.1):
    d = DeviceManager.get_instance().get_device()
    attemp = 0
    while attemp < attemps:
        time.sleep(delay_attemps)
        attemp += 1
        if d(resourceId = "by.erpbel.egais2:id/rv_list").exists():
            return True
    return False

def handle_truck_trips(truck_number:str, attemps:int = 30) -> list[dict]:
    d = DeviceManager.get_instance().get_device()

    main_p = MainPage()
    trips_list_p = TripsListPage()
    trip_p = TripPage()
    db = Database()

    main_p.enter_truck(truck_number)
    main_p.click_search()

    if not check_trips_exists():
        return

    time.sleep(0.5)
    trips_nums = trips_list_p.get_trips_nums()
    trips_data = []
    
    for doc_number in trips_nums:
        main_p.enter_number_doc(doc_number)
        main_p.click_search()

        time.sleep(0.3)
        attemp = 0 
        exists = False
        while attemp < attemps:
            time.sleep(0.2)
            attemp += 1
            if d(text=doc_number).exists():
                exists = True
                break
            exists = False
        
        if exists:
            data = trip_p.parse()
        else:
            logger.error(f"Не удалось прочитать данные. Поездка {doc_number} не открылась.")
            photo_path = None
            try:
                photo_path = os.path.join(get_main_path(), "storage", "error_screenshot.png")
                d.screenshot(photo_path)
            except Exception as screenshot_err:
                logger.error(f"Не удалось сделать скриншот: {screenshot_err}")
                
            send_telegram_alert(
                f"Не удалось прочитать данные поездки {doc_number}. Скорее всего, поездка не открылась. Пропускаем...",
                photo_path=photo_path
            )
            
            if photo_path and os.path.exists(photo_path):
                try:
                    os.remove(photo_path)
                except Exception:
                    pass
            continue
        trip_p.click_back()

        trips_data.append(data)
        db.insert_records(data)

    return trips_data
