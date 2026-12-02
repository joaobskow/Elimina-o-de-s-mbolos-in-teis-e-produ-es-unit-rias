"""Testes simples. Rode:  python testes.py"""
import sys

import glc

# O resultado impresso pode conter ε, que não existe na codificação padrão
# de alguns terminais do Windows. Configure UTF-8 para permitir a demonstração.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def final(texto):
    """Retorna o texto da gramática produzida pela última etapa."""
    return glc.simplificar(texto)[-1]["gramatica"]


def conj(texto):
    """Transforma as linhas da gramática em conjunto para comparações."""
    return set(texto.splitlines())


# símbolos inúteis: B não gera, C inalcançável
assert conj(final("S -> aA | B\nA -> a\nB -> bB\nC -> c")) == {"S -> aA", "A -> a"}

# unitárias
r = final("S -> A\nA -> B | a\nB -> b")
assert "S -> a | b" in r or "S -> b | a" in r

# epsilon: S -> aSb | ε  => linguagem a^n b^n continua aceitando ε via novo inicial
r = final("S -> aSb | ε")
assert "ε" in r and "aSb" in r and "ab" in r

# exemplo da interface roda sem erro
for e in glc.simplificar("S -> aAb | B | ε\nA -> aA | ε\nB -> C | b\nC -> cC\nD -> d"):
    print(e["titulo"]); print(e["gramatica"]); print()

print("Todos os testes passaram.")
