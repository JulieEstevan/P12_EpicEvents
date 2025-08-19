import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
from io import StringIO
from rich.console import Console
from argon2 import PasswordHasher
from models import Base, User, UserRole, Client, Contract, Event


ph = PasswordHasher()


@pytest.fixture(scope="function")
def test_db():
    """Fixture to create a temporary in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    TestingSessionLocal = sessionmaker(bind=engine)

    # Crée toutes les tables
    Base.metadata.create_all(engine)

    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(engine)  # <- détruit les tables après le test


@pytest.fixture(autouse=True)
def override_get_db(monkeypatch, test_db):
    """Override the get_db function to use the test database."""
    def _get_db():
        """Yield the test database session."""
        # Use the test_db fixture to get the session
        yield test_db

    # Override the get_db function in the database module
    monkeypatch.setattr("database.database.get_db", _get_db)


@pytest.fixture(autouse=True)
def auth_state(monkeypatch):
    """Override authentication state for tests."""
    # Simulate a logged-out state for all tests
    monkeypatch.setattr("commands.general.is_logged_in", lambda: False)
    monkeypatch.setattr("commands.general.clear_token", lambda: None)

    # Ensure that the authentication state is reset after each test
    yield

    # Reset the authentication state
    monkeypatch.setattr("commands.general.is_logged_in", lambda: False)
    monkeypatch.setattr("commands.general.clear_token", lambda: None)


@pytest.fixture
def capture_console(monkeypatch):
    """Capture console output for testing."""
    buf = StringIO()
    test_console = Console(file=buf, force_terminal=True, color_system=None)

    # Override the console in various command modules
    monkeypatch.setattr("commands.general.console", test_console, raising=False)
    monkeypatch.setattr("commands.management.console", test_console, raising=False)
    monkeypatch.setattr("commands.sales.console", test_console, raising=False)
    monkeypatch.setattr("commands.support.console", test_console, raising=False)
    return buf


@pytest.fixture
def make_user_sales(test_db):
    """Fixture to create a user with Sales role."""
    def _make_user_sales(
        first="Sales",
        last="Person",
        email="sales@example.com",
        password="sales123"
    ):
        """Create a user with Sales role."""
        user = User(
            first_name=first,
            last_name=last,
            email=email,
            phone="0201030406",
            hashed_password=ph.hash(password),
            role=UserRole.SALES,
        )
        test_db.add(user)
        test_db.commit()
        return user
    return _make_user_sales


@pytest.fixture
def make_user_management(test_db):
    """Fixture to create a user with Management role."""
    def _make_user_management(
        first="Management",
        last="Person",
        email="management@example.com",
        password="management123"
    ):
        """Create a user with Management role."""
        user = User(
            first_name=first,
            last_name=last,
            email=email,
            phone="0102030405",
            hashed_password=ph.hash(password),
            role=UserRole.MANAGEMENT,
        )
        test_db.add(user)
        test_db.commit()
        return user
    return _make_user_management


@pytest.fixture
def make_user_support(test_db):
    """Fixture to create a user with Support role."""
    def _make_user_support(
        first="Support",
        last="Person",
        email="support@example.com",
        password="support123"
    ):
        """Create a user with Support role."""
        user = User(
            first_name=first,
            last_name=last,
            email=email,
            phone="0908090706",
            hashed_password=ph.hash(password),
            role=UserRole.SUPPORT,
        )
        test_db.add(user)
        test_db.commit()
        return user
    return _make_user_support


@pytest.fixture
def make_client(test_db):
    """Fixture to create a client."""
    def _make_client(full_name="Client Person", company="Company", email="client@example.com"):
        """Create a client."""
        client = Client(
            full_name=full_name,
            company_name=company,
            email=email,
            phone="0607080910",
        )
        test_db.add(client)
        test_db.commit()
        return client
    return _make_client


@pytest.fixture
def make_contract(test_db):
    """Fixture to create a contract."""
    def _make_contract(client, sales_contact, total=1000, remaining=500, signed=True):
        """Create a contract for a client."""
        contract = Contract(
            client_id=client.client_id,
            sales_contact_id=sales_contact.user_id,
            total_amount=total,
            remaining_amount=remaining,
            is_signed=signed,
        )
        test_db.add(contract)
        test_db.commit()
        return contract
    return _make_contract


@pytest.fixture
def make_event(test_db):
    """Fixture to create an event."""
    def _make_event(client, contract):
        """Create an event for a client."""
        now = datetime.now()
        event = Event(
            event_name="Annual Meeting",
            event_start_date=now,
            event_end_date=now + timedelta(days=1),
            location="Paris",
            attendees_count=42,
            client=client,
            contract=contract,
            support_contact=None,
        )
        test_db.add(event)
        test_db.commit()
        return event
    return _make_event
