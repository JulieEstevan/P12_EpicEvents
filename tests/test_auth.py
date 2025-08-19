from commands import general
from models.user import User, UserRole


def test_login_success(monkeypatch, test_db, capsys):
    """Test successful user login."""
    # Create a test user in the database
    user = User(
        first_name="John",
        last_name="Doe",
        email="john@example.com",
        phone="1234567890",
        role=UserRole.SALES,
    )
    user.set_password("secret")
    test_db.add(user)
    test_db.commit()

    # Mock the database retrieval and user input
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))
    monkeypatch.setattr("commands.general.Prompt.ask", lambda _: "john@example.com")
    monkeypatch.setattr("commands.general.getpass", lambda _: "secret")

    # Mock the token creation to verify it was called with the correct user
    called = {}
    monkeypatch.setattr("commands.general.create_token", lambda user: called.setdefault("user", user))

    # Call the login function
    general.log_in()

    # Capture the output
    out, _ = capsys.readouterr()
    # Verify the output and that the token was created with the correct user
    assert "Welcome back, John Doe!" in out
    assert called["user"] == user


def test_login_fail_input_empty(monkeypatch, test_db, capsys):
    """Test login failure when email or password is empty."""
    # Mock the database retrieval
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Mock the user input to return empty strings
    monkeypatch.setattr("commands.general.Prompt.ask", lambda _: "")
    monkeypatch.setattr("commands.general.getpass", lambda _: "")

    # Call the login function
    general.log_in()

    # Capture the output
    out, _ = capsys.readouterr()
    # Verify the output indicates that email and password cannot be empty
    assert "Email and password cannot be empty" in out


def test_login_fail_email(monkeypatch, test_db, capsys):
    """Test login failure when email is not found."""
    # Create a test user in the database
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Mock the user input to return a non-existent email
    monkeypatch.setattr("commands.general.Prompt.ask", lambda _: "notfound@example.com")
    monkeypatch.setattr("commands.general.getpass", lambda _: "secret")

    # Call the login function
    general.log_in()

    # Capture the output
    out, _ = capsys.readouterr()
    # Verify the output indicates that the email was not found
    assert "Invalid email or password" in out


def test_login_fail_password(monkeypatch, test_db, capsys):
    """Test login failure when password is incorrect."""
    # Create a test user in the database
    user = User(first_name="John", last_name="Doe", email="john@example.com",
                phone="1234567890", role=UserRole.SALES)
    user.set_password("secret")
    test_db.add(user)
    test_db.commit()

    # Mock the database retrieval and user input
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))
    monkeypatch.setattr("commands.general.Prompt.ask", lambda _: "john@example.com")
    monkeypatch.setattr("commands.general.getpass", lambda _: "wrongpass")

    # Call the login function
    general.log_in()

    # Capture the output
    out, _ = capsys.readouterr()
    # Verify the output indicates that the password was incorrect
    assert "Invalid email or password" in out


def test_login_fail_already_logged_in(monkeypatch, capsys):
    """Test login failure when already logged in."""
    # Mock the is_logged_in function to return True
    monkeypatch.setattr("commands.general.is_logged_in", lambda: True)

    # Call the login function
    general.log_in()

    # Capture the output
    out, _ = capsys.readouterr()
    # Verify the output indicates that the user is already logged in
    assert "You are already logged in" in out


def test_logout_success(monkeypatch, capsys):
    """Test successful user logout."""
    # Mock the is_logged_in function to return True
    monkeypatch.setattr("commands.general.is_logged_in", lambda: True)

    # Mock the clear_token function to verify it was called
    called = {}
    monkeypatch.setattr("commands.general.clear_token", lambda: called.setdefault("cleared", True))

    # Call the logout function
    general.log_out()

    # Capture the output
    out, _ = capsys.readouterr()
    # Verify the output and that the token was cleared
    assert "You have been logged out successfully" in out
    assert called["cleared"] is True


def test_logout_fail_already_logged_out(monkeypatch, capsys):
    """Test logout failure when not logged in."""
    # Mock the is_logged_in function to return False
    monkeypatch.setattr("commands.general.is_logged_in", lambda: False)

    # Call the logout function
    general.log_out()

    # Capture the output
    out, _ = capsys.readouterr()
    # Verify the output indicates that the user is not logged in
    assert "You are not logged in" in out
