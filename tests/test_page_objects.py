import unittest
import sys
from unittest.mock import patch, MagicMock

sys.modules['uiautomator2'] = MagicMock()
sys.modules['requests'] = MagicMock()
sys.modules['gspread'] = MagicMock()
sys.modules['oauth2client'] = MagicMock()
sys.modules['oauth2client.service_account'] = MagicMock()

from src.app_interaction.page_objects.main_page import MainPage
from src.app_interaction.page_objects.trip_page import TripPage
from src.app_interaction.page_objects.trips_list_page import TripsListPage

class TestPageObjects(unittest.TestCase):
    def setUp(self):
        self.mock_device = MagicMock()
        self.mock_dm = MagicMock()
        self.mock_dm.get_device.return_value = self.mock_device
        
        self.patcher = patch('src.device_manager.DeviceManager.get_instance', return_value=self.mock_dm)
        self.patcher.start()
        
    def tearDown(self):
        self.patcher.stop()
    
    def test_main_page_enter_truck(self):
        page = MainPage()
        
        mock_input = MagicMock()
        mock_dropdown = MagicMock()
        mock_doc = MagicMock()
        
        def device_call(*args, **kwargs):
            if kwargs.get('resourceId') == "by.erpbel.egais2:id/transport_number_edit":
                return mock_input
            elif kwargs.get('resourceId') == "by.erpbel.egais2:id/document_number":
                return mock_doc
            elif kwargs.get('text') == "AX 1920-7":
                return mock_dropdown
            return MagicMock()
            
        self.mock_device.side_effect = device_call
        
        page.enter_truck("AX 1920-7")
        
        mock_doc.set_text.assert_called_once_with("")
        mock_input.set_text.assert_called_with("AX 1920-7")
        self.assertEqual(mock_input.set_text.call_count, 2)
        mock_dropdown.click.assert_called_once()

    def test_main_page_enter_number_doc(self):
        page = MainPage()
        
        mock_input = MagicMock()
        mock_doc = MagicMock()
        
        def device_call(*args, **kwargs):
            if kwargs.get('resourceId') == "by.erpbel.egais2:id/transport_number_edit":
                return mock_input
            elif kwargs.get('resourceId') == "by.erpbel.egais2:id/document_number":
                return mock_doc
            return MagicMock()
            
        self.mock_device.side_effect = device_call
        
        page.enter_number_doc("123456")
        
        mock_input.set_text.assert_called_once_with("")
        mock_doc.set_text.assert_called_once_with("123456")

    def test_main_page_clicks(self):
        page = MainPage()
        
        mock_el = MagicMock()
        self.mock_device.return_value = mock_el
        
        page.click_search()
        self.mock_device.assert_called_with(resourceId="by.erpbel.egais2:id/search_document")
        mock_el.click.assert_called_once()
        
        page.click_close("Cancel")
        self.mock_device.assert_called_with(text="Cancel")
        
        page.click_text("Some text")
        self.mock_device.assert_called_with(text="Some text")
    
    def test_trip_page_helpers(self):
        page = TripPage()
        
        mock_el = MagicMock()
        mock_el.get_text.return_value = "value_text"
        self.mock_device.return_value = mock_el
        
        self.assertEqual(page.get_obj_text("some_id"), "value_text")
        self.mock_device.assert_called_with(resourceId="some_id")
        
        page.swipe_up()
        self.mock_device.swipe.assert_called_once_with(750, 1500, 750, 100, 0.2)
        
        page.click_back()
        self.mock_device.assert_any_call(resourceId="by.erpbel.egais2:id/transport_document_toolbar_back")
        self.mock_device.assert_any_call(resourceId="android:id/button1")

    def test_trip_page_parse_screen(self):
        page = TripPage()
        
        mock_el = MagicMock()
        mock_el.exists.return_value = True
        mock_el.get_text.return_value = "mock_val"
        
        self.mock_device.return_value = mock_el
        
        data = page.parse_screen()
        self.assertEqual(data["number_doc"], "mock_val")
        self.assertEqual(data["truck_number"], "mock_val")

    @patch('src.app_interaction.page_objects.trip_page.TripPage.parse_screen')
    @patch('src.app_interaction.page_objects.trip_page.TripPage.swipe_up')
    def test_trip_page_parse_flow(self, mock_swipe, mock_parse_screen):
        page = TripPage()
        
        mock_parse_screen.side_effect = [
            {"number_doc": "DOC123", "truck_number": "A", "sent_time": None},
            {"number_doc": "DOC123", "truck_number": None, "sent_time": "2026-06-23"}
        ]
        
        res = page.parse()
        
        self.assertEqual(res["number_doc"], "DOC123")
        self.assertEqual(res["truck_number"], "A")
        self.assertEqual(res["sent_time"], "2026-06-23")
        mock_swipe.assert_called_once()
    
    def test_trips_list_page_swipes(self):
        page = TripsListPage()
        
        page.swipe_up(1, 2, 3, 4, 0.5)
        self.mock_device.swipe.assert_any_call(1, 2, 3, 4, 0.5)
        
        page.swipe_down()
        self.mock_device.swipe.assert_any_call(750, 200, 750, 2000, 0.1)
        
        mock_scrollable = MagicMock()
        self.mock_device.return_value = mock_scrollable
        
        page.swipe_end()
        self.mock_device.assert_any_call(scrollable=True)
        mock_scrollable.scroll.toEnd.assert_called_once_with(max_swipes=10)
        
        page.swipe_start()
        mock_scrollable.scroll.toBeginning.assert_called_once_with(max_swipes=10)

    def test_trips_list_page_click_text(self):
        page = TripsListPage()
        
        mock_el = MagicMock()
        mock_el.exists.return_value = True
        self.mock_device.return_value = mock_el
        
        page.click_text("doc_123", delay=0.01, attemps=2)
        mock_el.click.assert_called_once()

    def test_trips_list_page_check_scroll_true(self):
        page = TripsListPage()
        
        mock_rv = MagicMock()
        mock_rv.exists = True
        mock_rv.info = {"scrollable": True}
        self.mock_device.return_value = mock_rv
        
        self.assertTrue(page.check_scroll(attemps=1))

    def test_trips_list_page_get_trips_nums_non_scrollable(self):
        page = TripsListPage()
        
        mock_rv = MagicMock()
        mock_rv.exists = True
        mock_rv.info = {"scrollable": False}
        
        mock_el1 = MagicMock()
        mock_el1.get_text.return_value = "NUM1"
        mock_el2 = MagicMock()
        mock_el2.get_text.return_value = "NUM2"
        mock_elements = MagicMock()
        mock_elements.__iter__.return_value = [mock_el1, mock_el2]
        
        self.mock_device.side_effect = [mock_rv, mock_elements, MagicMock()]
        
        nums = page.get_trips_nums()
        self.assertEqual(sorted(nums), ["NUM1", "NUM2"])

if __name__ == '__main__':
    unittest.main()
