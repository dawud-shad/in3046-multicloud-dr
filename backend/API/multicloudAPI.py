from fastapi import FastAPI
from pydantic_settings import BaseSettings
from Database import Database

app = FastAPI()

class Settings(BaseSettings):
    provider:str
    port:int
    database_url:str
    app_version:str


settings = Settings()

database = Database(settings.provider, settings.database_url)

@app.get("/health")
def healthEndpoint():
    return database.getHealth()

@app.get("/info")
def infoEndpoint():
    return database.getInfo()