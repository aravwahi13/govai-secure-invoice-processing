import pytest
from shared.config import get_settings
@pytest.fixture(autouse=True)
def clear_settings():
    get_settings.cache_clear(); yield; get_settings.cache_clear()
