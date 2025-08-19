import sentry_sdk
from rich.console import Console
from models.user import UserRole
from utils.token import get_current_user, is_logged_in

ROLE_PERMISSIONS = {
    "MANAGEMENT": {
        "create_employee",
        "update_employee",
        "delete_employee",
        "employees_list",
        "create_contract",
        "update_contract",
        "events_with_no_support_list",
        "update_event_support"
    },
    "SALES": {
        "create_client",
        "update_self_client",
        "update_self_contract",
        "self_contracts_list",
        "create_event"
    },
    "SUPPORT": {
        "self_events_list",
        "update_self_event"
    },
}

console = Console()


def get_user_role() -> UserRole:
    """Get the role of the current user."""
    user = get_current_user()
    # If no user is logged in, return None
    if not user:
        console.print("[red]Error:[/red] No user is currently logged in.")
        return None
    role = UserRole(user.role)
    console.print(f"[bold yellow]Current user role:[/bold yellow] {role.value}")
    return role


def has_permission(permission: str) -> bool:
    """Check if the current user has the specified permission."""
    role = get_user_role()
    # If the user role is None, they are not logged in or the role is invalid
    if not role:
        return False
    permissions = ROLE_PERMISSIONS.get(role.value, set())

    # Check if the permission exists in the user's role permissions
    if permission in permissions:
        return True
    else:
        return False


def check_permission_and_login(permission: str):
    """Check if the user is logged in and has the required permission."""
    # Check if the user is logged in
    if not is_logged_in():
        console.print("[red]You are not logged in. Please log in first.[/red]")
        sentry_sdk.capture_message("User not logged in", level="warning")
        return False
    # Check if the user has the required permission
    if not has_permission(permission):
        console.print(f"[red]You do not have permission to perform this action[/red]: {permission}.")
        sentry_sdk.capture_message(f"Permission denied for action: {permission}", level="warning")
        return False
    return True
