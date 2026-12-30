import datetime
import psycopg 

# Database class which will hold properties of the database and connect to it using 
# psycopg database adapter. 
# Class will only have one instance (Singleton)

class Database:

    # Database attributes required and provided by the class
    provider:str = ""
    status:str= "unhealthy"
    db:bool= False
    region:str= ""
    version:str= ""
    uptime:int= 0
    database_url:str= ""

    # Constructor - creates an instance of the class
    # @_provider : String - the name of the provider
    # @_database_url : String - the URL of the database to connect to
    # @_appVersion : String - the version of the app
    # @_region : String - the region that the server is located
    def __init__(self, _provider:str, _database_url:str, _appVersion:str, _region:str):

        self.provider = _provider
        self.database_url = _database_url
        self.region = _region
        self.version = _appVersion
        

    # Purpose - return a prepared dictionary object to be returned in the response for
    #           GET("/health"). Provides the fields as required in the api-contract.md
    # return - the health data of the database as a dict
    def getHealth(self):

        healthData = {"status": self.status, 
                  "provider": self.provider, 
                  "db": "connected" if self.db else "disconnected", 
                  "timestamp": str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))}

        return healthData

    # Purpose - return a prepared dictionary object to be returned in the response for
    #           GET("/info"). Provides the fields as required in the api-contract.md.
    #           Retrieves the uptime of the database.
    # return - the info data of the database as a dict
    def getInfo(self):

        self.getUptime()

        infoData = {"status": self.status, 
                      "provider": self.provider, 
                      "region": self.region, 
                      "db": "connected" if self.db else "disconnected", 
                      "version": self.version, 
                      "uptime_seconds": self.uptime, 
                      "timestamp": str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))}

        return infoData
    
    # Purpose - connect to the database and execute the parameterised queries passed as parameters.
    # @sqlQuery : String - the SQL query to be executed
    # @**parameters (optional) : dict - parameters to be passed to the query to replace placeholders
    # return - the query results or None if problems encounered           
    def executeQuery(self, returnExpected, sqlQuery, *parameters):
        try:
            with psycopg.connect(self.database_url) as connection:
                with connection.cursor() as cursor:

                    self.db = True
                    self.status = "ok"

                    if len(parameters) != 0:
                        cursor.execute(sqlQuery, parameters, prepare=True)

                    else:
                        cursor.execute(sqlQuery)

                    connection.commit()

                    if returnExpected:
                        return cursor.fetchall()
                    else:
                        return True

        #if error connecting to the database                
        except psycopg.OperationalError:
            print("Error : failed connection to the database")
            self.db = False
            self.status = "unhealthy"
            return False

        except psycopg.Error as e:
            print(f"Error : {e.diag.message_primary}")
            return False
        
        
    # Purpose - get the time since the database was started, prepares a SQL query and executes it using
    #           executeQuery. Updates the uptime static attribute.
    def getUptime(self):

        sqlQuery = """
                SELECT date_trunc(
                'second',
                current_timestamp - pg_postmaster_start_time()
                ) as uptime;
                """

        retreivedUptime = self.executeQuery(True, sqlQuery)

        if retreivedUptime != False:
            self.uptime = int(retreivedUptime[0][0].total_seconds())
        else:
            self.uptime = 0
        
 
    # Purpose - check if the database is connected and responsive. 
    #           Updates the db and status static attributes
    def checkConnection(self):
        return self.executeQuery(True, "SELECT 1") == [(1,)]

    # # Purpose - create a row entry in the orders table.
    # # return - boolean value showing the status of the query execution.
    # def addOrder(self, _item: str, _quantity: int):

    #     preparedQuery = """
    #         INSERT INTO orders(item, quantity, provider)
    #         VALUES (%s, %s, %s)
    #     """

    #     return self.executeQuery(False, preparedQuery, _item, _quantity, self.provider)
        


            




    

