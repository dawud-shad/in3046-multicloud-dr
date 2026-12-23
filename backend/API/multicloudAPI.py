from enum import Enum
from fastapi import FastAPI
from pydantic_settings import BaseSettings
import Database

# FastAPI object
app = FastAPI()

#Enum class to validate the provider name enviromental variable input
class Providers(str, Enum):
    AWS = "aws"
    GCP = "gcp"

# BaseSettings subclass that will be used for the collection 
# and storing of passed enviromental variables
class Settings(BaseSettings):
    # Enviromental variables as defined in the api-contract.md.
    provider:Providers
    port:int
    database_url:str
    app_version:str
    region:str

# Settings object
settings = Settings()

# Database object
database = Database.Database(settings.provider, settings.database_url, settings.app_version, settings.region)

# Endpoint: GET("/health") - returns the health stats of the database 
#                            as defined in the api-contract.md.
@app.get("/health")
def healthEndpoint():
    database.checkConnection()
    return database.getHealth()

# Endpoint: GET("/info") - returns the info stats of the database 
#                          as defined in the api-contract.md.
@app.get("/info")
def infoEndpoint():
    database.checkConnection()
    return database.getInfo()