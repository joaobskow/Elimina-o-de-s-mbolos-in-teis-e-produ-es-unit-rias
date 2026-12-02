"""
Simplificação de Gramáticas Livres de Contexto (GLC).

Ordem das etapas (a ordem importa!):
  1. Eliminar produções ε (vazias)
  2. Eliminar produções unitárias (A -> B)
  3. Eliminar símbolos inúteis:
       3a. não geradores (não derivam nenhuma cadeia de terminais)
       3b. inalcançáveis (não aparecem em nenhuma derivação a partir de S)

Representação: dict { 'S': [['a','S','b'], ['ε']], ... }
Cada produção é uma lista de símbolos. A lista ['ε'] representa a produção vazia.
Não-terminais: letras maiúsculas. Terminais: o resto.
"""
from itertools import combinations

EPS = "ε"


# ----------------------------------------------------------------------
# Leitura / escrita
# ----------------------------------------------------------------------
def parse(texto):
    """Converte o texto da entrada em uma gramática representada por dicionário.

    Cada linha contém um não-terminal à esquerda e alternativas à direita.
    O primeiro lado esquerdo define o símbolo inicial; cada alternativa vira
    uma lista de símbolos. Nesta versão, cada símbolo ocupa um caractere.
    """
    g = {}
    inicial = None
    for linha in texto.strip().splitlines():
        linha = linha.strip()
        if not linha:
            continue
        if "->" not in linha:
            raise ValueError(f"Linha inválida (falta '->'): {linha}")
        esq, dir_ = linha.split("->", 1)
        esq = esq.strip()
        if not (len(esq) == 1 and esq.isupper()):
            raise ValueError(f"Lado esquerdo deve ser um não-terminal (maiúscula): {esq}")
        if inicial is None:
            inicial = esq
        g.setdefault(esq, [])
        for alt in dir_.split("|"):
            alt = alt.strip().replace(" ", "")
            if alt in ("", "ε", "&", "epsilon"):
                prod = [EPS]
            else:
                prod = list(alt)
            if prod not in g[esq]:
                g[esq].append(prod)
    if inicial is None:
        raise ValueError("Gramática vazia.")
    return inicial, g


def formatar(inicial, g):
    """Converte a estrutura interna da gramática em texto legível.

    Coloca o símbolo inicial na primeira linha e ordena os demais
    não-terminais para que a apresentação do resultado seja previsível.
    """
    ordem = [inicial] + sorted(n for n in g if n != inicial)
    linhas = []
    for n in ordem:
        if n in g and g[n]:
            alts = " | ".join("".join(p) for p in g[n])
            linhas.append(f"{n} -> {alts}")
    return "\n".join(linhas)


def copia(g):
    """Cria uma cópia independente do dicionário e de suas produções."""
    return {n: [list(p) for p in ps] for n, ps in g.items()}


def eh_nt(s):
    """Retorna se um símbolo é um não-terminal de uma letra maiúscula."""
    return s.isupper() and len(s) == 1


# ----------------------------------------------------------------------
# 1) Produções ε
# ----------------------------------------------------------------------
def anulaveis(g):
    """Calcula por ponto fixo os não-terminais que podem derivar ε.

    Rodada 1: entram os que têm produção ε explícita (A -> ε).
    Rodadas seguintes: entram aqueles com alguma produção formada só por
    símbolos que já eram anuláveis na rodada anterior.
    Para quando uma rodada não descobre nada novo.
    Retorna o conjunto e o histórico das rodadas para a explicação visual.
    """
    A = set()
    rodada = 0
    historico = []
    while True:
        novos = []
        for n, ps in g.items():
            if n in A:
                continue
            for p in ps:
                if p == [EPS] or all(s in A for s in p):
                    novos.append(n)
                    break
        if not novos:
            break
        A.update(novos)
        rodada += 1
        historico.append((rodada, sorted(novos)))
    return A, historico


def eliminar_epsilon(inicial, g, passos):
    """Remove produções ε e cria variantes para omitir símbolos anuláveis.

    Registra as descobertas na lista ``passos``. Se o inicial era anulável,
    cria outro símbolo inicial para preservar a possibilidade de gerar ε.
    """
    g = copia(g)
    A, hist = anulaveis(g)
    for r, novos in hist:
        passos.append(f"Rodada {r}: passam a ser anuláveis {{{', '.join(novos)}}}")
    passos.append(f"Não-terminais anuláveis (derivam ε): {{{', '.join(sorted(A)) or '∅'}}}")

    nova = {}
    for n, ps in g.items():
        nova[n] = []
        for p in ps:
            if p == [EPS]:
                continue  # remove a produção vazia
            # posições de símbolos anuláveis nesta produção
            pos = [i for i, s in enumerate(p) if s in A]
            # gera todas as combinações de remover/manter cada símbolo anulável
            for k in range(len(pos) + 1):
                for rem in combinations(pos, k):
                    q = [s for i, s in enumerate(p) if i not in rem]
                    if q and q not in nova[n]:
                        nova[n].append(q)
                        if rem:
                            passos.append(f"  {n} -> {''.join(p)}  gera  {n} -> {''.join(q)}")
    if inicial in A:
        # S deriva ε: a linguagem contém ε, então criamos um novo inicial Z -> S | ε
        livre = next(c for c in "ZYXWVUTRQPONMLKJIHGFEDCBA" if c not in nova)
        nova[livre] = [[inicial], [EPS]]
        passos.append(
            f"{inicial} é anulável (ε ∈ L). Novo símbolo inicial {livre} -> {inicial} | ε"
        )
        inicial = livre
    return inicial, nova


