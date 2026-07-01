"""
Structured logging configuration for Universal Data Copilot
"""
import logging
import json
from datetime import datetime
from pathlib import Path

# Create logs directory
LOGS_DIR = Path(__file__).parent.parent.parent / "logs"
LOGS_DIR.mkdir(exist_ok=True)

class JSONFormatter(logging.Formatter):
    """Format logs as JSON for easy parsing"""
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        if hasattr(record, 'extra_data'):
            log_data.update(record.extra_data)
        return json.dumps(log_data)

# Query Logger
query_logger = logging.getLogger("queries")
query_handler = logging.FileHandler(LOGS_DIR / "queries.log")
query_handler.setFormatter(JSONFormatter())
query_logger.addHandler(query_handler)
query_logger.setLevel(logging.INFO)

# Token Logger
token_logger = logging.getLogger("tokens")
token_handler = logging.FileHandler(LOGS_DIR / "tokens.log")
token_handler.setFormatter(JSONFormatter())
token_logger.addHandler(token_handler)
token_logger.setLevel(logging.INFO)

# Telemetry Logger
telemetry_logger = logging.getLogger("telemetry")
telemetry_handler = logging.FileHandler(LOGS_DIR / "telemetry.log")
telemetry_handler.setFormatter(JSONFormatter())
telemetry_logger.addHandler(telemetry_handler)
telemetry_logger.setLevel(logging.INFO)

# Error Logger
error_logger = logging.getLogger("errors")
error_handler = logging.FileHandler(LOGS_DIR / "errors.log")
error_handler.setFormatter(JSONFormatter())
error_logger.addHandler(error_handler)
error_logger.setLevel(logging.ERROR)
