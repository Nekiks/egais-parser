import unittest
import os
import tempfile
import shutil
import sys
from unittest.mock import patch, MagicMock

sys.modules['requests'] = MagicMock()
sys.modules['uiautomator2'] = MagicMock()

from src.configs import read_trucks

class TestConfigs(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
        
    @patch('src.configs.send_telegram_alert')
    def test_read_trucks_success(self, mock_alert):
        trucks_file = os.path.join(self.temp_dir, 'trucks.txt')
        with open(trucks_file, 'w', encoding='utf-8') as f:
            f.write("AX 3000-7\n\n  AX 1920-7  \nAM 1499-6\n")
            
        trucks = read_trucks(filename=trucks_file)
        
        self.assertEqual(trucks, ["AX 3000-7", "AX 1920-7", "AM 1499-6"])
        mock_alert.assert_not_called()
        
    @patch('src.configs.send_telegram_alert')
    def test_read_trucks_file_not_found(self, mock_alert):
        non_existent = os.path.join(self.temp_dir, 'does_not_exist.txt')
        
        trucks = read_trucks(filename=non_existent)
        
        self.assertEqual(trucks, [])
        mock_alert.assert_called_once()
        self.assertIn("файл не существует", mock_alert.call_args[0][0])
        
    @patch('src.configs.send_telegram_alert')
    @patch('builtins.open', side_effect=PermissionError("Permission denied"))
    def test_read_trucks_other_exception(self, mock_open, mock_alert):
        trucks = read_trucks(filename="dummy_path.txt")
        
        self.assertEqual(trucks, [])
        mock_alert.assert_called_once()
        self.assertIn("Permission denied", mock_alert.call_args[0][0])

if __name__ == '__main__':
    unittest.main()
