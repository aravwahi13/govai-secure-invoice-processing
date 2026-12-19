from agents.gateway.mock import MockProvider
from shared.config import get_settings


def get_provider():
    # Real-provider adapters can be introduced without changing callers.
    return MockProvider()
