import pytest
import datetime
import psycopg
from pydantic import ValidationError
from fastapi.testclient import TestClient
from API.multicloudAPI import app, settings, database, Settings 

client = TestClient(app)

# SetUp method to pass all the environmental variables before a test
@pytest.fixture
def enviromental_variable(monkeypatch):
    monkeypatch.setenv("PROVIDER", "gcp")
    monkeypatch.setenv("PORT", "8000")
    monkeypatch.setenv("DATABASE_URL", "postgresql://")
    monkeypatch.setenv("APP_VERSION", "git SHA")
    monkeypatch.setenv("REGION", "eu-west-2")

# Test 1 : test to check if Settings class correctly captures 
#          the passed enviromental variables
def test_settings_class(enviromental_variable):

    settings2= Settings(_env_file = None)

    assert settings2.provider == "gcp"
    assert settings2.port == 8000
    assert settings2.database_url == "postgresql://"
    assert settings2.app_version == "git SHA"
    assert settings2.region == "eu-west-2"

# Test 2 : test to check that missing enviromental variables 
#          raise errors
def test_settings_class_missing_variables(enviromental_variable, monkeypatch):

    #Subtest 1 : test that every variable if missing, raises an error
    variables = {"PROVIDER": "gcp", "PORT": "8000", "DATABASE_URL": "postgresql://",
                 "APP_VERSION": "git SHA", "REGION": "eu-west-2"}

    for i in variables:

        monkeypatch.delenv(i)

        with pytest.raises(ValidationError) as error_info:
            Settings(_env_file= None)
        
        assert i.lower() in str(error_info.value)

        monkeypatch.setenv(i, variables[i])

    #Subtest 2 : test that if more than one variable is missing, error is raised
    monkeypatch.delenv("PORT")
    monkeypatch.delenv("DATABASE_URL")
    monkeypatch.delenv("REGION")

    with pytest.raises(ValidationError) as error_info:
        Settings(_env_file= None)

    assert "PORT".lower() in str(error_info.value)     
    assert "DATABASE_URL".lower() in str(error_info.value)
    assert "REGION".lower() in str(error_info.value)


# Test 3 : test to check the validation of the Port variable        
def test_settings_invalid_port(enviromental_variable, monkeypatch):

    monkeypatch.delenv("PORT")
    monkeypatch.setenv("PORT", "INVALID PORT")

    with pytest.raises(ValidationError) as error_info:
        Settings(_env_file= None)

    assert "PORT".lower() in str(error_info.value)    

# Test 4 : test to check the validation of the Provider variable 
#          anything apart from 'aws' and 'gcp' are not allowed   
def test_settings_invalid_provider(enviromental_variable,monkeypatch):

    #Subtest 1 : test that 'aws' is allowed
    monkeypatch.delenv("PROVIDER")
    monkeypatch.setenv("PROVIDER", "aws")

    settings2= Settings(_env_file = None)
    
    assert settings2.provider == "aws"

    #Subtest 1 : test that anything apart from 'aws' and 'gcp' are not allowed
    monkeypatch.delenv("PROVIDER")
    monkeypatch.setenv("PROVIDER", "azure")

    with pytest.raises(ValidationError) as error_info:
            Settings(_env_file= None)
    
    assert "PROVIDER".lower() in str(error_info.value)


# Test 5 : test the behaviour of the get('/health') when the database is connected and responding
#          -database connection mocked-
#          response and status code tested.
def test_health_endpoint_connected(mocker):
    mock_connection_passed = mocker.patch("API.Database.psycopg.connect")
    mock_cursor = mock_connection_passed.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    mock_cursor.fetchall.return_value = [(1,)]

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", 
                  "provider": settings.provider, 
                  "db": "connected", 
                  "timestamp": str(datetime.datetime.
                                   now(datetime.timezone.utc).
                                   isoformat(timespec="seconds").
                                   replace("+00:00", "Z"))}

    mock_cursor.execute.assert_called_once_with(
        "SELECT 1"
    )
    
# Test 6 : test the behaviour of the get('/health') when the database is disconnected and unavailable
#          -database connection failure mocked-
#          response and status code tested.
def test_health_endpoint_disconnected(mocker):
    mock_connection_passed = mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"status": "unhealthy", 
                  "provider": settings.provider, 
                  "db": "disconnected", 
                  "timestamp": str(datetime.datetime.
                                   now(datetime.timezone.utc).
                                   isoformat(timespec="seconds").
                                   replace("+00:00", "Z"))}
    
# Test 7 : test the behaviour of the get('/info') when the database is connected and responding
#          -database connection and getUptime method mocked-
#          response and status code tested.
def test_info_endpoint_connected(mocker):
    mock_connection_passed = mocker.patch("API.Database.psycopg.connect")
    mock_cursor = mock_connection_passed.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    mock_cursor.fetchall.return_value = [(1,)]

    mock_uptime = mocker.patch("API.Database.Database.getUptime")

    response = client.get("/info")

    assert response.status_code == 200
    assert response.json() == { "status": "ok", 
            "provider": settings.provider, 
            "region": settings.region, 
            "db": "connected", 
            "version": settings.app_version, 
            "uptime_seconds": 0, 
            "timestamp": str(datetime.datetime.
                             now(datetime.timezone.utc).
                             isoformat(timespec="seconds").
                             replace("+00:00", "Z"))}

    mock_cursor.execute.assert_called_once_with(
        "SELECT 1"
    )

