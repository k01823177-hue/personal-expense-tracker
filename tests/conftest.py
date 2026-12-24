import os
import sys
import tempfile
import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
os.environ["EXPENSES_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

from backend.database import get_connection_sync, init_db_sync

init_db_sync()


@pytest.fixture
def db_path():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    init_db_sync(path)
    yield path
    os.unlink(path)


@pytest.fixture
def conn(db_path):
    connection = get_connection_sync(db_path)
    yield connection
    connection.close()
