import sys
from time import sleep

# ──────────────────────────────────────────────
# UTILITÁRIOS DE IO
# ──────────────────────────────────────────────
def digitar(texto: str, velocidade: float = 0.02) -> None:
    for char in texto:
        sys.stdout.write(char)
        sys.stdout.flush()
        sleep(velocidade)
    print()


def formatar_dinheiro(valor: int) -> str:
    if valor >= 1_000_000:
        return f"${valor / 1_000_000:.1f}M"
    if valor >= 1_000:
        return f"${valor / 1_000:.0f}K"
    return f"${valor}"


def separador(char: str = "=", largura: int = 60) -> None:
    print(char * largura)