from src.device_manager import DeviceManager

class MainPage:
    def __init__(self):
        self.device = DeviceManager.get_instance().get_device()
    
    def _input_truck_number(self, number:str) -> None:
        self.device(resourceId="by.erpbel.egais2:id/transport_number_edit").set_text(number)

    def _select_truck_from_dropdown(self, number:str) -> None:
        self.device(text=number).click()

    def enter_number_doc(self, number:str) -> None:
        self._input_truck_number("")
        self.device(resourceId="by.erpbel.egais2:id/document_number").set_text(number)

    
    def enter_truck(self, truck_number:str):
        self.enter_number_doc("")
        self._input_truck_number(truck_number)
        self._select_truck_from_dropdown(truck_number)

    def click_search(self) -> None:
        self.device(resourceId="by.erpbel.egais2:id/search_document").click()

    def click_close(self, text_button:str = "Закрыть") -> None:
        self.device(text=text_button).click()
        
    def click_text(self, text:str) -> None:
        self.device(text=text).click()