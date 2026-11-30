"""Pytest customizations and fixtures for the quipucords tests."""

import pytest

from camayoc import api
from camayoc.config import settings
from camayoc.data_provider import DataProvider
from camayoc.data_provider import ScanContainer
from camayoc.tests.qpc.cli.utils import clear_all_entities
from camayoc.tests.qpc.cli.utils import clear_server_vault
from camayoc.tests.qpc.cli.utils import configure_server_vault
from camayoc.tests.qpc.cli.utils import setup_qpc


@pytest.fixture(scope="session")
def ensure_vault():
    """Ensure Discovery server has vault configured when Camayoc config has vault settings.

    Session-scoped and idempotent: safe to request from any fixture or test
    without worrying about ordering or double-configuration errors.
    """
    if settings.hashicorp_vault is None:
        yield False
        return

    setup_qpc()
    configure_server_vault()
    yield True


@pytest.fixture(scope="session")
def data_provider(ensure_vault):
    dp = DataProvider()

    yield dp

    if settings.camayoc.db_cleanup:
        dp.cleanup()


@pytest.fixture(scope="module")
def cleaning_data_provider(data_provider):
    data_provider.cleanup()
    clear_all_entities()
    return data_provider


@pytest.fixture(scope="session")
def scans(data_provider):
    scan_container = ScanContainer(data_provider)
    yield scan_container


@pytest.fixture
def temporarily_unconfigured_vault():
    """Temporarily remove server vault settings for negative testing, then restore them."""
    setup_qpc()
    clear_server_vault()
    yield
    if settings.hashicorp_vault is not None:
        setup_qpc()
        configure_server_vault()


@pytest.fixture()
def shared_client():
    """Yeild a single instance of api.Client() to a test.

    yeilds an api.Client() instance with the standard return code handler.

    .. warning::
       If you intend to change the return code handler, it would be best not to
       use the shared client to avoid possible problems when running tests in
       parallel.
    """
    client = api.Client()
    yield client
