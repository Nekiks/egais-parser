import logging
from apscheduler.schedulers.blocking import BlockingScheduler
from datetime import datetime

import src.logger
from src.app_interaction.handlers.main_handler import main_handler
from src.configs import read_trucks
from src.app_interaction.initialization import init_app
from src.database import Database

logger = logging.getLogger("main")

def start_handle():
    logger.info("Запуск процесса сбора данных...")
    init_app()
    trucks_list = read_trucks()
    logger.info(f"Считан список машин: {trucks_list}")
    main_handler(trucks_list)
    logger.info("Процесс сбора данных успешно завершен.")

scheduler = BlockingScheduler()
scheduler.add_job(start_handle, 'cron', hour=18, minute=31) 
scheduler.start()