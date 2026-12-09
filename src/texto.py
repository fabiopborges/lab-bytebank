import unicodedata


def normalizar(texto: str) -> str:
    """Minúsculas e sem acentos, para regras por palavra-chave."""
    decomposto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in decomposto if not unicodedata.combining(c))
