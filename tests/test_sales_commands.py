from unittest.mock import patch
from commands.sales import SalesCommand
from models import Client, Contract, Event


# ------- CREATE CLIENT -------

def test_create_client_success(test_db, monkeypatch, capture_console, make_user_sales):
    """Test creating a client successfully."""
    # Create a mock user with sales role
    sales = make_user_sales()
    monkeypatch.setattr("commands.sales.get_db", lambda: iter([test_db]))

    # Mock the current user to be the sales user
    with patch("commands.sales.get_current_user", return_value=sales), \
         patch("commands.sales.prompt_required_input", side_effect=[
             "New Client", "newclient@example.com", "0601020304", "TestCorp"
             ]):
        # Mock the Prompt.ask method to return the sales user ID
        SalesCommand.create_client()

    # Capture the console output
    output = capture_console.getvalue()
    # Check if the client was created successfully
    assert "Client New Client created successfully!" in output

    # Verify the client was added to the database
    created = test_db.query(Client).filter_by(email="newclient@example.com").first()
    # Check that the created client has the correct sales contact ID
    assert created is not None
    assert created.sales_contact_id == sales.user_id


def test_create_client_no_user(test_db, monkeypatch, capture_console):
    """Test creating a client when no user is logged in."""
    # Simulate no user being logged in by returning None
    monkeypatch.setattr("commands.sales.get_db", lambda: iter([test_db]))

    # Attempt to create a client without a logged-in user
    with patch("commands.sales.get_current_user", return_value=None):
        # Call the create_client method
        SalesCommand.create_client()

    # Capture the console output
    output = capture_console.getvalue()
    # Check that the appropriate message is displayed
    assert "No user is currently logged in" in output


# ------- UPDATE CLIENT -------

def test_update_client_success(test_db, monkeypatch, capture_console, make_user_sales, make_client):
    """Test updating a client successfully."""
    # Create a mock user with sales role and a client
    user = make_user_sales()
    client = make_client()
    client.sales_contact_id = user.user_id
    test_db.commit()
    monkeypatch.setattr("commands.sales.get_db", lambda: iter([test_db]))

    # Mock the current user to be the sales user
    with patch("commands.sales.get_current_user", return_value=user), \
        patch("commands.sales.prompt_required_input", side_effect=str(client.client_id)), \
         patch("commands.sales.Prompt.ask", side_effect=[
             "New Name", "new@example.com", "0600000000", "NewCorp", str(user.user_id)
             ]):
        # Call the update_client method
        SalesCommand.update_client()

    # Capture the console output
    output = capture_console.getvalue()
    # Check if the client was updated successfully
    assert "Client New Name updated successfully!" in output

    # Verify the client was updated in the database
    updated = test_db.query(Client).filter_by(client_id=client.client_id).first()
    # Check that the updated client has the correct details
    assert updated.full_name == "New Name"
    assert updated.email == "new@example.com"


def test_update_client_not_found(test_db, monkeypatch, capture_console, make_user_sales):
    """Test updating a client that does not exist."""
    # Create a mock user with sales role
    user = make_user_sales()
    monkeypatch.setattr("commands.sales.get_db", lambda: iter([test_db]))

    # Mock the current user to be the sales user
    with patch("commands.sales.get_current_user", return_value=user), \
         patch("commands.sales.prompt_required_input", side_effect="999"):
        # Call the update_client method with a non-existent client ID
        SalesCommand.update_client()

    # Capture the console output
    output = capture_console.getvalue()
    # Check that the appropriate message is displayed
    assert "Client with ID" in output
    assert "not found" in output


# ------- DISPLAY CONTRACTS LIST -------
def test_display_contracts_list_success(
        test_db, monkeypatch, capture_console,
        make_user_sales, make_client, make_contract
        ):
    """Test displaying the list of contracts successfully."""
    # Create a mock user with sales role and a client with a contract
    user = make_user_sales()
    client = make_client()
    contract = make_contract(client, user)
    monkeypatch.setattr("commands.sales.get_db", lambda: iter([test_db]))

    # Mock the current user to be the sales user
    with patch("commands.sales.get_current_user", return_value=user):
        # Call the display_contracts_list method
        SalesCommand.display_contracts_list()

    # Capture the console output
    output = capture_console.getvalue()
    # Check if the contract details are displayed correctly
    assert "Contracts List" in output
    assert str(contract.contract_id) in output
    assert client.full_name.split()[0] in output


