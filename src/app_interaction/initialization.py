import time

from src.device_manager import DeviceManager

def _open_app(package_name :str = "by.erpbel.egais2") -> bool:
    d = DeviceManager.get_instance().get_device()

    

    if d.app_current()['package'] != package_name:
        try:
            d.app_stop(package_name)
        except Exception as e:
            print(f'Произошла ошибка при закрытии приложения {package_name}: {e}')
        try:
            d.app_start(package_name)
            return True
        except Exception as e:
            print(f"Произошла ошибка при открытии приложения {package_name}: {e}")
            return False
    elif d.app_current()['package'] == package_name and not d(resourceId = "by.erpbel.egais2:id/transport_number_edit").exists():
        try:
            d.app_stop(package_name)
        except Exception as e:
            print(f'Произошла ошибка при закрытии приложения {package_name}: {e}')
        try:
            d.app_start(package_name)
            return True
        except Exception as e:
            print(f"Произошла ошибка при открытии приложения {package_name}: {e}")
            return False
    else:
        return None

def _login_account(login:str = "", password:str = "", attemps:int = 40) -> bool:
    d = DeviceManager.get_instance().get_device()

    succesfull_open = False
    attemp = 0

    while attemp < attemps:
        time.sleep(0.2)
        attemp += 1
        if d(resourceId = "by.erpbel.egais2:id/password").exists():
            succesfull_open = True
            break
        succesfull_open = False
    
    if succesfull_open:
        d(resourceId = "by.erpbel.egais2:id/login").set_text(login)
        d(resourceId = "by.erpbel.egais2:id/password").set_text(password)
        time.sleep(0.1)
        d(resourceId = "by.erpbel.egais2:id/sign_in_button").click()
        return True
    else: 
        print(f'Приложение не открылось, или не найден by.erpbel.egais2:id/password. Попытки: {attemp}')
        return False

def _select_action(attemps:int = 40):
    d = DeviceManager.get_instance().get_device()

    succesfull_open = False
    attemp = 0

    while attemp < attemps:
        time.sleep(0.5)
        attemp += 1
        if d(resourceId = "by.erpbel.egais2:id/transport_control_card").exists():
            succesfull_open = True
            break
        succesfull_open = False

    if succesfull_open:
        d(resourceId = "by.erpbel.egais2:id/transport_control_card").click()
        return True
    else: 
        print(f'Вход в аккаунт не удался. Попытки {attemp}')
        return False

def init_app():
    from src.configs import read_settings
    settings = read_settings()
    app_config = settings.get("app", {})
    package_name = app_config.get("package_name", "by.erpbel.egais2")
    login = app_config.get("login", "")
    password = app_config.get("password", "")

    if _open_app(package_name):
        if _login_account(login, password):
            _select_action()
    elif _open_app(package_name) is None:
        return