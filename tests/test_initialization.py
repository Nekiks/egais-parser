import unittest
import sys
from unittest.mock import patch, MagicMock

sys.modules['uiautomator2'] = MagicMock()
sys.modules['requests'] = MagicMock()
sys.modules['gspread'] = MagicMock()
sys.modules['oauth2client'] = MagicMock()
sys.modules['oauth2client.service_account'] = MagicMock()

from src.app_interaction.initialization import _open_app, _login_account, _select_action, init_app

class TestInitialization(unittest.TestCase):
    def setUp(self):
        self.mock_device = MagicMock()
        
        self.patcher = patch('src.device_manager.DeviceManager.get_instance')
        self.mock_dm_instance = MagicMock()
        self.mock_dm_instance.get_device.return_value = self.mock_device
        self.mock_get_instance = self.patcher.start()
        self.mock_get_instance.return_value = self.mock_dm_instance

    def tearDown(self):
        self.patcher.stop()

    def test_open_app_not_running(self):
        self.mock_device.app_current.return_value = {'package': 'some.other.package'}
        
        res = _open_app("my.package")
        
        self.assertTrue(res)
        self.mock_device.app_stop.assert_called_once_with("my.package")
        self.mock_device.app_start.assert_called_once_with("my.package")

    def test_open_app_running_but_invalid_state(self):
        self.mock_device.app_current.return_value = {'package': 'my.package'}
        self.mock_device.return_value.exists.return_value = False
        
        res = _open_app("my.package")
        
        self.assertTrue(res)
        self.mock_device.app_stop.assert_called_once_with("my.package")
        self.mock_device.app_start.assert_called_once_with("my.package")

    def test_open_app_already_open_correctly(self):
        self.mock_device.app_current.return_value = {'package': 'my.package'}
        
        mock_selector = MagicMock()
        mock_selector.exists.return_value = True
        self.mock_device.return_value = mock_selector
        
        res = _open_app("my.package")
        
        self.assertIsNone(res)
        self.mock_device.app_stop.assert_not_called()
        self.mock_device.app_start.assert_not_called()

    def test_login_account_success(self):
        mock_pw_selector = MagicMock()
        mock_pw_selector.exists.return_value = True
        self.mock_device.return_value = mock_pw_selector
        
        res = _login_account("user", "pass", attemps=2)
        
        self.assertTrue(res)
        self.mock_device.assert_any_call(resourceId="by.erpbel.egais2:id/login")
        self.mock_device.assert_any_call(resourceId="by.erpbel.egais2:id/password")
        self.mock_device.assert_any_call(resourceId="by.erpbel.egais2:id/sign_in_button")

    def test_login_account_timeout(self):
        mock_pw_selector = MagicMock()
        mock_pw_selector.exists.return_value = False
        self.mock_device.return_value = mock_pw_selector
        
        res = _login_account("user", "pass", attemps=2)
        
        self.assertFalse(res)

    def test_select_action_success(self):
        mock_card = MagicMock()
        mock_card.exists.return_value = True
        self.mock_device.return_value = mock_card
        
        res = _select_action(attemps=2)
        
        self.assertTrue(res)
        mock_card.click.assert_called_once()

    def test_select_action_timeout(self):
        mock_card = MagicMock()
        mock_card.exists.return_value = False
        self.mock_device.return_value = mock_card
        
        res = _select_action(attemps=2)
        
        self.assertFalse(res)

    @patch('src.app_interaction.initialization._open_app')
    @patch('src.app_interaction.initialization._login_account')
    @patch('src.app_interaction.initialization._select_action')
    def test_init_app_full_flow(self, mock_select, mock_login, mock_open):
        mock_open.return_value = True
        mock_login.return_value = True
        
        init_app()
        
        mock_open.assert_called_once()
        mock_login.assert_called_once()
        mock_select.assert_called_once()

if __name__ == '__main__':
    unittest.main()
