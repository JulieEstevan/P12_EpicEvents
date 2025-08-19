from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.table import Table
from rich import box
from sqlalchemy.exc import IntegrityError
from datetime import datetime
import sentry_sdk

from models.user import User
from models.client import Client
from models.contract import Contract
from models.event import Event
from database.database import get_db
from utils.token import get_current_user
from utils.validators import (
    prompt_required_input,
    validate_email,
    validate_string_length,
    validate_phone_number,
    validate_positive_integer
)


console = Console()


class SalesCommand:
    def create_client():
        """Create a new client."""
        db = next(get_db())
        console.print(Panel("Create a New Client", title="Sales Command", box=box.ROUNDED))

        # Get current user and sales contact ID
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        print(f"Current Sales Contact: {current_user.first_name} {current_user.last_name}")

        # Prompt for client details
        console.print("[bold yellow]Enter Client Details:[/bold yellow]")
        name = prompt_required_input("Client Name", validate_string_length, "name", 100)
        email = prompt_required_input("Email", validate_email, "email", 120)
        phone = prompt_required_input("Phone", validate_phone_number, "phone", 20)
        company_name = prompt_required_input("Company Name", validate_string_length, "company_name", 100)

        # Create client instance
        new_client = Client(
            full_name=name,
            email=email.strip().lower(),
            phone=phone,
            company_name=company_name,
            sales_contact_id=current_user.user_id
        )

        # Save to database
        try:
            db.add(new_client)
            db.commit()
            console.print(f"[green]Client {new_client.full_name} created successfully![/green]")
            sentry_sdk.capture_message(
                f"Client {new_client.full_name} created by "
                f"{current_user.first_name} {current_user.last_name}")
        except IntegrityError as e:
            db.rollback()
            console.print(f"[red]Error:[/red] {e.orig}")

    def update_client():
        """Update an existing client linked to current user."""
        db = next(get_db())
        console.print(Panel("Update an Existing Client", title="Sales Command", box=box.ROUNDED))

        # Get current user and sales contact ID
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        print(f"Current Sales Contact: {current_user.first_name} {current_user.last_name}")

        # Prompt for client ID
        client_id = prompt_required_input("Client ID", validate_positive_integer, "client_id", 0)
        client = db.query(Client).filter(
            Client.client_id == client_id,
            Client.sales_contact_id == current_user.user_id).first()
        if not client:
            console.print(
                f"[red]Error:[/red] Client with ID {client_id} "
                f"not found or you do not have permission to update it.")
            return
        print(f"Updating client: {client.full_name}")

        # Prompt for client details
        console.print("[bold yellow]Enter New Client Details (leave blank to keep current):[/bold yellow]")
        name = Prompt.ask("Client Name", default=client.full_name)
        email = Prompt.ask("Email", default=client.email)
        phone = Prompt.ask("Phone", default=client.phone)
        company_name = Prompt.ask("Company Name", default=client.company_name)
        sales_contact_id = Prompt.ask("Sales Contact ID", default=client.sales_contact_id)

        # Update client instance
        client.full_name = name.strip().title()
        client.email = email.strip().lower()
        client.phone = phone
        client.company_name = company_name
        client.sales_contact_id = sales_contact_id

        # Save to database
        try:
            db.commit()
            console.print(f"[green]Client {client.full_name} updated successfully![/green]")
            sentry_sdk.capture_message(
                f"Client {client.full_name} updated by "
                f"{current_user.first_name} {current_user.last_name}")
        except IntegrityError as e:
            db.rollback()
            console.print(f"[red]Error:[/red] {e.orig}")

    def display_contracts_list():
        """Display contracts linked to the current user."""
        db = next(get_db())
        console.print(Panel("Contracts List", title="Sales Command", box=box.ROUNDED))

        # Get current user and sales contact ID
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        print(f"Current Sales Contact: {current_user.first_name} {current_user.last_name}")

        # Query contracts for the current sales contact
        contracts = db.query(Contract).filter(Contract.sales_contact_id == current_user.user_id).all()
        if not contracts:
            console.print("[yellow]No contracts found for the current user.[/yellow]")
            return

        # Create a table to display contracts
        console.print("[bold green]Contracts List:[/bold green]")
        table = Table(title="Contracts", box=box.ROUNDED)
        table.add_column("Contract ID", justify="center")
        table.add_column("Client Name", justify="left")
        table.add_column("Total amount", justify="right")
        table.add_column("Remaining amount", justify="right")
        table.add_column("Created At", justify="center")
        table.add_column("Status", justify="center")

        # Populate the table with contract data
        for contract in contracts:
            client = db.query(Client).filter(Client.client_id == contract.client_id).first()
            if client:
                table.add_row(
                    str(contract.contract_id),
                    client.full_name,
                    f"${contract.total_amount:,.2f}",
                    f"${contract.remaining_amount:,.2f}",
                    contract.date_created.strftime("%Y-%m-%d %H:%M:%S"),
                    "Signed" if contract.is_signed else "Unsigned"
                )
            else:
                print(f"[red]Error:[/red] No client found for contract ID {contract.contract_id}.")

        console.print(table)

    def update_contract():
        """Update an existing contract linked to current user."""
        db = next(get_db())
        console.print(Panel("Update an Existing Contract", title="Sales Command", box=box.ROUNDED))

        # Get current user and sales contact ID
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        print(f"Current Sales Contact: {current_user.first_name} {current_user.last_name}")

        # Prompt for contract ID
        contract_id = prompt_required_input("Contract ID", validate_positive_integer, "contract_id", 0)
        contract = db.query(Contract).filter(
            Contract.contract_id == contract_id,
            Contract.sales_contact_id == current_user.user_id).first()
        if not contract:
            console.print(
                f"[red]Error:[/red] Contract with ID {contract_id} "
                f"not found or you do not have permission to update it.")
            return
        client = db.query(Client).filter(Client.client_id == contract.client_id).first()
        print(f"Updating contract for client: {client.full_name}")

        # Prompt for contract details
        console.print("[bold yellow]Enter New Contract Details (leave blank to keep current):[/bold yellow]")
        total_amount = Prompt.ask("Total Amount", default=str(contract.total_amount))
        remaining_amount = Prompt.ask("Remaining Amount", default=str(contract.remaining_amount))
        if float(remaining_amount) > float(total_amount):
            console.print("[red]Error:[/red] Remaining amount cannot be greater than total amount.")
            return
        is_signed = Prompt.ask("Is the contract signed? (yes/no)", choices=["yes", "no"]).strip().lower()
        is_signed = True if is_signed == "yes" else False
        sales_contact_id = Prompt.ask("[bold yellow]Sales Contact ID[/bold yellow]", default=contract.sales_contact_id)
        sales_contact = db.query(User).filter(User.user_id == sales_contact_id).first()
        if not sales_contact:
            console.print(f"[red]Error:[/red] No sales contact found with ID {sales_contact_id}.")
            return

        # Update contract instance
        contract.total_amount = total_amount
        contract.remaining_amount = remaining_amount
        contract.is_signed = is_signed
        contract.sales_contact_id = sales_contact.user_id

        # Save to database
        try:
            db.commit()
            console.print(
                f"[green]Contract {contract.contract_id} for client "
                f"{client.full_name} updated successfully![/green]")
            sentry_sdk.capture_message(
                f"Contract (ID : {contract.contract_id}) for client "
                f"{client.full_name} updated by {current_user.first_name} {current_user.last_name}")
        except IntegrityError as e:
            db.rollback()
            console.print(f"[red]Error:[/red] {e.orig}")

    def create_event():
        """Create a new event linked to a client of the current user."""
        db = next(get_db())
        console.print(Panel("Create a New Event", title="Sales Command", box=box.ROUNDED))

        # Get current user and sales contact ID
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        print(f"Current Sales Contact: {current_user.first_name} {current_user.last_name}")

        # Prompt for client ID
        client_id = prompt_required_input("Client ID", validate_positive_integer, "client_id", 0)
        client = db.query(Client).filter(
            Client.client_id == client_id,
            Client.sales_contact_id == current_user.user_id).first()
        if not client:
            console.print(
                f"[red]Error:[/red] Client with ID {client_id} "
                f"not found or you do not have permission to create an event for it.")
            return
        print(f"Creating event for client: {client.full_name}")

        # Prompt for event details
        event_name = prompt_required_input("Event Name", validate_string_length, "event_name", 100)
        location = prompt_required_input("Location", validate_string_length, "location", 200)
        attendees_count = prompt_required_input("Attendees Count", validate_positive_integer, "attendees_count", 0)
        event_start_date = Prompt.ask("Event Start Date (YYYY-MM-DD)")
        event_end_date = Prompt.ask("Event End Date (YYYY-MM-DD)")
        notes = Prompt.ask("Notes", default="")
        if len(notes) > 1000:
            console.print("[red]Error:[/red] Notes cannot exceed 1000 characters.")
            return
        contract = db.query(Contract).filter(Contract.client_id == client.client_id).first()
        if not contract:
            console.print(f"[red]Error:[/red] No contract found for client {client.full_name}.")
            return
        support_contact_id = Prompt.ask("Support Contact ID", default=None)
        if support_contact_id:
            support_contact = db.query(User).filter(User.user_id == support_contact_id).first()
            if not support_contact:
                console.print(f"[red]Error:[/red] No support contact found with ID {support_contact_id}.")
                return
        print(f"Support Contact: {support_contact.first_name} {support_contact.last_name}")

        # Create event instance
        new_event = Event(
            event_name=event_name.strip(),
            event_start_date=datetime.strptime(event_start_date, "%Y-%m-%d").date(),
            event_end_date=datetime.strptime(event_end_date, "%Y-%m-%d").date(),
            location=location.strip(),
            attendees_count=attendees_count,
            notes=notes.strip(),
            client_id=client.client_id,
            contract_id=contract.contract_id,
            support_contact_id=support_contact.user_id
        )

        # Save to database
        try:
            db.add(new_event)
            db.commit()
            console.print(f"[green]Event '{event_name}' for client {client.full_name} created successfully ![/green]")
            sentry_sdk.capture_message(
                f"New event '{event_name}' for client {client.full_name} "
                f"created by {current_user.first_name} {current_user.last_name}")
        except IntegrityError as e:
            db.rollback()
            console.print(f"[red]Error:[/red] {e.orig}")
