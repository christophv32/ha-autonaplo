import pytest
@pytest.fixture(autouse=True)
def _engedely(enable_custom_integrations):
    yield
