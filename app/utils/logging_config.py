"""
Centralized Logging Configuration
Provides structured logging across all services with rotation and formatting
"""
import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path


class LoggerConfig:
    """Centralized logging configuration for the application"""
    
    _initialized = False
    _loggers = {}
    
    @classmethod
    def setup(cls, log_dir: str = "logs", log_level: str = "INFO"):
        """
        Setup centralized logging for the application
        
        Args:
            log_dir: Directory to store log files
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        if cls._initialized:
            return
        
        # Create logs directory
        log_path = Path(log_dir)
        log_path.mkdir(exist_ok=True)
        
        # Define log files
        app_log = log_path / "app.log"
        error_log = log_path / "errors.log"
        security_log = log_path / "security.log"
        
        # Configure log format
        detailed_format = logging.Formatter(
            fmt='%(asctime)s | %(name)s | %(levelname)s | %(funcName)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        simple_format = logging.Formatter(
            fmt='%(asctime)s | %(levelname)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Root logger configuration
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, log_level.upper()))
        
        # Clear any existing handlers
        root_logger.handlers.clear()
        
        # Console handler (INFO and above)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(simple_format)
        root_logger.addHandler(console_handler)
        
        # App log handler (all levels, rotating)
        app_handler = logging.handlers.RotatingFileHandler(
            app_log,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        app_handler.setLevel(logging.DEBUG)
        app_handler.setFormatter(detailed_format)
        root_logger.addHandler(app_handler)
        
        # Error log handler (ERROR and above only)
        error_handler = logging.handlers.RotatingFileHandler(
            error_log,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(detailed_format)
        root_logger.addHandler(error_handler)
        
        cls._initialized = True
        
        # Log initialization
        logging.info("="*80)
        logging.info("Logging system initialized")
        logging.info(f"Log directory: {log_path.absolute()}")
        logging.info(f"Log level: {log_level.upper()}")
        logging.info("="*80)
    
    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        """
        Get a logger instance for a specific module
        
        Args:
            name: Logger name (typically __name__)
        
        Returns:
            Configured logger instance
        """
        if not cls._initialized:
            cls.setup()
        
        if name not in cls._loggers:
            cls._loggers[name] = logging.getLogger(name)
        
        return cls._loggers[name]
    
    @classmethod
    def log_security_event(cls, event_type: str, details: dict):
        """
        Log security-related events
        
        Args:
            event_type: Type of security event
            details: Event details dictionary
        """
        logger = cls.get_logger("security")
        logger.warning(f"SECURITY EVENT: {event_type} | Details: {details}")
    
    @classmethod
    def log_error_with_context(cls, logger: logging.Logger, error: Exception, context: dict):
        """
        Log an error with additional context
        
        Args:
            logger: Logger instance
            error: Exception that occurred
            context: Additional context dictionary
        """
        logger.error(
            f"Error: {str(error)} | Type: {type(error).__name__} | Context: {context}",
            exc_info=True
        )


# Initialize logging on module import
LoggerConfig.setup()
