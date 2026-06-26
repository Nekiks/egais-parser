import unittest
import sys
from unittest.mock import patch, MagicMock

sys.modules['uiautomator2'] = MagicMock()
sys.modules['requests'] = MagicMock()

from src.device_manager import DeviceManager
import src.device_manager

class TestDeviceManager(unittest.TestCase):
    def setUp(self):
        DeviceManager._instance = None
        src.device_manager.d = MagicMock()

    @patch('src.device_manager.send_telegram_alert')
    def test_get_instance(self, mock_alert):
        dm = DeviceManager.get_instance()
        self.assertIsNotNone(dm)
        
        dm2 = DeviceManager.get_instance()
        self.assertIs(dm, dm2)

    def test_check_internet_ping_success(self):
        mock_shell_result = MagicMock()
        mock_shell_result.exit_code = 0
        src.device_manager.d.shell.return_value = mock_shell_result
        
        dm = DeviceManager()
        self.assertTrue(dm.check_internet())
        src.device_manager.d.shell.assert_called_once_with("ping -c 1 8.8.8.8")

    def test_check_internet_curl_success(self):
        ping_res = MagicMock()
        ping_res.exit_code = 1
        
        curl_res = MagicMock()
        curl_res.output = "200"
        
        src.device_manager.d.shell.side_effect = [ping_res, curl_res]
        
        dm = DeviceManager()
        self.assertTrue(dm.check_internet())
        self.assertEqual(src.device_manager.d.shell.call_count, 2)

    def test_check_internet_failure(self):
        ping_res = MagicMock()
        ping_res.exit_code = 1
        
        curl_res = MagicMock()
        curl_res.output = "404"
        
        src.device_manager.d.shell.side_effect = [ping_res, curl_res]
        
        dm = DeviceManager()
        self.assertFalse(dm.check_internet())

    @patch('src.device_manager.send_telegram_alert')
    @patch('src.device_manager.u2.connect')
    def test_connect_success_with_internet(self, mock_connect, mock_alert):
        mock_shell_result = MagicMock()
        mock_shell_result.exit_code = 0
        src.device_manager.d.shell.return_value = mock_shell_result

        mock_device = MagicMock()
        mock_connect.return_value = mock_device

        dm = DeviceManager()
        device = dm.connect("serial123")
        
        self.assertEqual(device, mock_device)
        mock_connect.assert_called_once_with("serial123")
        mock_alert.assert_not_called()

    @patch('src.device_manager.send_telegram_alert')
    @patch('src.device_manager.u2.connect')
    def test_connect_success_no_internet(self, mock_connect, mock_alert):
        ping_res = MagicMock()
        ping_res.exit_code = 1
        curl_res = MagicMock()
        curl_res.output = "500"
        src.device_manager.d.shell.side_effect = [ping_res, curl_res]

        mock_device = MagicMock()
        mock_connect.return_value = mock_device

        dm = DeviceManager()
        device = dm.connect("serial123")
        
        self.assertEqual(device, mock_device)
        mock_alert.assert_called_once_with("На устройстве отсутствует интернет.")

    @patch('src.device_manager.send_telegram_alert')
    @patch('src.device_manager.u2.connect', side_effect=Exception("ADB error"))
    def test_connect_failure(self, mock_connect, mock_alert):
        dm = DeviceManager()
        with self.assertRaises(ConnectionError):
            dm.connect("serial123")
            
        mock_alert.assert_called_once()
        self.assertIn("ADB error", mock_alert.call_args[0][0])

if __name__ == '__main__':
    unittest.main()
