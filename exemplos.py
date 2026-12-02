"""
Gramáticas de exemplo usadas na interface (lista "Carregar exemplo").

Para adicionar um exemplo novo, basta incluir mais um item no dicionário:
a chave é o nome que aparece na lista e o valor é a gramática.
"""

EXEMPLOS = {
    "Geral (passa por todas as etapas)": """S -> aAb | B | ε
A -> aA | ε
B -> C | b
C -> cC
D -> d""",

    "Produções ε: a^n b^n": """S -> aSb | ε""",

    "Produções ε: várias anuláveis": """S -> ABC | a
A -> aA | ε
B -> bB | ε
C -> c | ε""",

    "Unitárias: expressões aritméticas": """E -> E+T | T
T -> T*F | F
F -> (E) | a""",

    "Unitárias: ciclo S -> A -> B -> S": """S -> A | a
A -> B | b
B -> S | c""",

    "Símbolos inúteis": """S -> AB | a | aC
A -> b
C -> cE | c
D -> d
E -> eE""",

    "Por que a ordem importa": """S -> AB | a
A -> b""",

    "Linguagem vazia": """S -> aS | AS
A -> aA""",
}
