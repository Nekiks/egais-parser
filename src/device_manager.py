from src.notifications import send_telegram_alert
import uiautomator2 as u2

d = u2.connect()


class DeviceManager():
    _instance = None
    def __init__(self):
        if DeviceManager._instance is not None:
            raise Exception('Используйте get_instance()')
        self.device = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
            cls._instance.connect()
        return cls._instance

    def check_internet(self):
        ping_result = d.shell("ping -c 1 8.8.8.8").exit_code
        if ping_result == 0:
            return True
        
        try:
            curl_code = d.shell("curl -s -o /dev/null -w '%{http_code}' https://ya.ru --connect-timeout 5").output
            return curl_code == "200"
        except:
            return False

    def connect(self, serial=None) -> u2.Device:
        try:
            self.device = u2.connect(serial)

            if not self.check_internet():
                send_telegram_alert("На устройстве отсутствует интернет.")

            return self.device
        except Exception as e:
            send_telegram_alert(f'[CRITICAL] Произошла ошибка при подключении к устройству: {str(e)}')
            raise ConnectionError(f'Произошла ошибка при подключении: {str(e)}')
        
    
    def get_device(self):
        if self.device is None:
            self.connect()
        return self.device
    