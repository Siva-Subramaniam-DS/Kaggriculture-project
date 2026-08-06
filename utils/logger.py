import logging
import sys

class AgentLogger:
    """
    Centralized logging utility for the Kaggriculture agent.
    Provides structured logging with configurable log levels.
    """
    _logger = None

    @classmethod
    def get_logger(cls, name: str = "KaggricultureAgent", level: int = logging.INFO) -> logging.Logger:
        if cls._logger is None:
            logger = logging.getLogger(name)
            logger.setLevel(level)
            
            # Avoid duplicate handlers
            if not logger.handlers:
                handler = logging.StreamHandler(sys.stdout)
                formatter = logging.Formatter(
                    "[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
                    datefmt="%H:%M:%S"
                )
                handler.setFormatter(formatter)
                logger.addHandler(handler)
            
            cls._logger = logger
        return cls._logger

    @classmethod
    def debug(cls, msg: str):
        cls.get_logger().debug(msg)

    @classmethod
    def info(cls, msg: str):
        cls.get_logger().info(msg)

    @classmethod
    def warning(cls, msg: str):
        cls.get_logger().warning(msg)

    @classmethod
    def error(cls, msg: str):
        cls.get_logger().error(msg)
