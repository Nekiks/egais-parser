import time

from src.device_manager import DeviceManager

class TripPage:
    def __init__(self):
        self.device = DeviceManager.get_instance().get_device()

    def get_obj_text(self, obj:str):
        return self.device(resourceId=obj).get_text()
    
    def swipe_up(self):
        self.device.swipe(750, 1500, 750, 100, 0.2)

    def parse_screen(self):
        targets = {
        "number_doc" : None, # Номер
        "date_doc" : None, # Дата
        "sent_time" : None, # Отправка на сервер
        "number_machine" : "truck_number", # Номер машины
        "label_wood_truck" : "truck_label", # Бирка машины
        "trailer_number" : None, # Номер прицепа
        "trailer_label" : None, # Бирка прицепа
        "drive_name" : "driver_name", # Водитель 
        "storage_leave_name" : "loading_point", # Пункт погрузки
        "geo_location" : None, # Координаты
        "organization_shipper" : None, # Грузоотправитель
        # "employee_name" : None, # Отпуск произвел
        "discharge_place" : "unloading_point", # Пункт разгрузки
        "contract_type" : None, # Вид
        "contract_number" : None, # Номер
        "contract_date" : None, # Дата
        "contract_seller" : None, # Продавец
        "contract_buyer" : None, # Покупатель
        "contract_volume" : None, # Отпущенный объем
        "contract_max_volume" : None, # Допустимый объем
        "contract_sum" : None, # Сумма
        "doc_wood_vol" : "wood_volume"
        }

        result_dict = {}

        for el in targets:
            if targets[el] is None:
                if self.device(resourceId = f"by.erpbel.egais2:id/{el}").exists():
                    text = self.get_obj_text(f"by.erpbel.egais2:id/{el}")
                    result_dict[el] = text
                else:
                    result_dict[el] = None
            else:
                if self.device(resourceId = f"by.erpbel.egais2:id/{el}").exists():
                    text = self.get_obj_text(f"by.erpbel.egais2:id/{el}")
                    result_dict[targets[el]] = text
                else:
                    result_dict[targets[el]] = None
        return result_dict

    def parse(self):
        first_dict = self.parse_screen()
        if first_dict["number_doc"] is None:
            first_dict = self.parse_screen()
            time.sleep(1)
        self.swipe_up()
        second_dict = self.parse_screen()
        for el in second_dict:
            if second_dict[el] is None and first_dict[el] is not None:
                second_dict[el] = first_dict[el]
        
        return second_dict
    
    def click_back(self):
        self.device(resourceId="by.erpbel.egais2:id/transport_document_toolbar_back").click()
        self._confirm_click_back()

    def _confirm_click_back(self):
        self.device(resourceId="android:id/button1").click()