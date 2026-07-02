"""
Console-only logging configuration for Universal Data Copilot
"""
import logging
import sys

class ConsoleFormatter(logging.Formatter):
    """Format logs for console output (human-readable)"""
    def format(self, record):
        return f"[{record.levelname}] {record.name}: {record.getMessage()}"

# Console handler (shared for all loggers)
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(ConsoleFormatter())

# Query Logger
query_logger = logging.getLogger("queries")
query_logger.addHandler(console_handler)
query_logger.setLevel(logging.INFO)
query_logger.propagate = False

# Token Logger
token_logger = logging.getLogger("tokens")
token_logger.addHandler(console_handler)
token_logger.setLevel(logging.INFO)
token_logger.propagate = False

# Telemetry Logger
telemetry_logger = logging.getLogger("telemetry")
telemetry_logger.addHandler(console_handler)
telemetry_logger.setLevel(logging.INFO)
telemetry_logger.propagate = False

# Error Logger
error_logger = logging.getLogger("errors")
error_logger.addHandler(console_handler)
error_logger.setLevel(logging.ERROR)
error_logger.propagate = False
