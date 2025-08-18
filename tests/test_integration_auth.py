import pytest
from typer.testing import CliRunner
from main import app
from models.user import User, UserRole


runner = CliRunner()

@pytest.fixture
def test_user(test_db):
    """Créer un utilisateur en base pour les tests d'intégration."""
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
    """
    Fixture utilitaire pour patcher get_db + fournir un helper
    permettant de simuler un login avec email/password donnés.
    """
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    def _do_login(email: str, password: str):
        monkeypatch.setattr("commands.general.Prompt.ask", lambda _: email)
        monkeypatch.setattr("commands.general.getpass", lambda _: password)
        return runner.invoke(app, ["log-in"])

    return _do_login


# ----------------- TESTS ----------------- #

def test_integration_login_logout(monkeypatch, test_user, patch_login):
    """Happy path : login success → logout success."""

    result_login = patch_login("alice@example.com", "mypassword")
    assert result_login.exit_code == 0
    assert "Welcome back, Alice Wonder!" in result_login.stdout

    # Préparer logout
    monkeypatch.setattr("commands.general.is_logged_in", lambda: True)
    cleared = {}
    monkeypatch.setattr("commands.general.clear_token", lambda: cleared.setdefault("done", True))

    result_logout = runner.invoke(app, ["log-out"])
    assert result_logout.exit_code == 0
    assert "You have been logged out successfully." in result_logout.stdout
    assert cleared["done"] is True


def test_integration_login_input_empty(patch_login):
    result = patch_login("", "")
    assert result.exit_code == 0
    assert "Email and password cannot be empty" in result.stdout


def test_integration_login_invalid_email(patch_login):
    result = patch_login("unknown@example.com", "whatever")
    assert result.exit_code == 0
    assert "Invalid email or password" in result.stdout


def test_integration_login_invalid_password(test_user, patch_login):
    result = patch_login("alice@example.com", "wrongpass")
    assert result.exit_code == 0
    assert "Invalid email or password" in result.stdout


def test_integration_login_already_logged_in(monkeypatch, test_user, patch_login):
    monkeypatch.setattr("commands.general.is_logged_in", lambda: True)
    result = patch_login("alice@example.com", "mypassword")
    assert result.exit_code == 0
    assert "You are already logged in" in result.stdout


def test_integration_logout_already_logged_out(monkeypatch):
    monkeypatch.setattr("commands.general.is_logged_in", lambda: False)
    result = runner.invoke(app, ["log-out"])
    assert result.exit_code == 0
    assert "You are not logged in" in result.stdout
