from API.Database import Database

class OrderTable(Database):

    def __init__(self, _database_url: str, _provider : str):

        self.database_url = _database_url
        self.provider = _provider

    # Purpose - create a row entry in the orders table.
    # return - boolean value showing the status of the query execution.
    def addOrder(self, _item: str, _quantity: int):

        preparedQuery = """
            INSERT INTO orders(item, quantity, provider)
            VALUES (%s, %s, %s)
            RETURNING *
        """

        returnedValue = self.executeQuery(True, preparedQuery, _item, _quantity, self.provider)

        return self.getOrderInsertedRow(returnedValue[0])

    def getOrderInsertedRow(self, result: tuple):

        return {"id": result[0], "item": result[1], 
                "quantity": result[2], "provider": result[3], 
                "created_at": result[4]}

