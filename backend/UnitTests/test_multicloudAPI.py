import pytest
import datetime
import psycopg
from pydantic import ValidationError
from fastapi.testclient import TestClient
from API.multicloudAPI import app, settings, Settings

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


# Test 5 : test the behaviour of the get('/health') when the database is connected and running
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
    
# Test 6 : test the behaviour of the get('/health') when the database is disconnected and unavailable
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
    
# Test 7 : test the behaviour of the get('/info') when the database is connected and running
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

# Test 8 : test the behaviour of the get('/info') when the database is disconnected and unavailable
#          response and status code tested.
def test_info_endpoint_disconnected(mocker):
    mock_connection_passed = mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError)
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


