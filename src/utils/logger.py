"""
Logging utility for Dialpad migration project.

This module provides structured logging with file and console output,
formatted for easy debugging and monitoring.
"""

import os
import sys
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

def setup_logger(
    name: str = "dialpad_migration",
    level: str = "INFO",
    log_file: Optional[str] = None,
    console: bool = True
) -> logging.Logger:
    """Setup a logger with file and console handlers.
    
    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file (optional)
        console: Whether to output to console
        
    Returns:
        Configured logger instance
    """
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    if console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(simple_formatter)
        logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        # Ensure log directory exists
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(detailed_formatter)
        logger.addHandler(file_handler)
    
    return logger

def get_logger(name: str = "dialpad_migration") -> logging.Logger:
    """Get a logger instance.
    
    Args:
        name: Logger name
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)

def log_api_call(logger: logging.Logger, method: str, endpoint: str, 
                status_code: int, response_time: float, **kwargs):
    """Log API call details.
    
    Args:
        logger: Logger instance
        method: HTTP method
        endpoint: API endpoint
        status_code: HTTP status code
        response_time: Response time in seconds
        **kwargs: Additional logging data
    """
    extra_data = " ".join([f"{k}={v}" for k, v in kwargs.items()])
    
    if status_code >= 400:
        logger.warning(
            f"API {method} {endpoint} - Status: {status_code} "
            f"({response_time:.3f}s) {extra_data}"
        )
    else:
        logger.info(
            f"API {method} {endpoint} - Status: {status_code} "
            f"({response_time:.3f}s) {extra_data}"
        )

def log_migration_progress(logger: logging.Logger, current: int, total: int, 
                          entity_type: str, **kwargs):
    """Log migration progress.
    
    Args:
        logger: Logger instance
        current: Current item number
        total: Total items to process
        entity_type: Type of entity being migrated
        **kwargs: Additional logging data
    """
    percentage = (current / total) * 100 if total > 0 else 0
    extra_data = " ".join([f"{k}={v}" for k, v in kwargs.items()])
    
    logger.info(
        f"Migration Progress: {current}/{total} {entity_type} "
        f"({percentage:.1f}%) {extra_data}"
    )

def log_error_with_context(logger: logging.Logger, error: Exception, 
                          context: str, **kwargs):
    """Log error with context information.
    
    Args:
        logger: Logger instance
        error: Exception that occurred
        context: Context where error occurred
        **kwargs: Additional context data
    """
    extra_data = " ".join([f"{k}={v}" for k, v in kwargs.items()])
    
    logger.error(
        f"Error in {context}: {type(error).__name__}: {str(error)} {extra_data}",
        exc_info=True
    )

def create_audit_log(logger: logging.Logger, action: str, details: dict):
    """Create an audit log entry.
    
    Args:
        logger: Logger instance
        action: Action being performed
        details: Details about the action
    """
    logger.info(f"AUDIT: {action} - {details}")

# Default logger setup
default_logger = setup_logger(
    name="dialpad_migration",
    level=os.getenv("LOG_LEVEL", "INFO"),
    log_file=os.getenv("LOG_FILE", "data/logs/dialpad_migration.log"),
    console=True
)
