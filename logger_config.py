import logging
from config import log_dir
from logging.handlers import TimedRotatingFileHandler
from datetime import datetime
import os

os.makedirs(log_dir, exist_ok=True)


log_file = os.path.join(log_dir, f"login_{datetime.now().strftime('%Y-%m-%d')}.log")


handler = TimedRotatingFileHandler(
    filename=log_file,
    when='midnight',
    interval=1,
    backupCount=7,  
    encoding='utf-8'
)


formatter = logging.Formatter('[%(asctime)s] %(levelname)s - %(message)s')
handler.setFormatter(formatter)


logger = logging.getLogger("login_app")
logger.setLevel(logging.INFO)
logger.addHandler(handler)


console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)


def log_event(message, level="info"):
    if level == "info":
        logger.info(message)
    elif level == "warning":
        logger.warning(message)
    elif level == "error":
        logger.error(message)
    elif level == "debug":
        logger.debug(message)
    else:
        logger.info(message)