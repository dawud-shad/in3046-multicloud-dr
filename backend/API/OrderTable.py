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

    # Purpose - create a row entry in the orders table, 
    #           the validation checks are done here to protect any erroneous data insertion into the table.
    # @_item : String - the name of the item
    # @_quantity : Integer - the quantity of the item in the order
    # return - the successfully inserted row (json) or an error.
    def addOrder(self, _itemName: str, _quantity: int):

        print(_itemName)

        if not(_itemName == "" or len(_itemName) > 100 or _quantity <= 0):
            preparedQuery = """
                INSERT INTO orders(item, quantity, provider)
                VALUES (%s, %s, %s)
                RETURNING *
            """
            returnedValue = self.executeQuery(True, preparedQuery, _itemName, _quantity, self.provider)

        else:

            returnedValue = False

        if returnedValue != False:
            return self.formatOrdersToJsonContent(returnedValue)
        else:
            return {"queryExecutionError":"Not executed (problem inserting data)"}



    # Purpose - formats the retrieved rows from the orders table into json format for transfer
    # @result : List - the retrieved rows from the orders table
    # return - json formatted data
    def formatOrdersToJsonContent(self, result: list):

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

        if returnedValue != False:
            return self.formatOrdersToJsonContent(returnedValue)
        else:
            return {"queryExecutionStatus":"Not executed (problem retrieving data)"}
        

