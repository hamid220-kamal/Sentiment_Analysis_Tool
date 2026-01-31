import logging
import sys
from .config import LOGS_DIR

def setup_logger(name: str = "SentimentTool") -> logging.Logger:
    """
    Sets up a logger with both file and console handlers.
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        # Create handlers with UTF-8 encoding for Windows compatibility
        c_handler = logging.StreamHandler(sys.stdout)
        f_handler = logging.FileHandler(LOGS_DIR / "app.log", encoding='utf-8')
        
        # Set UTF-8 encoding for console on Windows
        if sys.platform == 'win32':
            sys.stdout.reconfigure(encoding='utf-8')
        
        # Create formatters and add it to handlers
        c_format = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', datefmt='%H:%M:%S')
        f_format = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        c_handler.setFormatter(c_format)
        f_handler.setFormatter(f_format)
        
        # Add handlers to the logger
        logger.addHandler(c_handler)
        logger.addHandler(f_handler)

    return logger

logger = setup_logger()
