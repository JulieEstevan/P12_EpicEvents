from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.table import Table
from rich import box
from sqlalchemy.exc import IntegrityError
import sentry_sdk

from models.user import User
from models.client import Client
from models.contract import Contract
from models.event import Event
from database.database import get_db
from utils.token import get_current_user
from utils.validators import validate_positive_integer, prompt_required_input


console = Console()

class SupportCommand:
    """Support command class for handling support-related operations."""

    def display_events_list():
        """List all events linked to current user."""
        db = next(get_db())
        console.print(Panel("List Events", title="Support Command", box=box.ROUNDED))

        # Get current user
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        

        # Query events linked to the support contact
        events = db.query(Event).filter(Event.support_contact_id == current_user.user_id).all()
        if not events:
            console.print("[yellow]No events found for the current user.[/yellow]")
            return

        # Display events in a table
        table = Table(title="Events List")
        table.add_column("Event ID", justify="center", style="cyan")
        table.add_column("Event Name", style="magenta")
        table.add_column("Client Name", style="green")
        table.add_column("Start Date", justify="center", style="blue")
        table.add_column("End Date", justify="center", style="blue")

        # Populate the table with event data
        console.print(f"[bold yellow]Total Events: {len(events)}[/bold yellow]")
        for event in events:
            table.add_row(
                str(event.event_id),
                event.event_name,
                event.client.full_name,
                event.event_start_date.strftime("%Y-%m-%d %H:%M"),
                event.event_end_date.strftime("%Y-%m-%d %H:%M")
            )

        console.print(table)
    
    def update_event():
        """Update an existing event linked to current user."""
        db = next(get_db())
        console.print(Panel("Update Event", title="Support Command", box=box.ROUNDED))

        # Get current user
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        

        # Prompt for event ID to update
        event_id = prompt_required_input("Event ID", validate_positive_integer, "event_id", 0)
        event = db.query(Event).filter(Event.event_id == event_id, Event.support_contact_id == current_user.user_id).first()
        if not event:
            console.print(f"[red]Error:[/red] No event found with ID {event_id} linked to the current user.")
            return
        console.print(f"Updating event: {event.event_name} for client {event.client.full_name}")

        # Prompt for new event details
        console.print("[bold yellow]Enter New Event Details (leave blank to keep current):[/bold yellow]")
        event_name = Prompt.ask("Event Name", default=event.event_name)
        event_start_date = Prompt.ask("Event Start Date (YYYY-MM-DD HH:MM)", default=event.event_start_date.strftime("%Y-%m-%d %H:%M"))
        event_end_date = Prompt.ask("Event End Date (YYYY-MM-DD HH:MM)", default=event.event_end_date.strftime("%Y-%m-%d %H:%M"))
        location = Prompt.ask("Location", default=event.location)
        attendees_count = Prompt.ask("Attendees Count", default=event.attendees_count)
        if attendees_count < 0:
            console.print("[red]Error:[/red] Attendees count cannot be negative.")
            return
        notes = Prompt.ask("Notes", default=event.notes)
        client_id = Prompt.ask("Client ID", default=event.client_id)
        client = db.query(Client).filter(Client.client_id == client_id)
        if not client:
            console.print(f"[red]Error:[/red] No client found with ID {client_id}.")
            return
        contract_id = Prompt.ask("Contract ID", default=event.contract_id)
        contract = db.query(Contract).filter(Contract.contract_id == contract_id)
        if not contract:
            console.print(f"[red]Error:[/red] No contract found with ID {contract_id}.")
            return
        support_contact_id = Prompt.ask("Support Contact ID", default=event.support_contact_id)
        support_contact = db.query(User).filter(User.user_id == support_contact_id).first()
        if not support_contact:
            console.print(f"[red]Error:[/red] No support contact found with ID {support_contact_id}.")
            return

        # Update event instance
        event.event_name = event_name
        event.event_start_date = event_start_date
        event.event_end_date = event_end_date
        event.location = location
        event.attendees_count = attendees_count
        event.notes = notes
        event.client_id = client_id
        event.contract_id = contract_id
        event.support_contact_id = support_contact_id

        # Save to database
        try:
            db.commit()
            console.print(f"[green]Event '{event.event_name}' updated successfully![/green]")
            sentry_sdk.capture_message(f"Event '{event.event_name}' updated by {current_user.first_name} {current_user.last_name}")
        except IntegrityError as e:
            db.rollback()
            console.print(f"[red]Error:[/red] {e.orig}")
