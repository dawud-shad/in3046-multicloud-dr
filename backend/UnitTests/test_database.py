import pytest
import psycopg
import datetime
from API.Database import Database

# SetUp method to pass a fresh instance of the Database class to each test
@pytest.fixture
def database():
    _database = Database("aws", 
    "postgresql://dummy",
    "v1.1",
    "eu-west-2")

    return _database

# Test 1 : test the getHealth() method when the database is offline and unavailable.
#          -database connection failure mocked-
#          response tested.
def test_get_health_disconnected(database, mocker):

    #mock a failed database connection
    mock_connection_failed = mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError)

    database.executeQuery(True, "SELECT 1")

    assert database.getHealth() == {"status": "unhealthy", 
                  "provider": "aws", 
                  "db": "disconnected", 
                  "timestamp": str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))}

# Test 2 : test the getHealth() method when the database is connected and responding.
#          -database connection mocked-
#          response tested.
def test_get_health_connected(database, mocker):

    #mock a succesful database connection
    mock_connection_passed = mocker.patch("API.Database.psycopg.connect")
    mock_cursor = mock_connection_passed.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    mock_cursor.fetchall.return_value = [(1,)]

    database.executeQuery(True, "SELECT 1")
    
    assert database.getHealth() == {"status": "ok", 
                  "provider": "aws", 
                  "db": "connected", 
                  "timestamp": str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))}

    mock_cursor.execute.assert_called_once_with(
            "SELECT 1"
        )
    
# Test 3 : test the executeQuery() method when the database is offline and unavailable.
#          -database connection failure mocked-
#          response tested.
def test_execute_query_failed_connection(database, mocker):

    #mock a failed database connection
    mock_connection_failed = mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError)
    assert database.executeQuery(True, "SELECT 1") == False

# Test 4 : test the executeQuery() method when the database is connected and responding.
#          -database connection mocked-
#          response tested.
def test_execute_query_successful_connection(database, mocker):

    #mock a succesful database connection
    mock_connection_passed = mocker.patch("API.Database.psycopg.connect")
    mock_cursor = mock_connection_passed.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    mock_cursor.fetchall.return_value = [(1,)]

    assert database.executeQuery(True, "SELECT 1") == [(1,)]

    mock_cursor.execute.assert_called_once_with(
        "SELECT 1"
    )

# Test 5 : test the executeQuery() method when the query passed is erroneous.
#          -database connection mocked-
#          response tested.
def test_execute_query_faulty_query(database, mocker):

    #mock a succesful database connection
    mock_connection_passed = mocker.patch("API.Database.psycopg.connect")
    mock_cursor = mock_connection_passed.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value

    #return an error while executing the query
    mock_cursor.execute.side_effect = psycopg.Error

    assert database.executeQuery(True, "SELECT * FROM tbl") == False

    mock_cursor.execute.assert_called_once_with(
        "SELECT * FROM tbl"
    )

# Test 6 : test the getUptime() method behaviour when the database is connected and when it is offline.
#          -executeQuery() method mocked-
#          the value of the attribute checked (compared the before and after).
def test_get_uptime(database, mocker):

    #mock the executeQuery() method
    mock_executeQuery = mocker.patch("API.Database.Database.executeQuery")

    #Subtest 1: when uptime is retrieved from the database

    #return a dummy value in the same the actual query would
    mock_executeQuery.return_value = [(datetime.timedelta(seconds=100),)]

    initial_value = database.uptime
    database.getUptime()
    assert initial_value != database.uptime and database.uptime == 100

    #Subtest 2: when there is problem with the database
    #simulate a error in the retrieving of the uptime
    mock_executeQuery.return_value = False
    database.getUptime()
    assert database.uptime == 0

# Test 7 : test the checkConnection() method behaviour when the database is connected and responding
#          -executeQuery() method mocked-
#          response tested.
def test_check_connection_successful(database, mocker):

    #mock the executeQuery() method
    mock_executeQuery = mocker.patch("API.Database.Database.executeQuery")

    #return a dummy value in the same the actual query would
    mock_executeQuery.return_value = [(1,)]

    assert database.checkConnection()

# Test 8 : test the checkConnection() method behaviour when the database is offline and unavailable
#          -database connection failure mocked-
#          response tested.
def test_check_connection_failure(database, mocker):

    #mock a failed database connection
    mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError)
    
    assert not(database.checkConnection())

# Test 9 : test the getInfo() method behaviour when the database is connected and responding
#          -database connection mocked-
#          response tested.
def test_get_info_connected(database, mocker):

    #mock a succesful database connection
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

# Test 10 : test the getInfo() method behaviour when the database is offline and unavailable
#          -getUptime() method and database connection failure mocked-
#          response tested.
def test_get_info_disconnected(database, mocker):

    #mock the getUptime() method
    mocker.patch("API.Database.Database.getUptime")

    #mock a failed database connection
    mock_connection_failed = mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError)

    database.executeQuery(True, "SELECT 1")

    assert database.getInfo() == {
            "status": "unhealthy", 
            "provider": "aws", 
            "region": "eu-west-2", 
            "db": "disconnected", 
            "version": "v1.1", 
            "uptime_seconds": 0, 
            "timestamp": str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))
            }







