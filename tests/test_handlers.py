import unittest
import sys
from unittest.mock import patch, MagicMock, call

sys.modules['uiautomator2'] = MagicMock()
sys.modules['requests'] = MagicMock()
sys.modules['gspread'] = MagicMock()
sys.modules['oauth2client'] = MagicMock()
sys.modules['oauth2client.service_account'] = MagicMock()

from src.app_interaction.handlers.truck import check_trips_exists, handle_truck_trips
from src.app_interaction.handlers.main_handler import main_handler

class TestHandlers(unittest.TestCase):
    def setUp(self):
        self.mock_device = MagicMock()
        self.mock_dm = MagicMock()
        self.mock_dm.get_device.return_value = self.mock_device
        
        self.dm_patcher = patch('src.device_manager.DeviceManager.get_instance', return_value=self.mock_dm)
        self.dm_patcher.start()

    def tearDown(self):
        self.dm_patcher.stop()
    
    def test_check_trips_exists_true(self):
        mock_el = MagicMock()
        mock_el.exists.return_value = True
        self.mock_device.return_value = mock_el
        
        self.assertTrue(check_trips_exists(attemps=2, delay_attemps=0.01))

    def test_check_trips_exists_false(self):
        mock_el = MagicMock()
        mock_el.exists.return_value = False
        self.mock_device.return_value = mock_el
        
        self.assertFalse(check_trips_exists(attemps=2, delay_attemps=0.01))
    
    @patch('src.app_interaction.handlers.truck.check_trips_exists', return_value=False)
    @patch('src.app_interaction.handlers.truck.MainPage')
    def test_handle_truck_trips_no_trips(self, mock_main_page_cls, mock_check_exists):
        mock_main_page = MagicMock()
        mock_main_page_cls.return_value = mock_main_page
        
        res = handle_truck_trips("AX 1920-7")
        self.assertIsNone(res)
        
        mock_main_page.enter_truck.assert_called_once_with("AX 1920-7")
        mock_main_page.click_search.assert_called_once()
        mock_check_exists.assert_called_once()

    @patch('src.app_interaction.handlers.truck.check_trips_exists', return_value=True)
    @patch('src.app_interaction.handlers.truck.MainPage')
    @patch('src.app_interaction.handlers.truck.TripsListPage')
    @patch('src.app_interaction.handlers.truck.TripPage')
    @patch('src.app_interaction.handlers.truck.Database')
    def test_handle_truck_trips_success(self, mock_db_cls, mock_trip_page_cls, mock_list_page_cls, mock_main_page_cls, mock_check_exists):
        mock_main_page = MagicMock()
        mock_main_page_cls.return_value = mock_main_page
        
        mock_list_page = MagicMock()
        mock_list_page.get_trips_nums.return_value = ["DOC_123"]
        mock_list_page_cls.return_value = mock_list_page
        
        mock_trip_page = MagicMock()
        mock_trip_page.parse.return_value = {"number_doc": "DOC_123", "truck_number": "AX 1920-7"}
        mock_trip_page_cls.return_value = mock_trip_page
        
        mock_db = MagicMock()
        mock_db_cls.return_value = mock_db
        
        mock_text_el = MagicMock()
        mock_text_el.exists.return_value = True
        self.mock_device.return_value = mock_text_el
        
        res = handle_truck_trips("AX 1920-7", attemps=2)
        
        self.assertEqual(res, [{"number_doc": "DOC_123", "truck_number": "AX 1920-7"}])
        mock_main_page.enter_number_doc.assert_called_once_with("DOC_123")
        mock_main_page.click_search.assert_called_with()
        mock_trip_page.parse.assert_called_once()
        mock_trip_page.click_back.assert_called_once()
        mock_db.insert_records.assert_called_once_with({"number_doc": "DOC_123", "truck_number": "AX 1920-7"})
    
    @patch('src.app_interaction.handlers.main_handler.read_settings')
    @patch('src.app_interaction.handlers.main_handler.Database')
    @patch('src.app_interaction.handlers.main_handler.handle_truck_trips')
    def test_main_handler_success(self, mock_handle_trips, mock_db_cls, mock_read_settings):
        mock_db = MagicMock()
        mock_db_cls.return_value = mock_db
        
        mock_read_settings.return_value = {
            "companies": [
                {"search_string": "111", "table_name": "table_1", "spreadsheet_name": "Sheet_1"},
                {"search_string": "222", "table_name": "table_2", "spreadsheet_name": "Sheet_2"}
            ]
        }
        
        main_handler(["TRUCK_1", "TRUCK_2"])
        
        mock_handle_trips.assert_has_calls([call("TRUCK_1"), call("TRUCK_2")])
        
        mock_db.copy_needed_trips.assert_called_once_with([
            {"search_string": "111", "table_name": "table_1", "spreadsheet_name": "Sheet_1"},
            {"search_string": "222", "table_name": "table_2", "spreadsheet_name": "Sheet_2"}
        ])
        mock_db.sort_all.assert_called_once()
        
        self.assertEqual(mock_db.export_to_google_sheets.call_count, 3)

    @patch('src.app_interaction.handlers.main_handler.read_settings')
    @patch('src.app_interaction.handlers.main_handler.Database')
    @patch('src.app_interaction.handlers.main_handler.handle_truck_trips')
    @patch('src.app_interaction.handlers.main_handler.send_telegram_alert')
    def test_main_handler_exception_handling(self, mock_alert, mock_handle_trips, mock_db_cls, mock_read_settings):
        mock_db = MagicMock()
        mock_db_cls.return_value = mock_db
        
        mock_read_settings.return_value = {
            "companies": [
                {"search_string": "111", "table_name": "table_1", "spreadsheet_name": "Sheet_1"}
            ]
        }
        
        mock_handle_trips.side_effect = [Exception("Failed to load"), None]
        
        main_handler(["TRUCK_FAIL", "TRUCK_OK"])
        
        mock_alert.assert_called_once()
        self.assertIn("Failed to load", mock_alert.call_args[0][0])
        
        self.assertEqual(mock_handle_trips.call_count, 2)
        
        mock_db.copy_needed_trips.assert_called_once_with([
            {"search_string": "111", "table_name": "table_1", "spreadsheet_name": "Sheet_1"}
        ])

if __name__ == '__main__':
    unittest.main()
