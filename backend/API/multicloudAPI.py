from enum import Enum
from fastapi import FastAPI, Response, status
from pydantic_settings import BaseSettings
from API.Database import Database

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
database = Database(settings.provider, settings.database_url, settings.app_version, settings.region)

# Endpoint: GET("/health") - returns the health stats of the database 
#                            as defined in the api-contract.md.
@app.get("/health", status_code=200)
async def healthEndpoint(response: Response):

    if not(database.checkConnection()):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return database.getHealth()

# Endpoint: GET("/info") - returns the info stats of the database 
#                          as defined in the api-contract.md.
@app.get("/info", status_code=200)
async def infoEndpoint(response: Response):

    if not(database.checkConnection()):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    
    return database.getInfo()


# Endpoint: POST("/orders") - 
@app.post("/orders", status_code=201)
async def infoEndpoint(response: Response):

    if not(database.checkConnection()):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    
    return database.getInfo()