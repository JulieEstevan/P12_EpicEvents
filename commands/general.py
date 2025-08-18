from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.table import Table
from rich import box
from getpass_asterisk.getpass_asterisk import getpass_asterisk as getpass
import sentry_sdk

from database.database import get_db
from models.user import User
from models.client import Client
from models.contract import Contract
from models.event import Event
from utils.token import create_token, clear_token, is_logged_in


console = Console()

def log_in() -> None:
    """Log in an existing user."""
    console.print(Panel("Log In", title="User Command", box=box.ROUNDED))

    # Check if user is already logged in
    if is_logged_in():
        console.print("[red]You are already logged in. Please log out first.[/red]")
        sentry_sdk.capture_message("User attempted to log in while already logged in.", level='warning')
        return
    
    # Prompt for user credentials
    console.print("[bold yellow]Please enter your login credentials[/bold yellow]")
    email = Prompt.ask("[bold yellow]Email[/bold yellow]").strip().lower()
    password = getpass("Password: ")
    # Validate input
    if not email or not password:
        console.print("[red]Error:[/red] Email and password cannot be empty.")
        return
    
    # Fetch user from the database
    db = next(get_db())
    user = db.query(User).filter(User.email == email).first()
    
    # Validate user credentials
    if not user or not user.verify_password(password):
        console.print("[red]Error:[/red] Invalid email or password.")
        sentry_sdk.capture_message(f"Login failed (email : {email})", level='warning')
        return None
    
    # Create a token for the user
    create_token(user)
    console.print(f"[green]Welcome back, {user.first_name} {user.last_name}![/green]")

def log_out() -> None:
    """Log out the current user."""
    console.print(Panel("Log Out", title="User Command", box=box.ROUNDED))

    # Check if user is logged in
    if not is_logged_in():
        console.print("[red]You are not logged in.[/red]")
        return
    
    # Clear the token
    console.print("[bold yellow]Logging out...[/bold yellow]")
    clear_token()
    console.print("[green]You have been logged out successfully.[/green]")

def display_clients_list():
    """Display the list of clients."""
    db = next(get_db())
    clients = db.query(Client).all()
    
    if not clients:
        console.print("[red]No clients found.[/red]")
        return
    
    table = Table(title="Clients List", box=box.ROUNDED)
    table.add_column("ID", style="blue", no_wrap=True)
    table.add_column("Name", style="magenta")
    table.add_column("Company name", style="magenta")
    table.add_column("Contact", style="purple")
    table.add_column("Sales contact", style="cyan")
    table.add_column("First contact", style="bright_blue")
    table.add_column("Last contact", style="bright_blue")
    
    for client in clients:
        sales_contact = db.query(User).filter(User.user_id == client.sales_contact_id).first()
        table.add_row(
            str(client.client_id), client.full_name, client.company_name,
            (f"{client.email}, {client.phone}"), (f"{sales_contact.first_name} {sales_contact.last_name}"),
            client.first_contact.strftime("%Y-%m-%d %H:%M"), client.last_contact.strftime("%Y-%m-%d %H:%M"))
    
    console.print(table)

def display_contracts_list():
    """Display the list of contracts."""
    db = next(get_db())
    contracts = db.query(Contract).all()
    
    if not contracts:
        console.print("[red]No contracts found.[/red]")
        return
    
    table = Table(title="Contracts List", box=box.ROUNDED)
    table.add_column("ID", style="blue", no_wrap=True)
    table.add_column("Client Name", style="magenta")
    table.add_column("Client contact", style="purple")
    table.add_column("Sales contact", style="cyan")
    table.add_column("Total amount", style="green")
    table.add_column("Remaining amount", style="green")
    table.add_column("Status", style="red")
    table.add_column("Creation date", style="bright_blue")
    
    for contract in contracts:
        client = db.query(Client).filter(Client.client_id == contract.client_id).first()
        sales_contact = db.query(User).filter(User.user_id == contract.sales_contact_id).first()
        is_signed = "Signed" if contract.is_signed else "Pending"
        table.add_row(
            str(contract.contract_id), client.full_name, (f"{client.email}, {client.phone}"),
            (f"{sales_contact.first_name} {sales_contact.last_name}"),
            str(contract.total_amount), str(contract.remaining_amount),
            is_signed, contract.date_created.strftime("%Y-%m-%d %H:%M"))
    
    console.print(table)

def display_events_list():
    """Display the list of events."""
    db = next(get_db())
    events = db.query(Event).all()
    
    if not events:
        console.print("[red]No events found.[/red]")
        return
    
    console.print(Panel("Events List", title="General Command", box=box.ROUNDED))
    for event in events:
        client = db.query(Client).filter(Client.client_id == event.client_id).first()
        support_contact = db.query(User).filter(User.user_id == event.support_contact_id).first()

        table = Table(title=event.event_name, title_style="black on white", box=box.ROUNDED)
        table.add_column("Event ID", style="blue", no_wrap=True)
        table.add_column("Contract ID", style="blue")
        table.add_column("Client name", style="magenta")
        table.add_column("Client contact", style="purple")
        table.add_column("Start date", style="bright_blue")
        table.add_column("End date", style="bright_blue")
        table.add_column("Support contact", style="cyan")
        table.add_column("Location", style="bright_red")
        table.add_column("Attendees count", style="green")
        table.add_column("Notes", style="yellow")

        table.add_row(
            str(event.event_id), str(event.contract_id), client.full_name,
            (f"{client.email}, {client.phone}"), 
            event.event_start_date.strftime("%Y-%m-%d %H:%M"),
            event.event_end_date.strftime("%Y-%m-%d %H:%M"),
            f"{support_contact.first_name} {support_contact.last_name}",
            event.location, str(event.attendees_count), event.notes or "N/A"
        )
    
        console.print(table)
