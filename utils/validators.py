import re
from rich.console import Console
from rich.prompt import Prompt


console = Console()


def prompt_required_input(prompt_message, validators, field_name, max_length) -> str:
    """Prompt the user for input and validate that it is not empty."""
    while True:
        user_input = Prompt.ask(f"[bold yellow]{prompt_message}[/bold yellow]").strip()
        try:
            validators(user_input, field_name, max_length)
            return user_input
        except ValueError as e:
            console.print(f"[red]Error:[/red] {e}")
            continue


def validate_email(address, field_name="email", max_length=120):
    """Validate that the email address is in a valid format and not too long."""
    if not re.match(r"[^@]+@[^@]+\.[^@]+", address):
        raise ValueError("Invalid email format")
    if len(address) > max_length:
        raise ValueError(f"{field_name} address is too long, maximum length is {max_length} characters")
    return address


def validate_string_length(value, field_name, max_length):
    """Validate that the string is not empty and does not exceed the maximum length."""
    if len(value) > max_length:
        raise ValueError(
            f"{field_name} is too long, maximum length is {max_length} characters"
        )
    if not value.strip():
        raise ValueError(f"{field_name} cannot be empty")
    return value


def validate_phone_number(number, field_name="phone", max_length=20):
    """Validate that the phone number is in a valid format and not too long."""
    if len(number) > max_length:
        raise ValueError(f"{field_name} number is too long, maximum length is {max_length} characters")
    if not re.match(r"^\+?[0-9\s\-()]+$", number):
        raise ValueError("Invalid phone number format")
    return number


def validate_positive_amount(value, field_name, number=0):
    """Validate that the value is a positive number."""
    if float(value) < number:
        raise ValueError(f"{field_name} amount must be a positive")
    return value


def validate_positive_integer(value, field_name, number=0):
    """Validate that the value is a positive integer."""
    if int(value) < number:
        raise ValueError(f"{field_name} value must be a positive")
    return value
