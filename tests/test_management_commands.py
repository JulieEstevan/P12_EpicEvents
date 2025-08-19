from unittest.mock import patch
from commands.management import ManagementCommand
from models import UserRole, User, Contract, Event


# ------- EMPLOYEES -------

def test_create_employee_success(test_db, monkeypatch, capture_console, make_user_management):
    """Test successful creation of an employee"""
    # Initializing the user management and patching the database
    management = make_user_management()
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))

    # Patching the necessary functions to simulate user input
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", side_effect=[
             "John", "Doe", "john.doe@example.com", "0612345678"
             ]), \
         patch("commands.management.Prompt.ask", return_value="SALES"), \
         patch("commands.management.getpass", side_effect=["secret123", "secret123"]):
        # Calling the method to create an employee
        ManagementCommand.create_employee()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting the expected output and checking the database for the new user
    assert "Employee John Doe created successfully!" in output

    # Checking if the user was created in the database
    db_user = test_db.query(User).filter_by(email="john.doe@example.com").first()
    # Asserting that the user exists and has the correct attributes
    assert db_user is not None
    assert db_user.first_name == "John"
    assert db_user.role == UserRole.SALES


def test_create_employee_password_mismatch(test_db, monkeypatch, capture_console, make_user_management):
    """Test employee creation with password mismatch"""
    # Initializing the user management and patching the database
    management = make_user_management()

    # Patching the database to return the test database
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", side_effect=[
             "Jane", "Smith", "jane@example.com", "0611122233"
             ]), \
         patch("commands.management.Prompt.ask", return_value="SUPPORT"), \
         patch("commands.management.getpass", side_effect=["pw1", "pw2"]):
        # Calling the method to create an employee
        ManagementCommand.create_employee()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting that the output contains the expected error message
    assert "Passwords do not match" in output
    assert test_db.query(User).filter_by(email="jane@example.com").first() is None


def test_update_employee_success(test_db, monkeypatch, capture_console, make_user_management, make_user_sales):
    """Test successful update of an employee's details"""
    # Initializing the user management and patching the database
    management = make_user_management()
    user = make_user_sales()
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))

    # Patching the necessary functions to simulate user input
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", return_value=str(user.user_id)), \
         patch("commands.management.Prompt.ask", side_effect=[
             "New",              # First name
             "Surname",          # Last name
             "new@example.com",  # email
             "0600112233",       # phone
             "SUPPORT"           # role
         ]):
        # Calling the method to update an employee
        ManagementCommand.update_employee()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting the expected output and checking the database for the updated user
    assert "Employee New Surname updated successfully!" in output

    # Checking if the user was updated in the database
    updated = test_db.get(User, user.user_id)
    # Asserting that the user exists and has the updated attributes
    assert updated.first_name == "New"
    assert updated.email == "new@example.com"
    assert updated.role == UserRole.SUPPORT


def test_delete_employee_confirm_yes(test_db, monkeypatch, capture_console, make_user_management, make_user_sales):
    """Test successful deletion of an employee"""
    # Initializing the user management and patching the database
    management = make_user_management()
    user = make_user_sales()
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))

    # Patching the necessary functions to simulate user input
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", return_value=str(user.user_id)), \
         patch("commands.management.Prompt.ask", return_value="yes"):
        # Calling the method to delete an employee
        ManagementCommand.delete_employee()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting the expected output and checking the database for the deleted user
    assert f"Employee {user.first_name} {user.last_name} deleted successfully!" in output
    assert test_db.query(User).filter_by(user_id=user.user_id).first() is None


def test_delete_employee_confirm_no(test_db, monkeypatch, capture_console, make_user_management, make_user_sales):
    """Test cancellation of employee deletion"""
    # Initializing the user management and patching the database
    management = make_user_management()
    user = make_user_sales()
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))

    # Patching the necessary functions to simulate user input
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", return_value=str(user.user_id)), \
         patch("commands.management.Prompt.ask", return_value="no"):
        # Calling the method to delete an employee
        ManagementCommand.delete_employee()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting the expected output and checking the database for the user
    assert "Deletion cancelled." in output
    assert test_db.query(User).filter_by(user_id=user.user_id).first() is not None


# ------- CONTRACTS -------

def test_create_contract_success(
        test_db, monkeypatch, capture_console,
        make_user_management, make_user_sales, make_client
        ):
    """Test successful creation of a contract"""
    # Initializing the user management and patching the database
    management = make_user_management()
    sales = make_user_sales()
    client = make_client()
    client.sales_contact_id = sales.user_id
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))

    # Patching the necessary functions to simulate user input
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", side_effect=[
             str(client.client_id), "2000", "1500", "y"
             ]), \
         patch("commands.management.Prompt.ask", return_value="yes"):
        # Calling the method to create a contract
        ManagementCommand.create_contract()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting the expected output and checking the database for the new contract
    assert f"Contract created successfully for client {client.full_name}" in output

    # Checking if the contract was created in the database
    contract = test_db.query(Contract).first()
    # Asserting that the contract exists and has the correct attributes
    assert contract is not None
    assert contract.total_amount == 2000
    assert contract.remaining_amount == 1500
    assert contract.is_signed is True
    assert contract.client_id == client.client_id
    assert contract.sales_contact_id == sales.user_id


