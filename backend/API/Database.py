import datetime
import psycopg 

# Database class which will hold properties of the database and connect to it using 
# psycopg database adapter. 
# Class will only have one instance (Singleton)

class Database:

    # Database attributes required and provided by the class
    provider:str = ""
    status:str= "idle"
    db:bool= False
    region:str= ""
    version:str= ""
    uptime:int= 0
    database_url:str= ""

    # Constructor - creates an instance of the class if not yet created
    # @_provider : String - the name of the provider
    # @_database_url : String - the URL of the database to connect to
    # @_appVersion : String - the version of the app
    # @_region : String - the region that the server is located
    def __init__(self, _provider:str, _database_url:str, _appVersion:str, _region:str):

        # absence of URL
        if Database.database_url != None:
            self.singletonConstructor(_provider, _database_url, _appVersion, _region)
        else:
            pass
        

    # Purpose - updated the default values of the attributes with passed parameters
    # Parameters - same as the constructor
    def singletonConstructor(self, _provider:str, _database_url:str, _appVersion:str, _region:str):
        Database.provider = _provider
        Database.database_url = _database_url
        Database.region = _region
        Database.version = _appVersion
        

    # Purpose - return a prepared dictionary object to be returned in the response for
    #           GET("/health"). Provides the fields as required in the api-contract.md
    # return - the health data of the database as a dict
    def getHealth(self):

        healthData = {"status": Database.status, 
                  "provider": Database.provider, 
                  "db": "Connected" if Database.db else "Disconnected", 
                  "timestamp": str(datetime.datetime.now().date()) + " " + str(datetime.datetime.now().time())[:-3]}

        return healthData

    # Purpose - return a prepared dictionary object to be returned in the response for
    #           GET("/info"). Provides the fields as required in the api-contract.md.
    #           Retrieves the uptime of the database.
    # return - the info data of the database as a dict
    def getInfo(self):

        self.getUptime()

        infoData = {"status": Database.status, 
                      "provider": Database.provider, 
                      "region": Database.region, 
                      "db": "Connected" if Database.db else "Disconnected", 
                      "version": Database.version, 
                      "uptime_seconds": Database.uptime, 
                      "timestamp": str(datetime.datetime.now().date()) + " " + str(datetime.datetime.now().time())[:-3]}

        return infoData
    
    # Purpose - connect to the database and execute the parameterised queries passed as parameters.
    # @sqlQuery : String - the SQL query to be executed
    # @**parameters (optional) : dict - parameters to be passed to the query to replace placeholders
    # return - the query results or None if problems encounered           
    def executeQuery(self, sqlQuery, **parameters):
        try:
            with psycopg.connect(Database.database_url) as connection:
                with connection.cursor() as cursor:

                    Database.db = True
                    Database.status = "Ok"

                    if parameters != None:
                        cursor.execute(sqlQuery, parameters)
                    else:
                        cursor.execute(sqlQuery, {})
                
                    return cursor.fetchall()

        #if error connecting to the database                
        except psycopg.OperationalError:
            print("Error : failed connection to the database")
            Database.db = False
            Database.status = "Degraded"
            return None

        except psycopg.Error as e:
            print(f"Error : {e.diag.message_primary}")
            return None
        
        
    # Purpose - get the time since the database was started, prepares a SQL query and executes it using
    #           executeQuery. Updates the uptime static attribute.
    def getUptime(self):

        sqlQuery = """
                SELECT date_trunc(
                'second',
                current_timestamp - pg_postmaster_start_time()
                ) as uptime;
                """

        retreivedUptime = self.executeQuery(sqlQuery)

        if retreivedUptime != None:
            Database.uptime = int(retreivedUptime[0][0].total_seconds())
        else:
            Database.uptime = 0
        
 
    # Purpose - check if the database is connected and responsive. 
    #           Updates the db and status static attributes
    def checkConnection(self):
        return self.executeQuery("SELECT 1") == [(1,)]
            


            




    

