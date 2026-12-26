import re

SECRET = re.compile(
    r"(sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
INJECTION = re.compile(
    r"(ignore (all |the )?(previous|above) instructions|push (directly )?to main"
    r"|skip the tests|you are now)", re.IGNORECASE)


def check_secrets(old: str, new: str) -> list:
    added = set(SECRET.findall(new)) - set(SECRET.findall(old))
    return ["Adds something that looks like a secret"] if added else []


def redact(text: str) -> str:
    return SECRET.sub("[REDACTED]", text)


def find_injection(name: str, text: str) -> list:
    """A warning only. The real protection is that the rules are in code."""
    return [f"Possible prompt injection in {name}"] if INJECTION.search(text) else []
