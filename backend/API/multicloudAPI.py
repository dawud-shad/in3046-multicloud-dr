from enum import Enum
from fastapi import FastAPI, Response, status
from pydantic_settings import BaseSettings
from pydantic import BaseModel
from API.Database import Database
from API.OrderTable import OrderTable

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


class Order(BaseModel):
    item: str
    quantity: int

# Settings object
settings = Settings()

# Database object
database = Database(settings.provider.value, settings.database_url, settings.app_version, settings.region)

# OrderTable object to manage the orders table
orderTable = OrderTable(settings.database_url, settings.provider.value)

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
async def postOrderEndpoint(response: Response, order: Order):

    if not(database.checkConnection()):
            response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    
    elif (order.item == "" or len(order.item) > 100 or order.quantity <= 0):
        response.status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
        
    else:
        return orderTable.addOrder(order.item, order.quantity)

    return 