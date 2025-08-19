from unittest.mock import patch
from commands.support import SupportCommand
from models.event import Event


# ------ DISPLAY EVENTS LIST ------

def test_display_events_list_success(
    capture_console, make_user_support, make_user_sales,
    make_client, make_contract, make_event, test_db, monkeypatch
):
    """Test displaying the list of events for a support user."""
    # Create a mock user with support role, a client, a contract, and an event
    user = make_user_support()
    sales = make_user_sales()
    client = make_client()
    client.sales_contact_id = sales.user_id
    test_db.commit()
    contract = make_contract(client, sales)
    event = make_event(client, contract)
    event.support_contact_id = user.user_id
    test_db.commit()

    # Mock the database and current user
    monkeypatch.setattr("commands.support.get_db", lambda: iter([test_db]))
    with patch("commands.support.get_current_user", return_value=user):
        # Call the display_events_list method
        SupportCommand.display_events_list()

    # Capture the console output
    output = capture_console.getvalue()
    # Check that the output contains the expected information
    assert "List Events" in output
    assert event.event_name in output
    assert str(event.event_id) in output


def test_display_events_list_no_user(capture_console, monkeypatch):
    """Test displaying events list when no user is logged in."""
    # Mock the current user to be None
    monkeypatch.setattr("commands.support.get_current_user", lambda: None)
    # Call the display_events_list method
    SupportCommand.display_events_list()

    # Capture the console output
    output = capture_console.getvalue()
    # Check that the appropriate message is displayed
    assert "No user is currently logged in" in output


def test_display_events_list_no_events(test_db, monkeypatch, capture_console, make_user_support):
    """Test displaying events list when no events are found."""
    # Create a mock user with support role
    user = make_user_support()
    monkeypatch.setattr("commands.support.get_db", lambda: iter([test_db]))

    # Mock the current user to be the support user
    monkeypatch.setattr("commands.support.get_current_user", lambda: user)
    # Call the display_events_list method
    SupportCommand.display_events_list()

    # Capture the console output
    output = capture_console.getvalue()
    # Check that the appropriate message is displayed
    assert "No events found" in output


# ------ UPDATE EVENT ------

def test_update_event_success(
        capture_console, make_user_support,
        make_client, make_contract, make_event, test_db, monkeypatch
        ):
    """Test updating an event successfully."""
    # Create a mock user with support role, a client, a contract, and an event
    user = make_user_support()
    client = make_client()
    contract = make_contract(client, user)
    event = make_event(client, contract)
    event.support_contact_id = user.user_id
    test_db.commit()
    monkeypatch.setattr("commands.support.get_db", lambda: iter([test_db]))

    # Mock the current user to be the support user
    monkeypatch.setattr("commands.support.get_current_user", lambda: user)

    # Mock the prompt_required_input and Prompt.ask methods to simulate user input
    with patch("commands.support.prompt_required_input", return_value=event.event_id), \
         patch("commands.support.Prompt.ask", side_effect=[
             "New Event",                          # event_name
             "2025-01-02",                   # start
             "2025-01-02",                   # end
             "Lyon",                               # location
             "20",                                 # attendees
             "Updated notes",                      # notes
             str(client.client_id),                # client
             str(contract.contract_id),            # contract
             str(user.user_id)                     # support
         ]):
        # Call the update_event method
        SupportCommand.update_event()

    # Capture the console output
    output = capture_console.getvalue()
    # Check that the output contains the expected information
    assert "updated successfully" in output

    # Verify that the event was updated in the database
    updated = test_db.query(Event).filter_by(event_id=event.event_id).first()
    # Check that the updated event has the correct details
    assert updated.event_name == "New Event"
    assert updated.location == "Lyon"
    assert updated.attendees_count == 20


def test_update_event_no_user(capture_console, monkeypatch):
    """Test updating an event when no user is logged in."""
    # Mock the current user to be None
    monkeypatch.setattr("commands.support.get_current_user", lambda: None)
    # Call the update_event method
    SupportCommand.update_event()

    # Capture the console output
    output = capture_console.getvalue()
    # Check that the appropriate message is displayed
    assert "No user is currently logged in" in output


def test_update_event_not_found(capture_console, make_user_support, monkeypatch):
    """Test updating an event that does not exist."""
    # Create a mock user with support role
    user = make_user_support()
    monkeypatch.setattr("commands.support.get_current_user", lambda: user)

    # Mock the database to return an empty list
    with patch("commands.support.prompt_required_input", return_value=999):
        # Call the update_event method with a non-existent event ID
        SupportCommand.update_event()

    # Capture the console output
    output = capture_console.getvalue()
    # Check that the appropriate message is displayed
    assert "No event found" in output
