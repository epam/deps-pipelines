import unicodedata


def to_ascii(text: str) -> str:
    return unicodedata.normalize("NFKD", text)
