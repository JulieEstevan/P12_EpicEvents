import pytest
from typer.testing import CliRunner
from main import app

runner = CliRunner()


@pytest.fixture(autouse=True)
def patch_login(monkeypatch):
    """Patch the login check to always return True for testing."""
    # This allows us to bypass the login requirement for testing purposes.
    monkeypatch.setattr("utils.token.is_logged_in", lambda: True)


def test_display_lists_clients(monkeypatch, test_db, make_user_sales, make_client):
    """Test displaying the clients list."""
    # Create a sales user and a client, then commit to the test database.
    sales = make_user_sales()
    client = make_client(full_name="Bob Martin", company="ACME Corp", email="bob@example.com")
    client.sales_contact_id = sales.user_id
    test_db.commit()

    # Mock the database retrieval function to return our test database.
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Invoke the command to display lists, simulating user input for "clients".
    result = runner.invoke(app, ["display-lists"], input="clients\n")
    # Check the result of the command execution.
    assert result.exit_code == 0
    assert "Clients List" in result.stdout
    assert "Client" in result.stdout
    assert "Person" in result.stdout
    assert "Company" in result.stdout


def test_display_lists_contracts(monkeypatch, test_db, make_user_sales, make_client, make_contract):
    """Test displaying the contracts list."""
    # Create a sales user, a client, and a contract, then commit to the test
    sales = make_user_sales()
    client = make_client()
    contract = make_contract(client, sales)
    test_db.commit()

    # Mock the database retrieval function to return our test database.
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Invoke the command to display lists, simulating user input for "contracts".
    result = runner.invoke(app, ["display-lists"], input="contracts\n")
    # Check the result of the command execution.
    assert result.exit_code == 0
    assert "Contracts List" in result.stdout
    assert str(contract.contract_id) in result.stdout
    assert client.full_name.split()[0] in result.stdout  # ex. "Bob"


def test_display_lists_events(monkeypatch, test_db, make_user_sales, make_client, make_contract, make_event):
    """Test displaying the events list."""
    # Create a sales user, a client, a contract, and an event, then commit to the test database.
    sales = make_user_sales()
    client = make_client()
    contract = make_contract(client, sales)
    event = make_event(client, contract)
    test_db.commit()

    # Mock the database retrieval function to return our test database.
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Invoke the command to display lists, simulating user input for "events".
    result = runner.invoke(app, ["display-lists"], input="events\n")
    # Check the result of the command execution.
    assert result.exit_code == 0
    assert "Events List" in result.stdout
    assert event.event_name in result.stdout
    assert str(event.event_id) in result.stdout
    assert str(event.attendees_count) in result.stdout


def test_display_lists_not_logged_in(monkeypatch):
    """Test displaying lists when the user is not logged in."""
    # Patch the login check to simulate a user not being logged in.
    monkeypatch.setattr("utils.token.is_logged_in", lambda: False)

    # Invoke the command to display lists without being logged in.
    result = runner.invoke(app, ["display-lists"])
    # Check the result of the command execution.
    assert result.exit_code == 0
    assert "Clients List" not in result.stdout
    assert "Contracts List" not in result.stdout
    assert "Events List" not in result.stdout
    assert "You must be logged in to display lists." in result.stdout
