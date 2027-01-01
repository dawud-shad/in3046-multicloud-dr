import pytest
import psycopg
import datetime
from API.OrderTable import OrderTable

# SetUp method to pass a fresh instance of the orderTable class to each test
@pytest.fixture
def orderTable():
    return OrderTable("postgresql://dummy","aws")

# Test 1 : test the addOrder() method when the database is offline and unavailable.
#          -database connection failure mocked-
#          returned dict tested.
def test_add_order_disconnected(mocker, orderTable):

    #mock a failed database connection
    mock_connection_failed = mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError)

    assert orderTable.addOrder("sampleItem", 20) == {"queryExecutionError":"Not executed (problem inserting data)"}


# Test 2 : test the addOrder() method when the database is connected and responding.
#          -database connection mocked-
#          returned dict tested.
def test_add_order_connected(mocker, orderTable):

    #mock a succesful database connection
    mock_connection_passed = mocker.patch("API.Database.psycopg.connect")
    mock_cursor = mock_connection_passed.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    mock_cursor.fetchall.return_value = [(142, 'sampleItem1', 20, orderTable.provider, 
                                          str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")))]

    # normal scenario
    assert orderTable.addOrder("sampleItem1", 20) == {"id": 142, "item": "sampleItem1", 
                                                        "quantity": 20, "provider": "aws", 
                                                        "created_at": str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))}

    mock_cursor.execute.assert_called_with(
        """
                INSERT INTO orders(item, quantity, provider)
                VALUES (%s, %s, %s)
                RETURNING *
            """,

        ("sampleItem1", 20, orderTable.provider),
        prepare= True
    )

    # invalid values
    assert orderTable.addOrder("s"*101, 1) == {"queryExecutionError":"Not executed (problem inserting data)"}
    assert orderTable.addOrder("sampleItem1", -1) == {"queryExecutionError":"Not executed (problem inserting data)"}
    assert orderTable.addOrder("", 20) == {"queryExecutionError":"Not executed (problem inserting data)"}

    # edge values
    assert orderTable.addOrder("s"*100, 20) == {"id": 142, "item": "sampleItem1", 
                                                            "quantity": 20, "provider": "aws", 
                                                            "created_at": str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))}
    assert orderTable.addOrder("sampleItem1", 0) == {"queryExecutionError":"Not executed (problem inserting data)"}


    mock_cursor.execute.assert_called_with(
        """
                INSERT INTO orders(item, quantity, provider)
                VALUES (%s, %s, %s)
                RETURNING *
            """,
            ("s"*100, 20, orderTable.provider),
            prepare= True
        )


# Test 3 : test the formatOrdersToJsonContent() through single row and multiple rows as parameters
#          returned dict/ list of dicts tested.
def test_format_orders_to_json_content(orderTable):

    # single row
    result1 = [(142, "sampleItem1", 20, "aws", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")))]

    assert orderTable.formatOrdersToJsonContent(result1) ==  {"id": result1[0][0], "item": result1[0][1], 
                                                        "quantity": result1[0][2], "provider": result1[0][3], 
                                                        "created_at": result1[0][4]}

    # mulitple rows
    result2 = [(142, "sampleItem1", 20, "aws", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))),
               (143, "sampleItem2", 4, "aws", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))),
               (144, "sampleItem3", 46, "gcp", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))),
               (145, "sampleItem4", 12, "aws", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")))]

    assert orderTable.formatOrdersToJsonContent(result2) ==  [
                                                        {"id": result2[0][0], "item": result2[0][1], 
                                                        "quantity": result2[0][2], "provider": result2[0][3], 
                                                        "created_at": result2[0][4]},

                                                        {"id": result2[1][0], "item": result2[1][1], 
                                                        "quantity": result2[1][2], "provider": result2[1][3], 
                                                        "created_at": result2[1][4]},

                                                        {"id": result2[2][0], "item": result2[2][1], 
                                                        "quantity": result2[2][2], "provider": result2[2][3], 
                                                        "created_at": result2[2][4]},

                                                        {"id": result2[3][0], "item": result2[3][1], 
                                                        "quantity": result2[3][2], "provider": result2[3][3], 
                                                        "created_at": result2[3][4]}
                                                        ]

# Test 4 : test the getOrders() method when the database is offline and unavailable.
#          -database connection failure mocked-
#          returned dict tested.
def test_format_orders_to_json_content(mocker, orderTable):
    #mock a failed database connection
    mock_connection_failed = mocker.patch("API.Database.psycopg.connect", side_effect= psycopg.OperationalError)

    assert orderTable.getOrders() == {"queryExecutionStatus":"Not executed (problem retrieving data)"}

# Test 5 : test the getOrders() method when the database is connected and responding.
#          -database connection and multiple row data retrievation mocked-
#          returned dict tested.
def test_get_orders_connected(mocker, orderTable):

    # multiple rows to mock the 100 rows that will be actually retrieved from the database
    result2 = [(142, "sampleItem1", 20, "aws", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))),
                   (143, "sampleItem2", 4, "aws", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))),
                   (144, "sampleItem3", 46, "gcp", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"))),
                   (145, "sampleItem4", 12, "aws", str(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")))]

    #mock a succesful database connection
    mock_connection_passed = mocker.patch("API.Database.psycopg.connect")
    mock_cursor = mock_connection_passed.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value
    mock_cursor.fetchall.return_value = result2

    assert orderTable.getOrders() == [
                                        {"id": result2[0][0], "item": result2[0][1], 
                                        "quantity": result2[0][2], "provider": result2[0][3], 
                                        "created_at": result2[0][4]},

                                        {"id": result2[1][0], "item": result2[1][1], 
                                        "quantity": result2[1][2], "provider": result2[1][3], 
                                        "created_at": result2[1][4]},

                                        {"id": result2[2][0], "item": result2[2][1], 
                                        "quantity": result2[2][2], "provider": result2[2][3], 
                                        "created_at": result2[2][4]},

                                        {"id": result2[3][0], "item": result2[3][1], 
                                        "quantity": result2[3][2], "provider": result2[3][3], 
                                        "created_at": result2[3][4]}
                                        ]
    
    mock_cursor.execute.assert_called_once_with(
        """
                        SELECT * FROM orders
                        ORDER BY "orderId" DESC
                        LIMIT 100;
                        """
    )
    


