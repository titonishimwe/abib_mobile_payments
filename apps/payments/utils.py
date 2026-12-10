import secrets


def generate_payment_reference():
    """
    Generate a unique-looking reference for a payment.

    Example:
    ABIB-A71C9D83E2F4B6A1
    """

    random_part = secrets.token_hex(8).upper()

    return f"ABIB-{random_part}"