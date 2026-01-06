"""
Structured Logger for ModelScope AI

Provides consistent logging across all backend services.
Replaces print() statements for production-ready observability.
"""

import logging
import sys

# Configure Logger
logger = logging.getLogger("modelscope")
logger.setLevel(logging.DEBUG)

# Console Handler
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)

# Formatter
formatter = logging.Formatter(
    fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
console_handler.setFormatter(formatter)

# Add Handler
if not logger.handlers:
    logger.addHandler(console_handler)
