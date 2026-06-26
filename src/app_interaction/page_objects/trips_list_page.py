import time

from src.device_manager import DeviceManager

class TripsListPage:
    def __init__(self):
        self.device = DeviceManager.get_instance().get_device()
    
    def click_back(self):
        self.device(resourceId="by.erpbel.egais2:id/transport_document_toolbar_back").click()
        self._confirm_click_back()

    def _confirm_click_back(self):
        self.device(resourceId="android:id/button1").click()

    def swipe_up(self, fx=750, fy=1500, tx=750, ty=100, speed=0.2):
        self.device.swipe(fx, fy, tx, ty, speed)
    def swipe_down(self):
        self.device.swipe(750, 200, 750, 2000, 0.1)
    
    def swipe_end(self):
        self.device(scrollable=True).scroll.toEnd(max_swipes=10)

    def swipe_start(self):
        self.device(scrollable=True).scroll.toBeginning(max_swipes=10)

    def check_text_exists(self, text:str):
        if self.device(text = text).exists():
            return True
        return False

    def click_text(self, text:str, delay:float = 0.3, attemps:int = 50):
        time.sleep(delay)
        exists = False
        attemp = 0

        while attemp < attemps:
            attemp += 1
            if self.check_text_exists(text):
                time.sleep(0.1)
                exists = True
                break


        if exists:
            self.device(text = text).click()
        else:
            print(f'Запрашиваемый resourceId ({text}) не найден.')

    def check_scroll(self, res_name:str = "rv_list", attemps:int = 10):
        attemp = 0
        rv_exists = False

        while attemp < attemps:
            attemp += 1
            rv = self.device(resourceId=f"by.erpbel.egais2:id/{res_name}")
            if rv.exists:
                rv_exists = True
                break
        
        if rv_exists:
            rv_info = rv.info
            is_scrollable = rv_info.get("scrollable", False)
            if is_scrollable:
                return True
            return False
        else:
            print(f"RV Не найден. Попытки: {attemp}")


    def get_trips_nums(self) -> list[str]:
        
        trips_nums = []
        
        if self.check_scroll():
            self.swipe_end()
            elements = self.device(resourceId = "by.erpbel.egais2:id/tv_doc_number")
            last_number = elements[-1].get_text()
            self.swipe_start()
            
            while True:
                elements = self.device(resourceId = "by.erpbel.egais2:id/tv_doc_number")
                current_numbers = []
                for el in elements:
                    current_numbers.append(el.get_text())

                if last_number not in current_numbers:
                    for el in elements:
                        trips_nums.append(el.get_text())
                    self.swipe_up(ty=1000)
                else: 
                    for el in elements:
                        trips_nums.append(el.get_text())
                    break
            self.device(text='Закрыть').click()
            return list(set(trips_nums))
        else:
            elements = self.device(resourceId = "by.erpbel.egais2:id/tv_doc_number")
            for el in elements:
                trips_nums.append(el.get_text())
            self.device(text='Закрыть').click()
            return list(set(trips_nums))
