"""
Automation package for ModelScope AI

Components:
- SessionManager: Browser session management with persistent login
- ModelAdapters: ChatGPT, Gemini, Perplexity adapters
- ScanOrchestrator: Full scan workflow coordination
"""

from .session_manager import SessionManager, HumanBehavior, MODEL_CONFIGS
from .model_adapters import (
    ChatGPTAdapter,
    GeminiAdapter,
    PerplexityAdapter,
    get_adapter,
    ModelResponse
)
from .scan_orchestrator import ScanOrchestrator, ScanConfig, ScanProgress, ScanStatus

__all__ = [
    'SessionManager',
    'HumanBehavior',
    'MODEL_CONFIGS',
    'ChatGPTAdapter',
    'GeminiAdapter',
    'PerplexityAdapter',
    'get_adapter',
    'ModelResponse',
    'ScanOrchestrator',
    'ScanConfig',
    'ScanProgress',
    'ScanStatus'
]
