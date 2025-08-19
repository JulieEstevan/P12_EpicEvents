import pytest
from typer.testing import CliRunner
from main import app
from models.user import User, UserRole


runner = CliRunner()


@pytest.fixture
def test_user(test_db):
    """Create a test user in the database."""
    user = User(
        first_name="Alice",
        last_name="Wonder",
        email="alice@example.com",
        phone="0102030405",
        role=UserRole.SALES,
    )
    user.set_password("mypassword")
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    return user


@pytest.fixture
def patch_login(monkeypatch, test_db):
    """Patch the login function to simulate user input."""
    # Mock the database access to return the test user
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    def _do_login(email: str, password: str):
        """Simulate user login with provided email and password."""
        monkeypatch.setattr("commands.general.Prompt.ask", lambda _: email)
        monkeypatch.setattr("commands.general.getpass", lambda _: password)
        return runner.invoke(app, ["log-in"])

    return _do_login


def test_integration_login_logout(monkeypatch, test_user, patch_login):
    """Test the login and logout flow."""
    # Simulate a login with the test user
    result_login = patch_login("alice@example.com", "mypassword")

    # Check if login was successful
    assert result_login.exit_code == 0
    assert "Welcome back, Alice Wonder!" in result_login.stdout

    # Simulate a logout
    monkeypatch.setattr("commands.general.is_logged_in", lambda: True)
    cleared = {}
    monkeypatch.setattr("commands.general.clear_token", lambda: cleared.setdefault("done", True))

    # Invoke the logout command
    result_logout = runner.invoke(app, ["log-out"])
    # Check if logout was successful
    assert result_logout.exit_code == 0
    assert "You have been logged out successfully." in result_logout.stdout
    assert cleared["done"] is True


def test_integration_login_input_empty(patch_login):
    """Test login with empty email and password."""
    # Simulate login with empty email and password
    result = patch_login("", "")
    # Check if the command handles empty input correctly
    assert result.exit_code == 0
    assert "Email and password cannot be empty" in result.stdout


def test_integration_login_invalid_email(patch_login):
    """Test login with an invalid email."""
    # Simulate login with an invalid email
    result = patch_login("unknown@example.com", "whatever")
    # Check if the command handles invalid email correctly
    assert result.exit_code == 0
    assert "Invalid email or password" in result.stdout


def test_integration_login_invalid_password(test_user, patch_login):
    """Test login with an invalid password."""
    # Simulate login with the test user's email but wrong password
    result = patch_login("alice@example.com", "wrongpass")
    # Check if the command handles invalid password correctly
    assert result.exit_code == 0
    assert "Invalid email or password" in result.stdout


def test_integration_login_already_logged_in(monkeypatch, test_user, patch_login):
    """Test login when already logged in."""
    # Simulate that the user is already logged in
    monkeypatch.setattr("commands.general.is_logged_in", lambda: True)
    result = patch_login("alice@example.com", "mypassword")
    # Check if the command handles already logged in state correctly
    assert result.exit_code == 0
    assert "You are already logged in" in result.stdout


def test_integration_logout_already_logged_out(monkeypatch):
    """Test logout when not logged in."""
    # Simulate that the user is not logged in
    monkeypatch.setattr("commands.general.is_logged_in", lambda: False)
    result = runner.invoke(app, ["log-out"])
    # Check if the command handles not logged in state correctly
    assert result.exit_code == 0
    assert "You are not logged in" in result.stdout
