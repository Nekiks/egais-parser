import unittest
import sys
import sqlite3
from unittest.mock import patch, MagicMock

sys.modules['uiautomator2'] = MagicMock()
sys.modules['gspread'] = MagicMock()
sys.modules['oauth2client'] = MagicMock()
sys.modules['oauth2client.service_account'] = MagicMock()

from src.database import Database

class TestDatabase(unittest.TestCase):
    def setUp(self):
        Database._instance = None
        self.db = Database(":memory:")

    def tearDown(self):
        self.db.connection.close()

    def test_create_table(self):
        columns = {
            "id": "INTEGER PRIMARY KEY",
            "name": "TEXT",
            "value": "REAL"
        }
        self.db.create_table(columns, "test_table")
        
        self.db.cursor.execute("PRAGMA table_info(test_table)")
        cols = self.db.cursor.fetchall()
        self.assertEqual(len(cols), 3)
        self.assertEqual(cols[0][1], "id")
        self.assertEqual(cols[0][2], "INTEGER")
        self.assertEqual(cols[1][1], "name")
        self.assertEqual(cols[2][1], "value")

    def test_insert_records(self):
        columns = {"id": "INTEGER PRIMARY KEY", "name": "TEXT"}
        self.db.create_table(columns, "test_table")
        
        row_id = self.db.insert_records({"id": 1, "name": "Alice"}, "test_table")
        self.assertEqual(row_id, 1)
        
        self.db.cursor.execute("SELECT * FROM test_table")
        rows = self.db.cursor.fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0], (1, "Alice"))

    def test_sort_table_by_date_and_truck(self):
        columns = {
            "date_doc": "TEXT",
            "truck_number": "TEXT"
        }
        self.db.create_table(columns, "trips")
        
        self.db.insert_records({"date_doc": "2026-06-25", "truck_number": "B"}, "trips")
        self.db.insert_records({"date_doc": "2026-06-23", "truck_number": "A"}, "trips")
        self.db.insert_records({"date_doc": "2026-06-25", "truck_number": "A"}, "trips")
        self.db.insert_records({"date_doc": None, "truck_number": "C"}, "trips")
        
        success = self.db.sort_table_by_date_and_truck("trips")
        self.assertTrue(success)
        
        self.db.cursor.execute("SELECT date_doc, truck_number FROM trips")
        rows = self.db.cursor.fetchall()
        
        expected = [
            ("2026-06-23", "A"),
            ("2026-06-25", "A"),
            ("2026-06-25", "B"),
            (None, "C")
        ]
        self.assertEqual(rows, expected)

    def test_copy_trips_and_needed_trips(self):
        columns = {
            "contract_buyer": "TEXT",
            "truck_number": "TEXT"
        }
        self.db.create_table(columns, "trips")
        self.db.insert_records({"contract_buyer": "Company 000000000 Example", "truck_number": "A"}, "trips")
        self.db.insert_records({"contract_buyer": "Other buyer", "truck_number": "B"}, "trips")

        self.db.copy_needed_trips({"000000000": "company_trips"})

        self.db.cursor.execute("SELECT contract_buyer FROM company_trips")
        rows = self.db.cursor.fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], "Company 000000000 Example")

    def test_get_tables_and_sort_all(self):
        columns = {"date_doc": "TEXT", "truck_number": "TEXT"}
        self.db.create_table(columns, "trips")
        self.db.create_table(columns, "other_trips")
        
        tables = self.db.get_tables()
        self.assertIn("trips", tables)
        self.assertIn("other_trips", tables)
        
        self.db.sort_all()

    @patch('src.database.get_main_path', return_value='/dummy')
    @patch('src.database.gspread')
    @patch('src.database.ServiceAccountCredentials')
    def test_export_to_google_sheets(self, mock_service_account, mock_gspread, mock_path):
        mock_creds = MagicMock()
        mock_service_account.from_json_keyfile_name.return_value = mock_creds
        
        mock_gc = MagicMock()
        mock_gspread.authorize.return_value = mock_gc
        
        mock_spreadsheet = MagicMock()
        mock_gc.open.return_value = mock_spreadsheet
        
        mock_worksheet = MagicMock()
        mock_spreadsheet.worksheet.return_value = mock_worksheet
        mock_worksheet.row_values.return_value = ["date_doc", "truck_number"]
        mock_worksheet.get_all_values.return_value = ["headers", "row1"]
        
        columns = {"date_doc": "TEXT", "truck_number": "TEXT"}
        self.db.create_table(columns, "trips")
        self.db.insert_records({"date_doc": "2026-06-23", "truck_number": "A"}, "trips")
        
        self.db.export_to_google_sheets(table_name="trips", spreadsheet_name="TestSheet", worksheet_name="TestWorksheet")
        
        mock_service_account.from_json_keyfile_name.assert_called_once_with(
            '/dummy/configs/google_credentials.json',
            [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
        )
        mock_gspread.authorize.assert_called_once_with(mock_creds)
        mock_gc.open.assert_called_once_with("TestSheet")
        mock_spreadsheet.worksheet.assert_called_once_with("TestWorksheet")
        mock_worksheet.delete_rows.assert_called_once_with(2, 2)
        mock_worksheet.update_cells.assert_called_once()

if __name__ == '__main__':
    unittest.main()