def test_update_contract_success(
        test_db, monkeypatch, capture_console,
        make_user_management, make_user_sales, make_client, make_contract
        ):
    """Test successful update of a contract"""
    # Initializing the user management and patching the database
    management = make_user_management()
    sales = make_user_sales()
    client = make_client()
    contract = make_contract(client, sales)
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))

    # Patching the necessary functions to simulate user input
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", return_value=str(contract.contract_id)), \
         patch("commands.management.Prompt.ask", side_effect=["3000", "1000", "yes", client.client_id, sales.user_id]):
        # Calling the method to update a contract
        ManagementCommand.update_contract()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting the expected output and checking the database for the updated contract
    assert "updated successfully" in output

    # Checking if the contract was updated in the database
    updated = test_db.query(Contract).filter_by(contract_id=contract.contract_id).first()
    # Asserting that the contract exists and has the updated attributes
    assert updated.total_amount == 3000
    assert updated.remaining_amount == 1000
    assert updated.is_signed is True


def test_create_contract_invalid_client(test_db, monkeypatch, capture_console, make_user_management):
    """Test contract creation with an invalid client ID"""
    # Initializing the user management and patching the database
    management = make_user_management()
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))

    # Patching the necessary functions to simulate user input
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", side_effect=[
             "999", "2000", "1500", "y"
         ]):
        # Calling the method to create a contract
        ManagementCommand.create_contract()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting the expected output and checking the database for the contract
    assert "No client found with ID" in output
    assert test_db.query(Contract).count() == 0


def test_create_contract_invalid_sales(test_db, monkeypatch, capture_console, make_user_management, make_client):
    """Test contract creation with an invalid sales contact ID"""
    # Initializing the user management and patching the database
    management = make_user_management()
    client = make_client()
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))

    # Patching the necessary functions to simulate user input
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", side_effect=[
             str(client.client_id), "2000", "1500", "y"
         ]):
        # Calling the method to create a contract
        ManagementCommand.create_contract()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting the expected output and checking the database for the contract
    assert "No sales contact found for client" in output
    assert test_db.query(Contract).count() == 0


def test_update_contract_invalid_id(test_db, monkeypatch, capture_console, make_user_management):
    """Test contract update with an invalid contract ID"""
    # Initializing the user management and patching the database
    management = make_user_management()
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))

    # Patching the necessary functions to simulate user input
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", return_value="999"):
        # Calling the method to update a contract
        ManagementCommand.update_contract()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting the expected output and checking the database for the contract
    assert "No contract found with ID" in output
    assert test_db.query(Contract).count() == 0


# ------- EVENTS -------

def test_update_event_success(
        test_db, monkeypatch, capture_console, make_user_management,
        make_user_sales, make_user_support, make_client, make_contract, make_event
        ):
    """Test successful update of an event"""
    # Initializing the user management and patching the database
    management = make_user_management()
    sales = make_user_sales()
    support = make_user_support()
    client = make_client()
    contract = make_contract(client, sales)
    event = make_event(client, contract)
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))

    # Patching the necessary functions to simulate user input
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", return_value=str(event.event_id)), \
         patch("commands.management.Prompt.ask", side_effect=str(support.user_id)):
        # Calling the method to update an event
        ManagementCommand.update_event()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting the expected output and checking the database for the updated event
    assert "updated successfully" in output

    # Checking if the event was updated in the database
    updated = test_db.query(Event).filter_by(event_id=event.event_id).first()
    # Asserting that the event exists and has the updated attributes
    assert updated.event_name == "Annual Meeting"
    assert updated.support_contact_id == support.user_id


def test_update_event_invalid_id(test_db, monkeypatch, capture_console, make_user_management):
    """Test event update with an invalid event ID"""
    # Initializing the user management and patching the database
    management = make_user_management()
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))

    # Patching the necessary functions to simulate user input
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", return_value="999"):
        # Calling the method to update an event
        ManagementCommand.update_event()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting the expected output and checking the database for the event
    assert "No event found with ID" in output
    assert test_db.query(Event).count() == 0


def test_update_event_invalid_support(
        test_db, monkeypatch, capture_console, make_user_management,
        make_user_sales, make_user_support, make_client, make_contract, make_event
        ):
    """Test event update with an invalid support contact ID"""
    # Initializing the user management and patching the database
    management = make_user_management()
    sales = make_user_sales()
    make_user_support()
    client = make_client()
    contract = make_contract(client, sales)
    event = make_event(client, contract)
    monkeypatch.setattr("commands.management.get_db", lambda: iter([test_db]))

    # Patching the necessary functions to simulate user input
    with patch("commands.management.get_current_user", return_value=management), \
         patch("commands.management.prompt_required_input", return_value=str(event.event_id)), \
         patch("commands.management.Prompt.ask", side_effect="999"):
        # Calling the method to update an event
        ManagementCommand.update_event()

    # Capturing the console output
    output = capture_console.getvalue()
    # Asserting the expected output and checking the database for the event
    assert "No user found with ID" in output

    # Checking if the event was not updated in the database
    unchanged = test_db.query(Event).filter_by(event_id=event.event_id).first()
    # Asserting that the event still exists and has not been changed
    assert unchanged.event_name != "Updated Meeting"
