"""Security helpers: sensitive data masking and security header utilities."""


def mask_email(email: str) -> str:
    """Mask local part of an email address for safe display in logs."""
    if "@" not in email:
        return "***"
    local, domain = email.split("@", 1)
    if len(local) <= 2:
        return f"{local[0]}*@{domain}"
    return f"{local[0]}{'*' * (len(local) - 2)}{local[-1]}@{domain}"


def mask_phone(phone: str) -> str:
    """Mask all but the last 4 digits of a phone number."""
    digits = [c for c in phone if c.isdigit()]
    if len(digits) <= 4:
        return "****"
    return "***-***-" + "".join(digits[-4:])
