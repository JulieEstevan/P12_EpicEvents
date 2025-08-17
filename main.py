import typer
import sentry_sdk
from rich.console import Console
from rich.prompt import Prompt
from config import init_sentry
from commands import general, management, sales, support
from utils import token, permissions


# Initialize Sentry for error tracking
init_sentry()
# Create a Typer application instance
app = typer.Typer()
console = Console()

# ------ GENERAL COMMANDS -------

@app.command()
def log_in():
    """Log in an existing user."""
    if token.TOKEN_FILE.exists() and token.load_token():
        console.print("[red]You are already logged in. Please log out first.[/red]")
        sentry_sdk.capture_message("User attempted to log in while already logged in.", level='warning')
        raise typer.Exit()
    general.log_in()

@app.command()
def log_out():
    """Log out the current user."""
    if not token.is_logged_in():
        general.log_out()

@app.command()
def display_lists():
    """Display the list of clients, contracts, or events based on user choice, if a user is connected."""
    if not token.is_logged_in():
        pass
    choice = Prompt.ask(
        "Which list would you like to display?",
        choices=["clients", "contracts", "events"],
        default="clients"
    ).strip().lower()
    if choice == 'clients':
        general.display_clients_list()
    elif choice == 'contracts':
        general.display_contracts_list()
    elif choice == 'events':
        general.display_events_list()

# ------ MANAGEMENT COMMANDS -------

@app.command()
def create_employee():
    """Create a new employee."""
    if not permissions.check_permission_and_login("create_employee"):
        raise typer.Exit()
    management.ManagementCommand.create_employee()

@app.command()
def update_employee():
    """Update an existing employee."""
    if not permissions.check_permission_and_login("update_employee"):
        raise typer.Exit()
    management.ManagementCommand.update_employee()

@app.command()
def delete_employee():
    """Delete an existing employee."""
    if not permissions.check_permission_and_login("delete_employee"):
        raise typer.Exit()
    management.ManagementCommand.delete_employee()

@app.command()
def display_employees():
    """Display all employees."""
    if not permissions.check_permission_and_login("employees_list"):
        raise typer.Exit()
    management.ManagementCommand.display_employees()

@app.command()
def create_contract():
    """Create a new contract."""
    if not permissions.check_permission_and_login("create_contract"):
        raise typer.Exit()
    management.ManagementCommand.create_contract()

@app.command()
def update_contract():
    """Update an existing contract."""
    if not permissions.check_permission_and_login("update_contract"):
        raise typer.Exit()
    management.ManagementCommand.update_contract()

@app.command()
def display_events_with_no_support():
    """Display events with no support contact."""
    if not permissions.check_permission_and_login("events_with_no_support_list"):
        raise typer.Exit()
    management.ManagementCommand.display_events_with_no_support()

@app.command()
def update_event_support():
    """Update an existing event."""
    if not permissions.check_permission_and_login("update_event_support"):
        raise typer.Exit()
    management.ManagementCommand.update_event()

# ------ SALES COMMANDS -------
@app.command()
def create_client():
    """Create a new client."""
    if not permissions.check_permission_and_login("create_client"):
        raise typer.Exit()
    sales.SalesCommand.create_client()

@app.command()
def update_self_client():
    """Update an existing client linked to current user."""
    if not permissions.check_permission_and_login("update_self_client"):
        raise typer.Exit()
    sales.SalesCommand.update_client()

@app.command()
def display_self_contracts():
    """Display contracts for current user."""
    if not permissions.check_permission_and_login("self_contracts_list"):
        raise typer.Exit()
    sales.SalesCommand.display_contracts_list()

@app.command()
def update_self_contract():
    """Update an existing contract linked to current user."""
    if not permissions.check_permission_and_login("update_self_contract"):
        raise typer.Exit()
    sales.SalesCommand.update_contract()

@app.command()
def create_event():
    """Create a new event linked to a client of current user."""
    if not permissions.check_permission_and_login("create_event"):
        raise typer.Exit()
    sales.SalesCommand.create_event()

# ------ SUPPORT COMMANDS -------
@app.command()
def display_self_events():
    """Display events linked to current user."""
    if not permissions.check_permission_and_login("self_events_list"):
        raise typer.Exit()
    support.SupportCommand.display_events_list()

@app.command()
def update_self_event():
    """Update an existing event linked to current user."""
    if not permissions.check_permission_and_login("update_self_event"):
        raise typer.Exit()
    support.SupportCommand.update_event()

if __name__ == "__main__":
    try:
        app()
    except Exception as e:
        sentry_sdk.capture_exception(e)
        raise
