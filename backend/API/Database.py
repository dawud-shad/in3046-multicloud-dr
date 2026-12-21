import datetime

class Database:

    provider:str = ""
    status:str= ""
    db:bool= ""
    #timestamp:str
    region:str= ""
    version:str= ""
    uptime:float= ""
    database_url:str= ""

    def __init__(self, _provider:str, _database_url:str):

        if Database.database_url != None:
            self.constructor(_provider, _database_url)
        else:
            pass
        

    #Singleton
    def constructor(self, _provider:str, _database_url:str):
        Database.provider = _provider
        Database.database_url = _database_url


    def getHealth(self):

        healthData = {"status": "ok", 
                  "provider": Database.provider, 
                  "db": "connected", 
                  "timestamp": "2026-00-0000:00:00Z"}

        return healthData

    def checkConnection(self):
        pass


    def getInfo(self):

        infoData = {"status": "ok", 
                      "provider": Database.provider, 
                      "region": "eu-west-2", 
                      "db": "connected", 
                      "version": Database.version, 
                      "uptime_seconds": 3600, 
                      "timestamp": "2026-00-0000:00:00Z"}

        return infoData
    

