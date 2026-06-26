import logging
import src.logger
from src.app_interaction.handlers.main_handler import main_handler
from src.app_interaction.initialization import init_app
from src.configs import read_trucks
from src.database import Database

logger = logging.getLogger("test")

def run_test():
    logger.info("Старт тестового запуска...")
    Database()
    init_app()
    trucks = read_trucks()
    if not trucks:
        trucks = ["AX 1920-7"]
    logger.info(f"Запуск обработки для машин: {trucks}")
    main_handler(trucks)
    logger.info("Тестовый запуск завершен.")

if __name__ == '__main__':
    run_test()
