import logging, os
from datetime import datetime

os.makedirs("logs", exist_ok=True)
log_file = "logs/sentinelmind.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(log_file),
    ]
)
logger = logging.getLogger("sentinelmind")
