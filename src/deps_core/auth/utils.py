import secrets


def generate_key() -> str:
    # Why 32 https://docs.python.org/3/library/secrets.html#how-many-bytes-should-tokens-use
    return secrets.token_hex(32)
