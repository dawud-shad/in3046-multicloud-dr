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
# return - the health of the database formatted as json
@app.get("/health", status_code=200)
async def healthEndpoint(response: Response):

    if not(database.checkConnection()):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return database.getHealth()

# Endpoint: GET("/info") - returns the info stats of the database 
#                          as defined in the api-contract.md.
# return - the info of the database formatted as json
@app.get("/info", status_code=200)
async def infoEndpoint(response: Response):

    if not(database.checkConnection()):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    
    return database.getInfo()


# Endpoint: POST("/orders") - inserts a new record in the orders table.
#                           Uses the item and quantity provided when making the request.
# return - the inserted row or json to provide information of the error encountered.
@app.post("/orders", status_code=201)
async def postOrderEndpoint(response: Response, order: Order):

    error = ""
    
    if not(database.checkConnection()):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        error = "Database offline"
    
    elif (order.item == "" or len(order.item) > 100 or order.quantity <= 0):
        response.status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
        error = "Item or quantity provided is invalid"
        
    else:

        return orderTable.addOrder(order.item, order.quantity)

    return {"queryExecutionError" : error}

# Endpoint: GET("/orders") - retreives the most recent 100 orders.
# return - the recent 100 orders formatted as json
@app.get("/orders", status_code=200)
async def getOrdersEndpoint(response: Response):

    if not(database.checkConnection()):
            response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
            return {"queryExecutionError" : "Database offline"}
    else:
        return orderTable.getOrders()