# ----------------------------------------------------------------------
# 2) Produções unitárias
# ----------------------------------------------------------------------
def fecho_unitario(g):
    """Calcula, para cada não-terminal, o fecho de suas regras unitárias.

    Uma busca em largura segue regras do tipo A -> B. O conjunto inclui o
    próprio A e, portanto, também lida com ciclos unitários.
    """
    fecho = {}
    for a in g:
        f = {a}
        fila = [a]
        while fila:
            x = fila.pop(0)
            for p in g.get(x, []):
                if len(p) == 1 and eh_nt(p[0]) and p[0] not in f:
                    f.add(p[0])
                    fila.append(p[0])
        fecho[a] = f
    return fecho


def eliminar_unitarias(inicial, g, passos):
    """Substitui cadeias de regras unitárias por produções não unitárias.

    Para cada A, copia as produções não unitárias de todos os símbolos no
    fecho de A e omite todas as regras unitárias do resultado.
    """
    fecho = fecho_unitario(g)
    for a in sorted(fecho):
        passos.append(f"Fecho unitário de {a}: {{{', '.join(sorted(fecho[a]))}}}")

    nova = {}
    for a in g:
        nova[a] = []
        # a própria variável primeiro, depois o fecho em ordem alfabética
        # (um set não tem ordem fixa, e o resultado mudaria a cada execução)
        for b in [a] + sorted(fecho[a] - {a}):
            for p in g.get(b, []):
                if len(p) == 1 and eh_nt(p[0]):
                    continue  # ignora unitárias
                if p not in nova[a]:
                    nova[a].append(p)
                    if b != a:
                        passos.append(f"  {a} =>* {b} e {b} -> {''.join(p)}  ⇒  {a} -> {''.join(p)}")
    return inicial, nova


# ----------------------------------------------------------------------
# 3) Símbolos inúteis
# ----------------------------------------------------------------------
def geradores(g):
    """Encontra não-terminais capazes de gerar uma cadeia terminal.

    Em rodadas de ponto fixo, um símbolo torna-se gerador se tiver alguma
    produção composta apenas por terminais e não-terminais já geradores.
    Retorna o conjunto e o histórico das rodadas para a explicação visual.
    """
    G = set()
    mudou = True
    rodada = 0
    historico = []
    while mudou:
        mudou = False
        novos = []
        for n, ps in g.items():
            if n in G:
                continue
            for p in ps:
                if all((not eh_nt(s)) or s in G for s in p):
                    novos.append(n)
                    break
        if novos:
            G.update(novos)
            mudou = True
            rodada += 1
            historico.append((rodada, sorted(novos)))
    return G, historico


def eliminar_nao_geradores(inicial, g, passos):
    """Remove símbolos não geradores e regras que dependem deles."""
    G, hist = geradores(g)
    for r, novos in hist:
        passos.append(f"Rodada {r}: passam a ser geradores {{{', '.join(novos)}}}")
    removidos = sorted(set(g) - G)
    passos.append(f"Geradores: {{{', '.join(sorted(G)) or '∅'}}}")
    passos.append(f"Não geradores removidos: {{{', '.join(removidos) or '∅'}}}")
    nova = {}
    for n, ps in g.items():
        if n not in G:
            continue
        nova[n] = [p for p in ps if all((not eh_nt(s)) or s in G for s in p)]
    return inicial, nova


def alcancaveis(inicial, g):
    """Busca os não-terminais alcançáveis a partir do inicial (BFS)."""
    R = {inicial}
    fila = [inicial]
    ordem = [inicial]
    while fila:
        x = fila.pop(0)
        for p in g.get(x, []):
            for s in p:
                if eh_nt(s) and s not in R:
                    R.add(s)
                    fila.append(s)
                    ordem.append(s)
    return R, ordem


def eliminar_inalcancaveis(inicial, g, passos):
    """Descarta não-terminais fora das derivações possíveis do inicial.

    Se o inicial já foi removido por não ser gerador, registra que a
    linguagem é vazia e retorna uma gramática vazia.
    """
    if inicial not in g:
        passos.append("O símbolo inicial não gera nada: a linguagem é vazia.")
        return inicial, {}
    R, ordem = alcancaveis(inicial, g)
    passos.append(f"Alcançáveis a partir de {inicial} (em ordem de descoberta): {', '.join(ordem)}")
    removidos = sorted(set(g) - R)
    passos.append(f"Inalcançáveis removidos: {{{', '.join(removidos) or '∅'}}}")
    return inicial, {n: ps for n, ps in g.items() if n in R}


# ----------------------------------------------------------------------
# Pipeline completo — devolve a lista de etapas para a interface
# ----------------------------------------------------------------------
def simplificar(texto):
    """Executa o pipeline completo e devolve o histórico de cada etapa.

    A saída é uma lista de dicionários com ``titulo``, ``passos`` e
    ``gramatica``, consumida pela interface para permitir navegação didática.
    """
    inicial, g = parse(texto)
    etapas = [{"titulo": "Gramática original", "passos": [f"Símbolo inicial: {inicial}"],
               "gramatica": formatar(inicial, g)}]

    for titulo, func in [
        ("1. Eliminação de produções ε", eliminar_epsilon),
        ("2. Eliminação de produções unitárias", eliminar_unitarias),
        ("3a. Eliminação de símbolos não geradores", eliminar_nao_geradores),
        ("3b. Eliminação de símbolos inalcançáveis", eliminar_inalcancaveis),
    ]:
        passos = []
        inicial, g = func(inicial, g, passos)
        etapas.append({"titulo": titulo, "passos": passos, "gramatica": formatar(inicial, g)})
    return etapas
