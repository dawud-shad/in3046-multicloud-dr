from API.Database import Database

# OrderTable class to act as the gateway to the orders table in the database.
# Inherits Database class (uses the executeQuery method)
class OrderTable(Database):

    # Constructor - creates an instance of the class
    # @_database_url : String - the URL of the database to connect to
    # @_provider : String - the name of the provider
    def __init__(self, _database_url: str, _provider : str):

        self.database_url = _database_url
        self.provider = _provider

    # Purpose - create a row entry in the orders table.
    # @_item : String - the name of the item
    # @_quantity : Integer - the quantity of the item in the order
    # return - boolean value showing the status of the query execution.
    def addOrder(self, _itemName: str, _quantity: int):

        preparedQuery = """
            INSERT INTO orders(item, quantity, provider)
            VALUES (%s, %s, %s)
            RETURNING *
        """

        returnedValue = self.executeQuery(True, preparedQuery, _itemName, _quantity, self.provider)

        if returnedValue[0] != False:
            return self.formatOrdersToJson(returnedValue)
        else:
            return {"queryExecutionError":"Not executed (problem inserting data)"}


    # Purpose - formats the retreived rows from the orders table into json format for transfer
    # @result : Tuple - the retreived rows from the orders table
    # return - json formatted data
    def formatOrdersToJson(self, result: tuple):

        if (len(result) > 1):

            jsonContentResult = []

            for i in result:

                jsonContentResult.append({"id": i[0], "item": i[1], 
                "quantity": i[2], "provider": i[3], 
                "created_at": i[4]})

            return jsonContentResult

        else:

            return {"id": result[0][0], "item": result[0][1], 
                    "quantity": result[0][2], "provider": result[0][3], 
                    "created_at": result[0][4]}


    # Purpose - retrieves 100 orders from the orders table that are most recent in descending order of orderId
    # return - json formatted data representing the 100 orders
    def getOrders(self):

        preparedQuery = """
                    SELECT * FROM orders
                    ORDER BY "orderId" DESC
                    LIMIT 100;
                """

        returnedValue = self.executeQuery(True, preparedQuery)

        if returnedValue[0] != False:
            return self.formatOrdersToJson(returnedValue)
        else:
            return {"queryExecutionStatus":"Not executed (problem retrieving data)"}
        

