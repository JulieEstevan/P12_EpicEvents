from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.table import Table
from rich import box
from sqlalchemy.exc import IntegrityError

from commands.general import prompt_required_input, get_current_user
from models.user import User
from models.client import Client
from models.contract import Contract
from models.event import Event
from database.database import get_db
from utils.validators import (
    validate_email,
    validate_string_length,
    validate_phone_number,
    validate_positive_amount,
    validate_positive_integer
)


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
        current_support_employee = db.query(User).filter(User.email == current_user['email']).first()
        support_contact_id = current_support_employee.user_id

        # Query events linked to the support contact
        events = db.query(Event).filter(Event.support_contact_id == support_contact_id).all()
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
        support_contact = db.query(User).filter(User.email == current_user['email']).first()
        support_contact_id = support_contact.user_id

        # Prompt for event ID to update
        event_id = prompt_required_input("Event ID", validate_positive_integer, "event_id", 0)
        event = db.query(Event).filter(Event.event_id == event_id, Event.support_contact_id == support_contact_id).first()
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

        # Update event instance
        event.event_name = event_name
        event.event_start_date = event_start_date
        event.event_end_date = event_end_date
        event.location = location
        event.attendees_count = attendees_count

        # Save to database
        try:
            db.commit()
            console.print(f"[green]Event '{event.event_name}' updated successfully![/green]")
        except IntegrityError as e:
            db.rollback()
            console.print(f"[red]Error:[/red] {e.orig}")
