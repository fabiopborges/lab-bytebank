"""Regra de acesso (ver ADR-003): perfil -> níveis visíveis."""

NIVEIS = ("publico", "interno", "restrito")


def validar_perfil(perfil: object) -> str:
    """Perfil ausente ou inválido vira o mais restritivo."""
    return perfil if isinstance(perfil, str) and perfil in NIVEIS else "publico"


def niveis_visiveis(perfil: object) -> list[str]:
    return list(NIVEIS[: NIVEIS.index(validar_perfil(perfil)) + 1])
