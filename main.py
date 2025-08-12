import typer
from rich import print
from rich.prompt import Prompt
from commands import general, management, sales, support
from utils import token, permissions

app = typer.Typer()

# ------ GENERAL COMMANDS -------

@app.command()
def log_in():
    """Log in an existing user."""
    if token.TOKEN_FILE.exists() and token.load_token():
        print("[red]You are already logged in. Please log out first.[/red]")
        raise typer.Exit()
    general.log_in()

@app.command()
def log_out():
    """Log out the current user."""
    if not token.TOKEN_FILE.exists() or not token.load_token():
        print("[red]You are not logged in. Please log in first.[/red]")
        raise typer.Exit()
    general.log_out()

@app.command()
def display_lists():
    """Display the list of clients, contracts, or events based on user choice, if a user is connected."""
    if not token.TOKEN_FILE.exists() or not token.load_token():
        print("[red]You must be logged in to display lists.[/red]")
        raise typer.Exit()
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
    if not permissions.has_permission("create_employee"):
        print("[red]You do not have permission to create an employee.[/red]")
        raise typer.Exit()
    management.ManagementCommand.create_employee()

@app.command()
def update_employee():
    """Update an existing employee."""
    if not permissions.has_permission("update_employee"):
        print("[red]You do not have permission to update an employee.[/red]")
        raise typer.Exit()
    management.ManagementCommand.update_employee()

@app.command()
def delete_employee():
    """Delete an existing employee."""
    if not permissions.has_permission("delete_employee"):
        print("[red]You do not have permission to delete an employee.[/red]")
        raise typer.Exit()
    management.ManagementCommand.delete_employee()

@app.command()
def display_employees():
    """Display all employees."""
    if not permissions.has_permission("employees_list"):
        print("[red]You do not have permission to view employees.[/red]")
        raise typer.Exit()
    management.ManagementCommand.display_employees()

@app.command()
def create_contract():
    """Create a new contract."""
    if not permissions.has_permission("create_contract"):
        print("[red]You do not have permission to create a contract.[/red]")
        raise typer.Exit()
    management.ManagementCommand.create_contract()

@app.command()
def update_contract():
    """Update an existing contract."""
    if not permissions.has_permission("update_contract"):
        print("[red]You do not have permission to update a contract.[/red]")
        raise typer.Exit()
    management.ManagementCommand.update_contract()

@app.command()
def update_event_support():
    """Update an existing event."""
    if not permissions.has_permission("update_event_support"):
        print("[red]You do not have permission to update an event.[/red]")
        raise typer.Exit()
    management.ManagementCommand.update_event()

# ------ SALES COMMANDS -------
@app.command()
def create_client():
    """Create a new client."""
    if not permissions.has_permission("create_client"):
        print("[red]You do not have permission to create a client.[/red]")
        raise typer.Exit()
    sales.SalesCommand.create_client()

@app.command()
def update_self_client():
    """Update an existing client linked to current user."""
    if not permissions.has_permission("update_self_client"):
        print("[red]You do not have permission to update a client.[/red]")
        raise typer.Exit()
    sales.SalesCommand.update_client()

@app.command()
def display_self_contracts():
    """Display contracts for current user."""
    if not permissions.has_permission("self_contracts_list"):
        print("[red]You do not have permission to view contracts.[/red]")
        raise typer.Exit()
    sales.SalesCommand.display_contracts_list()

@app.command()
def update_self_contract():
    """Update an existing contract linked to current user."""
    if not permissions.has_permission("update_self_contract"):
        print("[red]You do not have permission to update a contract.[/red]")
        raise typer.Exit()
    sales.SalesCommand.update_contract()

@app.command()
def create_event():
    """Create a new event linked to a client of current user."""
    if not permissions.has_permission("create_event"):
        print("[red]You do not have permission to create an event.[/red]")
        raise typer.Exit()
    sales.SalesCommand.create_event()

# ------ SUPPORT COMMANDS -------
@app.command()
def display_self_events():
    """Display events linked to current user."""
    if not permissions.has_permission("self_events_list"):
        print("[red]You do not have permission to view events.[/red]")
        raise typer.Exit()
    support.SupportCommand.display_events_list()

@app.command()
def update_self_event():
    """Update an existing event linked to current user."""
    if not permissions.has_permission("update_self_event"):
        print("[red]You do not have permission to update an event.[/red]")
        raise typer.Exit()
    support.SupportCommand.update_event()

if __name__ == "__main__":
    app()
