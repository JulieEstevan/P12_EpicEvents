# EpicEvents/tests/test_auth.py
import pytest
from commands import general
from models.user import User, UserRole
from utils import token


def test_login_success(monkeypatch, test_db, capsys):
    # Arrange: créer un user en base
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

    # Patch get_db pour qu'il renvoie test_db
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Mock inputs utilisateur
    monkeypatch.setattr("commands.general.Prompt.ask", lambda _: "john@example.com")
    monkeypatch.setattr("commands.general.getpass", lambda _: "secret")

    # Mock du token
    called = {}
    monkeypatch.setattr("commands.general.create_token", lambda user: called.setdefault("user", user))

    # Act
    general.log_in()

    # Assert
    out, _ = capsys.readouterr()
    assert "Welcome back, John Doe!" in out
    assert called["user"] == user

def test_login_fail_input_empty(monkeypatch, test_db, capsys):
    # Patch la DB pour éviter tout accès
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Mock inputs vides
    monkeypatch.setattr("commands.general.Prompt.ask", lambda _: "")
    monkeypatch.setattr("commands.general.getpass", lambda _: "")

    general.log_in()

    out, _ = capsys.readouterr()
    assert "Email and password cannot be empty" in out

def test_login_fail_email(monkeypatch, test_db, capsys):
    # Patch get_db
    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))

    # Inputs utilisateur (email inconnu)
    monkeypatch.setattr("commands.general.Prompt.ask", lambda _: "notfound@example.com")
    monkeypatch.setattr("commands.general.getpass", lambda _: "secret")

    general.log_in()

    out, _ = capsys.readouterr()
    assert "Invalid email or password" in out

def test_login_fail_password(monkeypatch, test_db, capsys):
    user = User(first_name="John", last_name="Doe", email="john@example.com",
                phone="1234567890", role=UserRole.SALES)
    user.set_password("secret")
    test_db.add(user)
    test_db.commit()

    monkeypatch.setattr("commands.general.get_db", lambda: iter([test_db]))
    monkeypatch.setattr("commands.general.Prompt.ask", lambda _: "john@example.com")
    monkeypatch.setattr("commands.general.getpass", lambda _: "wrongpass")

    general.log_in()

    out, _ = capsys.readouterr()
    assert "Invalid email or password" in out

def test_login_fail_already_logged_in(monkeypatch, capsys):
    monkeypatch.setattr("commands.general.is_logged_in", lambda: True)
    general.log_in()

    out, _ = capsys.readouterr()
    assert "You are already logged in" in out

def test_logout_success(monkeypatch, capsys):
    monkeypatch.setattr("commands.general.is_logged_in", lambda: True)
    called = {}
    monkeypatch.setattr("commands.general.clear_token", lambda: called.setdefault("cleared", True))

    general.log_out()

    out, _ = capsys.readouterr()
    assert "You have been logged out successfully" in out
    assert called["cleared"] is True

def test_logout_fail_already_logged_out(monkeypatch, capsys):
    monkeypatch.setattr("commands.general.is_logged_in", lambda: False)

    general.log_out()

    out, _ = capsys.readouterr()
    assert "You are not logged in" in out
