# Simplificador de Gramáticas Livres de Contexto

> Aplicação acadêmica em Python para demonstrar a simplificação de GLCs, com interface gráfica e visualização das etapas.

<p align="center">
  <strong>Python 3 · Tkinter · Linguagens Formais e Compiladores</strong>
</p>

## Índice

- [Sobre](#sobre)
- [Começar](#começar)
- [Exemplo](#exemplo)
- [Como funciona](#como-funciona)
- [Guia de funções](#guia-de-funções)
- [Estrutura](#estrutura)
- [Complexidade](#complexidade)
- [Limitações](#limitações)
- [Testes](#testes)

## Sobre

O Simplificador de GLC recebe uma gramática, aplica transformações para remover produções e símbolos desnecessários e mostra o resultado de cada etapa. A interface apresenta explicações textuais para ajudar a acompanhar o algoritmo.

Projeto acadêmico da disciplina **Linguagens Formais e Compiladores (UNISC)**. Os algoritmos de simplificação são implementados neste projeto, sem bibliotecas externas para manipular gramáticas.

## Começar

**Requisito:** Python 3. A interface utiliza Tkinter, normalmente incluído nas distribuições padrão do Python.

No diretório do projeto, execute:

~~~bash
python app.py
~~~

Digite uma produção por linha (ou escolha uma gramática pronta em **Carregar exemplo**), clique em **Executar algoritmo** e navegue usando **Anterior** e **Próxima**. Em cada etapa, a gramática mostra em **verde** as produções criadas e, abaixo, em **vermelho riscado**, as produções removidas em relação à etapa anterior. Para executar os testes:

~~~bash
python testes.py
~~~

## Exemplo

### Entrada

~~~text
S -> aAb | B | ε
A -> aA | ε
B -> C | b
C -> cC
D -> d
~~~

### Resultado simplificado

~~~text
Z -> b | ε | aAb | ab
A -> aA | a
~~~

Neste caso, S é anulável, C não é gerador e D é inalcançável. A aplicação também mostra as gramáticas intermediárias.

## Como funciona

O objetivo é obter uma gramática equivalente — que gere a mesma linguagem — removendo:

1. **Produções ε:** encontra os não-terminais anuláveis, cria variantes removendo ocorrências anuláveis e elimina as produções vazias. Se o inicial for anulável, um novo símbolo inicial preserva ε.
2. **Produções unitárias:** calcula o fecho das regras A → B, copia as produções não unitárias alcançáveis e remove as unitárias. O fecho também trata ciclos.
3. **Não geradores:** identifica por ponto fixo as variáveis que derivam cadeias de terminais e remove as demais, junto das produções que dependem delas.
4. **Inalcançáveis:** faz uma busca em largura desde o símbolo inicial e remove as variáveis não visitadas.

### Por que esta ordem?

~~~text
ε → unitárias → não geradores → inalcançáveis
~~~

A eliminação de ε pode criar novas produções unitárias, então as regras unitárias são removidas em seguida. Depois, eliminamos os símbolos que não derivam cadeias terminais. Por fim, uma busca a partir do inicial identifica os símbolos restantes que não podem ser usados. Assim, cada etapa considera as consequências das transformações anteriores.

### Formato da entrada

- Uma produção por linha, por exemplo: S → aSb | A | ε.
- A primeira linha válida define o símbolo inicial.
- Não-terminais são uma única letra maiúscula; os demais caracteres são terminais.
- ε, & ou epsilon representam a produção vazia.
- Espaços nos lados direitos são ignorados.

## Guia de funções

As docstrings correspondentes também estão junto das funções no código. As frases abaixo servem como roteiro para a apresentação.

<details>
<summary><strong>glc.py — leitura e representação</strong></summary>

| Função | Responsabilidade | Como explicar |
| --- | --- | --- |
| parse(texto) | Lê a gramática e cria sua representação interna. | “Convertemos o texto em dados que os algoritmos conseguem percorrer.” |
| formatar(inicial, g) | Converte a estrutura interna em texto legível. | “Reconstruímos a gramática para mostrar o resultado de cada etapa.” |
| copia(g) | Copia o dicionário e as listas de produções. | “Cada etapa pode transformar os dados sem alterar a gramática recebida.” |
| eh_nt(s) | Reconhece um não-terminal conforme a convenção do projeto. | “Uma letra maiúscula representa uma variável da gramática.” |

</details>

<details>
<summary><strong>glc.py — algoritmos</strong></summary>

| Função | Responsabilidade | Como explicar |
| --- | --- | --- |
| anulaveis(g) | Encontra por ponto fixo os não-terminais que derivam ε e guarda as rodadas. | “Começamos pelas regras vazias e descobrimos os demais em rodadas.” |
| eliminar_epsilon(inicial, g, passos) | Cria variantes omitindo símbolos anuláveis e trata o inicial anulável. | “Geramos as combinações de remoção e preservamos ε com um novo inicial quando necessário.” |
| fecho_unitario(g) | Busca símbolos alcançáveis por regras unitárias. | “As variáveis são nós de um grafo e as regras unitárias são arestas.” |
| eliminar_unitarias(inicial, g, passos) | Copia produções não unitárias pelo fecho e descarta as unitárias. | “Substituímos cadeias de regras unitárias pelas alternativas alcançadas.” |
| geradores(g) | Calcula quais variáveis derivam cadeias de terminais e guarda as rodadas. | “Uma variável gera se alguma alternativa pode terminar em terminais.” |
| eliminar_nao_geradores(inicial, g, passos) | Remove variáveis não geradoras e regras que dependem delas. | “Uma regra que usa uma variável incapaz de terminar não contribui para a linguagem.” |
| alcancaveis(inicial, g) | Busca as variáveis alcançáveis a partir do símbolo inicial. | “Seguimos as produções começando pelo símbolo inicial.” |
| eliminar_inalcancaveis(inicial, g, passos) | Remove variáveis que não foram alcançadas. | “Retiramos o que não participa de nenhuma derivação iniciada pelo símbolo inicial.” |
| simplificar(texto) | Coordena as etapas e devolve o histórico para a interface. | “Esta função organiza o pipeline; a interface apresenta o histórico calculado.” |

</details>

<details>
<summary><strong>app.py — interface</strong></summary>

| Método | Responsabilidade |
| --- | --- |
| App.__init__() | Inicializa a janela e o estado da navegação. |
| App._montar() | Monta entrada, explicações, resultado e controles. |
| App.carregar_exemplo() | Coloca na entrada o exemplo escolhido na lista e limpa o resultado anterior. |
| App.executar() | Chama a simplificação e apresenta erros de entrada. |
| App.ir(d) | Navega entre etapas sem ultrapassar os limites. |
| App._set(widget, texto) | Atualiza um campo de texto somente para leitura. |
| App.mostrar() | Exibe os dados da etapa selecionada. |
| separar_producoes(texto) | Quebra o texto da gramática em pares (lado esquerdo, alternativa) para comparar etapas. |
| App._mostrar_gramatica(atual, anterior) | Compara com a etapa anterior: produção nova em verde, removida em vermelho riscado. |
| Bloco if __name__ == "__main__" | Inicia o loop de eventos ao executar o arquivo diretamente. |

</details>

<details>
<summary><strong>testes.py — funções auxiliares</strong></summary>

| Função | Responsabilidade |
| --- | --- |
| final(texto) | Retorna a gramática produzida pela última etapa. |
| conj(texto) | Separa as linhas em conjunto para comparar sem depender da ordem. |

</details>

## Estrutura

| Arquivo | Responsabilidade |
| --- | --- |
| [app.py](app.py) | Interface gráfica Tkinter e navegação pelas etapas. |
| [glc.py](glc.py) | Leitura, representação e algoritmos de simplificação. |
| [exemplos.py](exemplos.py) | Gramáticas de exemplo mostradas na lista "Carregar exemplo". |
| [testes.py](testes.py) | Testes automatizados executados pela linha de comando. |

## Complexidade

As buscas de alcançabilidade e de fecho unitário são polinomiais. Os cálculos por ponto fixo de anuláveis e geradores podem exigir várias passagens pelas produções. A eliminação de ε pode gerar até 2^k variantes em uma produção com k ocorrências anuláveis; esse crescimento exponencial vem da enumeração de todas as combinações.

## Limitações

- Não-terminais devem ter apenas uma letra maiúscula; nomes como Expr não são reconhecidos.
- Cada caractere do lado direito é interpretado individualmente. Não há sintaxe para terminais ou não-terminais com vários caracteres.
- Comentários dentro das regras não são suportados.
- O símbolo inicial substituto precisa estar disponível no alfabeto de letras maiúsculas suportado.

## Testes

Execute:

~~~bash
python testes.py
~~~

Os testes atuais verificam símbolos inúteis, regras unitárias, preservação de ε e execução do exemplo da interface. A saída dos testes é configurada para UTF-8 para permitir imprimir ε em terminais do Windows.

---

**Trabalho acadêmico · Linguagens Formais e Compiladores · UNISC**