# Test 8 : test the behaviour of the get('/info') when the database is disconnected and unavailable
#          -database connection failure and getUptime method mocked-
#          response and status code tested.
def test_info_endpoint_disconnected(mocker):
    mock_connection_failed = mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError)
    mock_uptime = mocker.patch("API.Database.Database.getUptime")

    response = client.get("/info")

    assert response.status_code == 503
    assert response.json() == { "status": "unhealthy", 
            "provider": settings.provider, 
            "region": settings.region, 
            "db": "disconnected", 
            "version": settings.app_version, 
            "uptime_seconds": 0, 
            "timestamp": str(datetime.datetime.
                            now(datetime.timezone.utc).
                            isoformat(timespec="seconds").
                            replace("+00:00", "Z"))}

# Test 9 : test the behaviour of the post('/info') endpoint under faulty values
#          -checkConnection() method mocked-
#          response and status code tested.
def test_post_order_endpoint_faulty_values(mocker):

    # mock checkConnection() method
    mock_connection_passed = mocker.patch("API.Database.Database.checkConnection")
    mock_connection_passed.return_value = True

    # faulty quantity
    response = client.post("/orders", json={"item":"sampleItem1", "quantity":0})

    response1 = client.post("/orders", json={"item":"sampleItem1", "quantity":-1})

    # faulty item name
    response2 = client.post("/orders", json={"item":"", "quantity":2})

    response3 = client.post("/orders", json={"item":"s"*101, "quantity":2})

    assert response.status_code == 422
    assert response.json() == {"queryExecutionError" : "Item or quantity provided is invalid"}
    assert response1.status_code == 422
    assert response1.json() == {"queryExecutionError" : "Item or quantity provided is invalid"}
    assert response2.status_code == 422
    assert response2.json() == {"queryExecutionError" : "Item or quantity provided is invalid"}
    assert response3.status_code == 422
    assert response3.json() == {"queryExecutionError" : "Item or quantity provided is invalid"}

# Test 10 : test the behaviour of the post('/info') when the database is disconnected and unavailable
#          -database connection failure mocked-
#          response and status code tested.
def test_post_order_endpoint_disconnected(mocker):

    # mock offline database
    mock_connection_failed = mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError)

    response = client.post("/orders", json={"item":"sampleItem1", "quantity":20})

    assert response.status_code == 503
    assert response.json() == {"queryExecutionError" : "Database offline"}

# Test 11 : test the behaviour of the post('/info') when the database is connected and responding
#          -executeQuery() and checkConnection() mocked-
#          response and status code tested.
def test_post_order_endpoint_connected(mocker):

    mock_connection_passed = mocker.patch("API.Database.Database.checkConnection")
    mock_connection_passed.return_value = True

    # mock executeQuery method
    mock_executeQuery = mocker.patch("API.Database.Database.executeQuery")

    mock_executeQuery.return_value = [(145, "sampleItem1", 
                                    20, database.provider, 
                                    str(datetime.datetime.
                                    now(datetime.timezone.utc).
                                    isoformat(timespec="seconds").
                                    replace("+00:00", "Z")))]
    
    response = client.post("/orders", json={"item":"sampleItem1", "quantity":20})

    assert response.status_code == 201
    assert response.json() == {"id": 145, "item": "sampleItem1", 
                    "quantity": 20, "provider": database.provider, 
                    "created_at": str(datetime.datetime.
                             now(datetime.timezone.utc).
                             isoformat(timespec="seconds").
                             replace("+00:00", "Z"))}


# Test 12 : test the behaviour of the get('/info') when the database is disconnected and unavailable
#          -database connection failure mocked-
#          response and status code tested.
def test_get_orders_endpoint_disconnected(mocker):

    # mock offline database
    mock_connection_failed = mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError)

    response = client.get("/orders")

    assert response.status_code == 503
    assert response.json() == {"queryExecutionError" : "Database offline"}

# Test 13 : test the behaviour of the get('/info') when the database is connected and responding
#          -executeQuery() and checkConnection() mocked-
#          response and status code tested.
def test_get_orders_endpoint_connected(mocker):

    # multiple rows to mock the 100 rows that will be actually retrieved from the database
    result = [(142, "sampleItem1", 20, "aws", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))),
                (143, "sampleItem2", 4, "aws", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))),
                (144, "sampleItem3", 46, "gcp", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))),
                (145, "sampleItem4", 12, "aws", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")))]

    # mock checkConnection method
    mock_connection_passed = mocker.patch("API.Database.Database.checkConnection")
    mock_connection_passed.return_value = True

    # mock executeQuery method
    mock_executeQuery = mocker.patch("API.Database.Database.executeQuery")

    mock_executeQuery.return_value = result

    response = client.get("/orders")

    assert response.status_code == 200
    assert response.json() == [
                                {"id": result[0][0], "item": result[0][1], 
                                "quantity": result[0][2], "provider": result[0][3], 
                                "created_at": result[0][4]},

                                {"id": result[1][0], "item": result[1][1], 
                                "quantity": result[1][2], "provider": result[1][3], 
                                "created_at": result[1][4]},

                                {"id": result[2][0], "item": result[2][1], 
                                "quantity": result[2][2], "provider": result[2][3], 
                                "created_at": result[2][4]},

                                {"id": result[3][0], "item": result[3][1], 
                                "quantity": result[3][2], "provider": result[3][3], 
                                "created_at": result[3][4]}
                            ]
    