def test_display_contracts_list_empty(test_db, monkeypatch, capture_console, make_user_sales):
    """Test displaying the contracts list when no contracts exist."""
    # Create a mock user with sales role
    user = make_user_sales()
    monkeypatch.setattr("commands.sales.get_db", lambda: iter([test_db]))

    # Mock the current user to be the sales user
    with patch("commands.sales.get_current_user", return_value=user):
        # Call the display_contracts_list method
        SalesCommand.display_contracts_list()

    # Capture the console output
    output = capture_console.getvalue()
    # Check that the appropriate message is displayed when no contracts exist
    assert "No contracts found" in output


# ------- UPDATE CONTRACT -------

def test_update_contract_success(test_db, monkeypatch, capture_console, make_user_sales, make_client, make_contract):
    """Test updating a contract successfully."""
    # Create a mock user with sales role, a client, and a contract
    user = make_user_sales()
    client = make_client()
    contract = make_contract(client, user)
    monkeypatch.setattr("commands.sales.get_db", lambda: iter([test_db]))

    # Mock the current user to be the sales user
    with patch("commands.sales.get_current_user", return_value=user), \
         patch("commands.sales.prompt_required_input", side_effect=str(contract.contract_id)), \
         patch("commands.sales.Prompt.ask", side_effect=["1500", "500", "yes", str(user.user_id)]):
        # Call the update_contract method
        SalesCommand.update_contract()

    # Capture the console output
    output = capture_console.getvalue()
    # Check if the contract was updated successfully
    assert "updated successfully" in output

    # Verify the contract was updated in the database
    updated = test_db.query(Contract).filter_by(contract_id=contract.contract_id).first()
    # Check that the updated contract has the correct details
    assert updated.total_amount == 1500
    assert updated.remaining_amount == 500
    assert updated.is_signed is True


def test_update_contract_not_found(test_db, monkeypatch, capture_console, make_user_sales):
    """Test updating a contract that does not exist."""
    # Create a mock user with sales role
    user = make_user_sales()
    monkeypatch.setattr("commands.sales.get_db", lambda: iter([test_db]))

    # Mock the current user to be the sales user
    with patch("commands.sales.get_current_user", return_value=user), \
         patch("commands.sales.prompt_required_input", side_effect="999"):
        # Call the update_contract method with a non-existent contract ID
        SalesCommand.update_contract()

    # Capture the console output
    output = capture_console.getvalue()
    # Check that the appropriate message is displayed
    assert "not found" in output


# ------- CREATE EVENT -------

def test_create_event_success(
        test_db, monkeypatch, capture_console,
        make_user_sales, make_client, make_contract, make_user_support
        ):
    """Test creating an event successfully."""
    # Create a mock user with sales role, a client, and a contract
    user = make_user_sales()
    client = make_client()
    client.sales_contact_id = user.user_id
    test_db.commit()
    make_contract(client, user)
    support = make_user_support()
    monkeypatch.setattr("commands.sales.get_db", lambda: iter([test_db]))

    # Mock the current user to be the sales user
    with patch("commands.sales.get_current_user", return_value=user), \
         patch("commands.sales.prompt_required_input", side_effect=[
             str(client.client_id), "Kickoff", "Paris", "30"
             ]), \
         patch("commands.sales.Prompt.ask", side_effect=[
             "2025-01-01", "2025-01-02", "", str(support.user_id)
             ]):
        # Call the create_event method
        SalesCommand.create_event()

    # Capture the console output
    output = capture_console.getvalue()
    # Check if the event was created successfully
    assert "Event 'Kickoff'" in output
    assert "created successfully" in output

    # Verify the event was added to the database
    event = test_db.query(Event).first()
    # Check that the created event has the correct details
    assert event is not None
    assert event.event_name == "Kickoff"
    assert event.support_contact_id == support.user_id


def test_create_event_client_not_found(test_db, monkeypatch, capture_console, make_user_sales):
    """Test creating an event with a non-existent client."""
    # Create a mock user with sales role
    user = make_user_sales()
    monkeypatch.setattr("commands.sales.get_db", lambda: iter([test_db]))

    # Mock the current user to be the sales user
    with patch("commands.sales.get_current_user", return_value=user), \
         patch("commands.sales.prompt_required_input", side_effect="999"):
        # Call the create_event method with a non-existent client ID
        SalesCommand.create_event()

    # Capture the console output
    output = capture_console.getvalue()
    # Check that the appropriate message is displayed
    assert "not found" in output
