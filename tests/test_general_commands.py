from commands.general import (
    display_clients_list,
    display_contracts_list,
    display_events_list,
)


# ---------- TESTS CLIENTS ----------

def test_display_clients_list_empty(test_db, monkeypatch, capture_console):
    """Test that the clients list displays a message when no clients are found."""
    # Mock the database to return an empty list of clients
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Call the function to display the clients list
    display_clients_list()

    # Capture the console output
    output = capture_console.getvalue()
    # Assert that the output contains the expected message
    assert "No clients found." in output


def test_display_clients_list_with_data(test_db, monkeypatch, capture_console, make_user_sales, make_client):
    """Test that the clients list displays clients when data is present."""
    # Create a sales user and a client, and associate them
    sales = make_user_sales()
    client = make_client()
    client.sales_contact_id = sales.user_id
    test_db.commit()

    # Mock the database to return the test database with the client
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Call the function to display the clients list
    display_clients_list()

    # Capture the console output
    output = capture_console.getvalue()
    # Assert that the output contains the expected client information
    assert "Clients List" in output
    assert "Client" in output
    assert "Person" in output
    assert "Company" in output
    assert "Sales" in output
    assert "Person" in output


# ---------- TESTS CONTRACTS ----------

def test_display_contracts_list_empty(test_db, monkeypatch, capture_console):
    """Test that the contracts list displays a message when no contracts are found."""
    # Mock the database to return an empty list of contracts
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Call the function to display the contracts list
    display_contracts_list()

    # Capture the console output
    output = capture_console.getvalue()
    # Assert that the output contains the expected message
    assert "No contracts found." in output


def test_display_contracts_list_with_data(
    test_db, monkeypatch, capture_console, make_user_sales, make_client, make_contract
):
    """Test that the contracts list displays contracts when data is present."""
    # Create a sales user, a client, and a contract, and associate them
    sales = make_user_sales()
    client = make_client()
    make_contract(client, sales, total=1000, remaining=500, signed=True)

    # Mock the database to return the test database with the contract
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Call the function to display the contracts list
    display_contracts_list()

    # Capture the console output
    output = capture_console.getvalue()
    # Assert that the output contains the expected contract information
    assert "Contracts List" in output
    assert "Client" in output
    assert "Person" in output
    assert "Signed" in output
    assert "1000" in output
    assert "500" in output


# ---------- TESTS EVENTS ----------

def test_display_events_list_empty(test_db, monkeypatch, capture_console):
    """Test that the events list displays a message when no events are found."""
    # Mock the database to return an empty list of events
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Call the function to display the events list
    display_events_list()

    # Capture the console output
    output = capture_console.getvalue()
    # Assert that the output contains the expected message
    assert "No events found." in output


def test_display_events_list_with_data(
    test_db, monkeypatch, capture_console, make_user_support, make_client, make_contract, make_event
):
    """Test that the events list displays events when data is present."""
    # Create a support user, a client, a contract, and an event, and associate them
    support = make_user_support()
    client = make_client()
    contract = make_contract(client, support)
    make_event(client, contract)

    # Mock the database to return the test database with the event
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Call the function to display the events list
    display_events_list()

    # Capture the console output
    output = capture_console.getvalue()
    # Assert that the output contains the expected event information
    assert "Events List" in output
    assert "Annual Meeting" in output
    assert "42" in output
    assert "Par…" in output     # Truncated location (Paris)
    assert "Pers…" in output    # Truncated client name (Client Person)
