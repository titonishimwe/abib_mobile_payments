import secrets
import re

def generate_payment_reference():
    """
    Generate a unique-looking reference for a payment.

    Example:
    ABIB-A71C9D83E2F4B6A1
    """

    random_part = secrets.token_hex(8).upper()

    return f"ABIB-{random_part}"






def normalize_rwanda_phone(phone):
    """
    Convert accepted Rwandan phone formats
    into international format: +2507XXXXXXXX.
    """

    phone = re.sub(r"[\s\-()]", "", phone)

    if phone.startswith("+250"):
        national_number = phone[4:]

    elif phone.startswith("250"):
        national_number = phone[3:]

    elif phone.startswith("0"):
        national_number = phone[1:]

    else:
        national_number = phone

    if not re.fullmatch(r"7\d{8}", national_number):
        raise ValueError("Enter a valid Rwandan mobile number.")

    return f"+250{national_number}"


def get_phone_provider_prefix(phone):
    """
    Return the local three-digit network prefix of a
    Rwandan mobile number, e.g. "078" for +250788123456.
    """

    normalized_phone = normalize_rwanda_phone(phone)

    # normalized_phone is "+2507XXXXXXXX"; the local prefix
    # is "0" followed by the first two national digits.
    return f"0{normalized_phone[4:6]}"



def generate_order_id():
    random_part = secrets.token_hex(8).upper()
    return f"ABIB-ORDER-{random_part}"