from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.table import Table
from rich import box
from sqlalchemy.exc import IntegrityError
from getpass_asterisk.getpass_asterisk import getpass_asterisk as getpass
import sentry_sdk

from models.user import User, UserRole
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
    validate_positive_amount,
    validate_positive_integer
)


console = Console()


class ManagementCommand:
    def create_employee():
        """Create a new employee."""
        db = next(get_db())
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        console.print(Panel("Create a New Employee", title="Management Command", box=box.ROUNDED))

        # Prompt for employee details
        console.print("[bold yellow]Enter Employee Details:[/bold yellow]")
        first_name = prompt_required_input("First Name", validate_string_length, "first_name", 50)
        last_name = prompt_required_input("Last Name", validate_string_length, "last_name", 50)
        email = prompt_required_input("Email", validate_email, "email", 120)
        phone = prompt_required_input("Phone", validate_phone_number, "phone", 20)
        role = Prompt.ask(
            "[bold yellow]Role[/bold yellow] (SALES, SUPPORT, MANAGEMENT)",
            choices=[role.value for role in UserRole]
        ).strip().upper()

        # Validate password
        password = getpass("Set Password:")
        confirm_password = getpass("Confirm Password:")
        if password != confirm_password:
            console.print("[red]Error:[/red] Passwords do not match. Please try again.")
            return

        # Create user instance
        new_user = User(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            role=UserRole(role),
        )
        new_user.set_password(password)

        # Save to database
        try:
            db.add(new_user)
            db.commit()
            console.print(f"[green]Employee {first_name} {last_name} created successfully![/green]")
            sentry_sdk.capture_message(
                f"New employee {first_name} {last_name} "
                f"created by {current_user.first_name} {current_user.last_name}")
        except IntegrityError as e:
            db.rollback()
            console.print(f"[red]Error:[/red] {e.orig}")

    def update_employee():
        """Update an existing employee."""
        db = next(get_db())
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        console.print(Panel("Update Employee", title="Management Command", box=box.ROUNDED))

        # Prompt for employee email to update
        console.print("[bold yellow]Enter Employee Email to Update:[/bold yellow]")
        id = prompt_required_input("Employee ID", validate_positive_integer, "employee_id", 0)
        user = db.query(User).filter(User.user_id == id).first()
        if not user:
            console.print(f"[red]Error:[/red] No employee found with ID {id}.")
            return
        console.print(f"Updating employee: {user.first_name} {user.last_name}")

        # Prompt for new details
        console.print("[bold yellow]Enter New Details (leave blank to keep current):[/bold yellow]")
        first_name = Prompt.ask("[bold yellow]First Name[/bold yellow]", default=user.first_name)
        last_name = Prompt.ask("[bold yellow]Last Name[/bold yellow]", default=user.last_name)
        email = Prompt.ask("[bold yellow]Email[/bold yellow]", default=user.email).strip().lower()
        phone = Prompt.ask("[bold yellow]Phone[/bold yellow]", default=user.phone)
        role = Prompt.ask(
            "[bold yellow]Role[/bold yellow] (SALES, SUPPORT, MANAGEMENT)",
            choices=[role.value for role in UserRole],
            default=user.role.value
        ).strip().upper()

        # Update user instance
        user.first_name = first_name
        user.last_name = last_name
        user.phone = phone
        user.email = email
        user.role = UserRole(role)

        # Save to database
        try:
            db.commit()
            console.print(f"[green]Employee {user.first_name} {user.last_name} updated successfully![/green]")
            sentry_sdk.capture_message(
                f"Employee {user.first_name} {user.last_name} "
                f"updated by {current_user.first_name} {current_user.last_name}")
        except IntegrityError as e:
            db.rollback()
            console.print(f"[red]Error:[/red] {e.orig}")

    def delete_employee():
        """Delete an existing employee."""
        db = next(get_db())
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        console.print(Panel("Delete Employee", title="Management Command", box=box.ROUNDED))

        # Prompt for employee email to delete
        console.print("[bold yellow]Enter Employee Email to Delete:[/bold yellow]")
        id = prompt_required_input("Employee ID", validate_positive_integer, "employee_id", 0)
        user = db.query(User).filter(User.user_id == id).first()
        if not user:
            console.print(f"[red]Error:[/red] No employee found with ID {id}.")
            return
        console.print(f"Deleting employee: {user.first_name} {user.last_name}")

        # Confirm deletion
        console.print("[bold red]Warning:[/bold red] This action cannot be undone.")
        confirm = Prompt.ask(
            f"Are you sure you want to delete {user.first_name} "
            f"{user.last_name}? (yes/no)", choices=["yes", "no"])
        if confirm.lower() == "yes":
            db.delete(user)
            db.commit()
            console.print(f"[green]Employee {user.first_name} {user.last_name} deleted successfully![/green]")
            sentry_sdk.capture_message(
                f"Employee {user.first_name} {user.last_name} "
                f"deleted by {current_user.first_name} {current_user.last_name}")
        else:
            console.print("[yellow]Deletion cancelled.[/yellow]")

    def display_employees():
        """Display all employees."""
        db = next(get_db())
        console.print(Panel("Employees List", title="Management Command", box=box.ROUNDED))

        # Query all employees except admin
        employees = db.query(User).filter(User.role != UserRole.ADMIN).all()
        if not employees:
            console.print("[red]No employees found.[/red]")
            return

        # Create a table to display employees
        table = Table(title="Employees", box=box.ROUNDED)
        table.add_column("First Name", justify="left")
        table.add_column("Last Name", justify="left")
        table.add_column("Email", justify="left")
        table.add_column("Phone", justify="left")
        table.add_column("Role", justify="left")

        # Add rows to the table
        for employee in employees:
            table.add_row(
                employee.first_name,
                employee.last_name,
                employee.email,
                employee.phone,
                employee.role.value
            )

        console.print(table)

    def create_contract():
        """Create a new contract."""
        db = next(get_db())
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        console.print(Panel("Create a New Contract", title="Management Command", box=box.ROUNDED))

        # Prompt for client ID
        client_id = prompt_required_input("Client ID", validate_positive_integer, "client_id", 0)
        client = db.query(Client).filter(Client.client_id == client_id).first()
        if not client:
            console.print(f"[red]Error:[/red] No client found with ID {client_id}.")
            return
        console.print(f"Creating contract for client: {client.full_name}")

        # Get sales contact ID
        sales_contact = db.query(User).filter(User.user_id == client.sales_contact_id).first()
        if not sales_contact:
            console.print(f"[red]Error:[/red] No sales contact found for client {client.full_name}.")
            return
        sales_contact_id = sales_contact.user_id
        console.print(f"Sales contact: {sales_contact.first_name} {sales_contact.last_name}")

        # Prompt for contract details
        console.print("[bold yellow]Enter Contract Details:[/bold yellow]")
        total_amount = prompt_required_input("Total Amount", validate_positive_amount, "total_amount", 0)
        remaining_amount = prompt_required_input("Remaining Amount", validate_positive_amount, "remaining_amount", 0)
        if float(remaining_amount) > float(total_amount):
            console.print("[red]Error:[/red] Remaining amount cannot be greater than total amount.")
            return
        is_signed = Prompt.ask("Is the contract signed? (yes/no)", choices=["yes", "no"]).strip().lower()
        is_signed = True if is_signed == "yes" else False

        # Create contract instance
        new_contract = Contract(
            total_amount=total_amount,
            remaining_amount=remaining_amount,
            is_signed=is_signed,
            client_id=client.client_id,
            sales_contact_id=sales_contact_id
        )

        # Save to database
        db.add(new_contract)
        try:
            db.commit()
            console.print(f"[green]Contract created successfully for client {client.full_name}![/green]")
            sentry_sdk.capture_message(
                f"New contract (ID : {new_contract.contract_id}) for client "
                f"{client.full_name} created by {current_user.first_name} {current_user.last_name}")
        except IntegrityError as e:
            db.rollback()
            console.print(f"[red]Error:[/red] {e.orig}")

    def update_contract():
        """Update an existing contract."""
        db = next(get_db())
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        console.print(Panel("Update Contract", title="Management Command", box=box.ROUNDED))

        # Prompt for contract ID to update
        contract_id = prompt_required_input("Contract ID", validate_positive_integer, "contract_id", 0)
        contract = db.query(Contract).filter(Contract.contract_id == contract_id).first()
        if not contract:
            console.print(f"[red]Error:[/red] No contract found with ID {contract_id}.")
            return
        console.print(f"Updating contract: {contract.contract_id} for client {contract.client.full_name}")

        # Prompt for new contract details
        console.print("[bold yellow]Enter New Contract Details (leave blank to keep current):[/bold yellow]")
        total_amount = Prompt.ask("[bold yellow]Total Amount[/bold yellow]", default=contract.total_amount)
        remaining_amount = Prompt.ask("[bold yellow]Remaining Amount[/bold yellow]", default=contract.remaining_amount)
        if float(remaining_amount) > float(total_amount):
            console.print("[red]Error:[/red] Remaining amount cannot be greater than total amount.")
            return
        is_signed = Prompt.ask("Is the contract signed? (yes/no)", choices=["yes", "no"]).strip().lower()
        is_signed = True if is_signed == "yes" else False
        client_id = Prompt.ask("[bold yellow]Client ID[/bold yellow]", default=contract.client_id)
        client = db.query(Client).filter(Client.client_id == client_id).first()
        if not client:
            console.print(f"[red]Error:[/red] No client found with ID {client_id}.")
            return
        sales_contact_id = Prompt.ask("[bold yellow]Sales Contact ID[/bold yellow]", default=contract.sales_contact_id)
        sales_contact = db.query(User).filter(User.user_id == sales_contact_id).first()
        if not sales_contact:
            console.print(f"[red]Error:[/red] No sales contact found with ID {sales_contact_id}.")
            return

        # Update contract instance
        contract.total_amount = total_amount
        contract.remaining_amount = remaining_amount
        contract.is_signed = is_signed
        contract.client_id = client.client_id
        contract.sales_contact_id = sales_contact.user_id

        # Save to database
        try:
            db.commit()
            console.print(
                f"[green]Contract {contract.contract_id} "
                f"for client {client.full_name} updated successfully![/green]")
            sentry_sdk.capture_message(
                f"Contract (ID : {contract.contract_id}) for client "
                f"{client.full_name} updated by {current_user.first_name} {current_user.last_name}")
        except IntegrityError as e:
            db.rollback()
            console.print(f"[red]Error:[/red] {e.orig}")

    def display_events_with_no_support():
        """Display events that do not have a support contact assigned."""
        db = next(get_db())
        console.print(Panel("Events Without Support Contact", title="Management Command", box=box.ROUNDED))

        # Query events without support contact
        events = db.query(Event).filter(Event.support_contact_id.is_(None)).all()
        if not events:
            console.print("[red]No events found without a support contact.[/red]")
            return

        # Create a table to display events
        table = Table(title="Events Without Support Contact", box=box.ROUNDED)
        table.add_column("Event ID", justify="left")
        table.add_column("Event Name", justify="left")
        table.add_column("Client Name", justify="left")
        table.add_column("Start Date", justify="left")
        table.add_column("End Date", justify="left")

    def update_event():
        """Update the support contact for an event."""
        db = next(get_db())
        current_user = get_current_user()
        if not current_user:
            console.print("[red]Error:[/red] No user is currently logged in.")
            return
        console.print(Panel("Update Event", title="Management Command", box=box.ROUNDED))

        # Prompt for event ID to update
        event_id = prompt_required_input("Event ID", validate_positive_integer, "event_id", 0)
        event = db.query(Event).filter(Event.event_id == event_id).first()
        if not event:
            console.print(f"[red]Error:[/red] No event found with ID {event_id}.")
            return
        console.print(f"Updating event: {event.event_name} for client {event.client.full_name}")

        # Prompt for new support contact
        console.print("[bold yellow]Enter New Support Contact (leave blank to keep current):[/bold yellow]")
        support_contact_id = Prompt.ask("Support Contact", default=event.support_contact_id)
        support_contact = db.query(User).filter(User.user_id == support_contact_id).first()
        if not support_contact:
            console.print(f"[red]Error:[/red] No user found with ID {support_contact_id}.")
            return

        # Update event instance
        event.support_contact_id = support_contact.user_id

        # Save to database
        try:
            db.commit()
            console.print(f"[green]Event {event.event_name} updated successfully![/green]")
            sentry_sdk.capture_message(
                f"Event {event.event_name} updated by "
                f"{current_user.first_name} {current_user.last_name}")
        except IntegrityError as e:
            db.rollback()
            console.print(f"[red]Error:[/red] {e.orig}")
