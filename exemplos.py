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

    "Por que a ordem importa": """S -> AB | a
A -> b""",

    "Linguagem vazia": """S -> aS | AS
A -> aA""",
}
