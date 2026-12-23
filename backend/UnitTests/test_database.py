import pytest
import psycopg
import datetime
from API.Database import Database

@pytest.fixture
def database():
    _database = Database("aws", 
    "postgresql://dummy",
    "v1.1",
    "eu-west-2")

    return _database

def test_get_health_disconnected(database):
    assert database.getHealth() == {"status": "unhealthy", 
                  "provider": "aws", 
                  "db": "disconnected", 
                  "timestamp": str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))}

def test_get_health_connected(database, mocker):

    mock_connection_passed = mocker.patch("API.Database.psycopg.connect")
    mock_cursor = mock_connection_passed.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    mock_cursor.fetchall.return_value = [(1,)]

    database.executeQuery("SELECT 1")
    
    assert database.getHealth() == {"status": "ok", 
                  "provider": "aws", 
                  "db": "connected", 
                  "timestamp": str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))}

    mock_cursor.execute.assert_called_once_with(
            "SELECT 1", {}
        )

def test_execute_query_failed_connection(database, mocker):

    mock_connection_failed = mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError("Error : failed to connect to the database"))
    assert database.executeQuery("SELECT 1") == None

def test_execute_query_passed_connection(database, mocker):

    mock_connection_passed = mocker.patch("API.Database.psycopg.connect")
    mock_cursor = mock_connection_passed.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    mock_cursor.fetchall.return_value = [(1,)]

    assert database.executeQuery("SELECT 1") == [(1,)]

    mock_cursor.execute.assert_called_once_with(
        "SELECT 1", {}
    )

def test_execute_query_faulty_query(database, mocker):

    mock_connection_passed = mocker.patch("API.Database.psycopg.connect")
    mock_cursor = mock_connection_passed.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    mock_cursor.execute.side_effect = psycopg.Error

    assert database.executeQuery("SELECT * FROM tbl") == None

    mock_cursor.execute.assert_called_once_with(
        "SELECT * FROM tbl", {}
    )

def test_get_uptime(database, mocker):

    mock_executeQuery = mocker.patch("API.Database.Database.executeQuery")

    mock_executeQuery.return_value = [(datetime.timedelta(seconds=100),)]

    initial_value = database.uptime
    database.getUptime()
    assert initial_value != database.uptime and database.uptime == 100

    mock_executeQuery.return_value = None
    database.getUptime()
    assert database.uptime == 0

def test_check_connection(database, mocker):

    mock_executeQuery = mocker.patch("API.Database.Database.executeQuery")

    mock_executeQuery.return_value = [(1,)]

    assert database.checkConnection()

def test_check_connection_failure(database, mocker):

    mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError)
    
    assert not(database.checkConnection())

def test_get_info_connected(database, mocker):

    # mocker.patch("API.Database.Database.getUptime")
    mock_connection_passed = mocker.patch("API.Database.psycopg.connect")
    mock_cursor = mock_connection_passed.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    mock_cursor.fetchall.return_value = [(datetime.timedelta(seconds=20),)]

    assert database.getInfo() == {
        "status": "ok", 
        "provider": "aws", 
        "region": "eu-west-2", 
        "db": "connected", 
        "version": "v1.1", 
        "uptime_seconds": 20, 
        "timestamp": str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))
        }

def test_get_info_disconnected(database, mocker):

    mocker.patch("API.Database.Database.getUptime")

    assert database.getInfo() == {
            "status": "unhealthy", 
            "provider": "aws", 
            "region": "eu-west-2", 
            "db": "disconnected", 
            "version": "v1.1", 
            "uptime_seconds": 0, 
            "timestamp": str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))
            }







