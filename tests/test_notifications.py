import unittest
import sys
import json
from unittest.mock import patch, MagicMock, mock_open

sys.modules['requests'] = MagicMock()
sys.modules['uiautomator2'] = MagicMock()

from src.notifications import read_notification_config, send_telegram_alert

class TestNotifications(unittest.TestCase):

    @patch('src.notifications.get_main_path', return_value='/dummy/path')
    def test_read_notification_config_success(self, mock_path):
        mock_json_content = '{"bot_token": "12345:abc", "chat_id": "987654"}'
        with patch('builtins.open', mock_open(read_data=mock_json_content)):
            config = read_notification_config()
            self.assertEqual(config, {"bot_token": "12345:abc", "chat_id": "987654"})

    @patch('src.notifications.requests.post')
    def test_send_telegram_alert_custom_string_chat(self, mock_post):
        send_telegram_alert("Hello Test", bot_token="my_token", chats_id="my_chat")
        
        mock_post.assert_called_once_with(
            "https://api.telegram.org/botmy_token/sendMessage",
            json={"chat_id": "my_chat", "text": "Hello Test"}
        )

    @patch('src.notifications.requests.post')
    def test_send_telegram_alert_custom_list_chats(self, mock_post):
        send_telegram_alert("Hello Test", bot_token="my_token", chats_id=["chat1", "chat2"])
        
        self.assertEqual(mock_post.call_count, 2)
        mock_post.assert_any_call(
            "https://api.telegram.org/botmy_token/sendMessage",
            json={"chat_id": "chat1", "text": "Hello Test"}
        )
        mock_post.assert_any_call(
            "https://api.telegram.org/botmy_token/sendMessage",
            json={"chat_id": "chat2", "text": "Hello Test"}
        )

    @patch('src.notifications.read_notification_config', return_value={"bot_token": "token_from_file", "chat_id": "chat_from_file"})
    @patch('src.notifications.requests.post')
    def test_send_telegram_alert_load_config(self, mock_post, mock_read_config):
        send_telegram_alert("Hello Test Default")
        
        mock_read_config.assert_called_once()
        mock_post.assert_called_once_with(
            "https://api.telegram.org/bottoken_from_file/sendMessage",
            json={"chat_id": "chat_from_file", "text": "Hello Test Default"}
        )

    @patch('src.notifications.requests.post', side_effect=Exception("Connection error"))
    def test_send_telegram_alert_exception_handling(self, mock_post):
        send_telegram_alert("Hello Test Error", bot_token="my_token", chats_id="my_chat")
        mock_post.assert_called_once()

if __name__ == '__main__':
    unittest.main()
