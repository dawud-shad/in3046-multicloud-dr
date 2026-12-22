import pytest
from API import Database

@pytest.fixture
def database():
    return Database("aws", 
    "postgresql://neondb_owner:c-3.eu-west-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require",
    "v1.1",
    "eu-west-2")

def test_get_health():
    pass


