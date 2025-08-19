import pytest
from models.user import User, UserRole
from utils.permissions import has_permission, check_permission_and_login, ROLE_PERMISSIONS


@pytest.mark.parametrize("role", [UserRole.MANAGEMENT, UserRole.SALES, UserRole.SUPPORT])
def test_has_permission_all_allowed(monkeypatch, role):
    """Test that each role has access to its defined permissions."""
    # Mock the current user with the specified role
    user = User(user_id=1, first_name="Test", last_name="User", email="test@example.com", role=role.value)
    monkeypatch.setattr("utils.permissions.get_current_user", lambda: user)

    # Check that the user has access to all permissions defined for their role
    for perm in ROLE_PERMISSIONS[role.value]:
        assert has_permission(perm), f"{role.value} devrait avoir accès à {perm}"

    # Check that the user does not have access to permissions from other roles
    other_perms = set().union(*[v for k, v in ROLE_PERMISSIONS.items() if k != role.value])
    for perm in other_perms:
        assert not has_permission(perm), f"{role.value} ne devrait PAS avoir accès à {perm}"


def test_has_permission_no_user(monkeypatch):
    """Test that no user has permission when no user is logged in."""
    # Mock that no user is logged in
    monkeypatch.setattr("utils.permissions.get_current_user", lambda: None)
    # Check that no permissions are granted
    assert not has_permission("create_employee")


def test_check_permission_and_login_not_logged(monkeypatch):
    """Test that check_permission_and_login returns False when no user is logged in."""
    # Mock that no user is logged in
    monkeypatch.setattr("utils.permissions.is_logged_in", lambda: False)
    monkeypatch.setattr("utils.permissions.get_current_user", lambda: None)

    # Check that the function returns False when no user is logged in
    result = check_permission_and_login("create_employee")
    assert result is False


def test_check_permission_and_login_denied(monkeypatch):
    """Test that check_permission_and_login returns False when user does not have permission."""
    # Mock a user with a role that does not have the required permission
    user = User(user_id=2, first_name="Test", last_name="Sales", email="sales@example.com", role=UserRole.SALES.value)

    # Mock that the user is logged in
    monkeypatch.setattr("utils.permissions.is_logged_in", lambda: True)
    monkeypatch.setattr("utils.permissions.get_current_user", lambda: user)

    # Check that the function returns False when the user does not have the permission
    result = check_permission_and_login("create_employee")
    assert result is False


def test_check_permission_and_login_allowed(monkeypatch):
    """Test that check_permission_and_login returns True when user has permission."""
    # Mock a user with a role that has the required permission
    user = User(
        user_id=3,
        first_name="Boss",
        last_name="Man",
        email="boss@example.com",
        role=UserRole.MANAGEMENT.value
        )

    # Mock that the user is logged in
    monkeypatch.setattr("utils.permissions.is_logged_in", lambda: True)
    monkeypatch.setattr("utils.permissions.get_current_user", lambda: user)

    # Check that the function returns True when the user has the permission
    result = check_permission_and_login("create_employee")
    assert result is True
