# Simplificador de GLC — símbolos inúteis, produções ε e unitárias

Trabalho de Linguagens Formais e Compiladores (UNISC). Python 3, só biblioteca padrão (Tkinter).

## Como rodar
```
python app.py      # interface gráfica
python testes.py   # testes
```
Digite a gramática (`S -> aAb | B | ε`, maiúscula = não-terminal, 1ª linha = símbolo inicial),
clique em **Executar algoritmo** e navegue pelas etapas com **Anterior / Próxima**.

## Estrutura
- `glc.py` — algoritmos (sem interface). Cada função registra os passos em uma lista.
- `app.py` — interface Tkinter; só mostra o que `glc.simplificar()` devolve.
- `testes.py` — testes básicos.

## Guia para explicar cada função na apresentação

Esta seção acompanha a implementação e pode ser usada como roteiro para explicar
o papel de cada função, desde a leitura da entrada até a exibição do resultado.

### `glc.py` — representação e algoritmos

| Função | O que faz | Como explicar |
| --- | --- | --- |
| `parse(texto)` | Lê as linhas e cria a representação interna `{não_terminal: produções}`. | “Transformamos o texto digitado em dados que os algoritmos conseguem percorrer. A primeira regra determina o símbolo inicial; cada alternativa vira uma lista de símbolos.” |
| `formatar(inicial, g)` | Converte o dicionário de volta para texto, começando pelo símbolo inicial. | “Depois de cada transformação, esta função reconstrói uma gramática legível para mostrar ao usuário.” |
| `copia(g)` | Faz cópia independente do dicionário e de suas listas de produções. | “As etapas podem montar uma nova gramática sem alterar acidentalmente a estrutura recebida.” |
| `eh_nt(s)` | Reconhece um não-terminal segundo a convenção adotada: uma letra maiúscula. | “Usamos essa regra para distinguir variáveis da gramática de símbolos terminais.” |
| `anulaveis(g)` | Calcula o conjunto de não-terminais que derivam ε, iterando até estabilizar. | “Primeiro identifica regras ε explícitas; depois encontra, em rodadas, variáveis cujas produções são compostas somente por variáveis anuláveis.” |
| `eliminar_epsilon(inicial, g, passos)` | Remove regras ε e cria variantes de cada produção omitindo subconjuntos de símbolos anuláveis. Se o inicial for anulável, cria um novo inicial que conserva ε na linguagem. | “Enumeramos todas as escolhas de manter ou remover ocorrências anuláveis. A nova variável inicial mantém a cadeia vazia sem deixar uma regra ε no símbolo inicial antigo.” |
| `fecho_unitario(g)` | Para cada variável, percorre regras unitárias e encontra todas as variáveis alcançadas, inclusive em ciclos. | “É uma busca em grafo: as variáveis são nós e cada regra A → B é uma aresta.” |
| `eliminar_unitarias(inicial, g, passos)` | Copia para cada variável as produções não unitárias das variáveis alcançadas pelo fecho e descarta regras unitárias. | “Assim, uma sequência como A → B → C passa a dar diretamente a A as alternativas não unitárias de C.” |
| `geradores(g)` | Calcula por ponto fixo quais variáveis derivam alguma cadeia de terminais e guarda o histórico das rodadas. | “Uma variável é geradora quando alguma alternativa só contém terminais ou variáveis que já sabemos serem geradoras.” |
| `eliminar_nao_geradores(inicial, g, passos)` | Remove as variáveis não geradoras e todas as produções que dependem delas. | “Uma regra que contém uma variável incapaz de terminar em terminais também não pode contribuir para uma palavra da linguagem.” |
| `alcancaveis(inicial, g)` | Faz busca em largura a partir do símbolo inicial, seguindo variáveis encontradas nas produções. | “A busca marca tudo que pode participar de uma derivação iniciada pelo símbolo inicial.” |
| `eliminar_inalcancaveis(inicial, g, passos)` | Remove variáveis que não foram visitadas pela busca; se o inicial já não existe, registra linguagem vazia. | “Depois de remover o que não gera palavras, descartamos o que não pode ser usado a partir do início.” |
| `simplificar(texto)` | Executa parse, guarda a gramática original e aplica as quatro transformações na ordem definida, registrando texto, explicações e gramática de cada etapa. | “Esta função coordena o pipeline e devolve um histórico; a interface não reimplementa os algoritmos, apenas apresenta esse histórico.” |

### `app.py` — interface gráfica

| Método | O que faz | Como explicar |
| --- | --- | --- |
| `App.__init__()` | Inicializa a janela, o estado de navegação e chama a montagem da tela. | “É o ponto de partida da interface e prepara a lista de etapas que será exibida.” |
| `App._montar()` | Cria os campos de entrada, textos de explicação e resultado, além dos botões. | “Organiza visualmente entrada à esquerda e acompanhamento das etapas à direita.” |
| `App.exemplo()` | Coloca no campo de entrada a gramática demonstrativa do projeto. | “Permite carregar rapidamente um caso pronto para demonstração.” |
| `App.executar()` | Lê a entrada, chama `glc.simplificar()` e mostra uma caixa de erro se a gramática for inválida. | “A interface delega o processamento ao módulo de lógica e trata erros de entrada sem encerrar o programa.” |
| `App.ir(d)` | Move o índice da etapa para frente ou para trás, limitando-o ao intervalo existente. | “Controla os botões Próxima e Anterior sem ultrapassar a primeira ou a última tela.” |
| `App._set(widget, texto)` | Substitui o texto de um componente Tkinter que normalmente fica bloqueado para edição. | “Centraliza a atualização dos painéis de explicação e resultado.” |
| `App.mostrar()` | Preenche os painéis com a etapa atual e habilita ou desabilita os botões conforme a posição. | “É a função que sincroniza a tela com o passo selecionado.” |
| Bloco `if __name__ == "__main__"` | Inicia o loop de eventos somente quando `app.py` é executado diretamente. | “O loop mantém a janela aberta e responde às interações do usuário.” |

### `testes.py` — funções auxiliares

| Função | O que faz |
| --- | --- |
| `final(texto)` | Executa a simplificação e devolve o texto da gramática da última etapa, facilitando as verificações. |
| `conj(texto)` | Separa as linhas de uma gramática em um conjunto para comparar resultados sem depender da ordem das linhas. |

Nos testes, cada `assert` compara o resultado esperado com o comportamento observado.
Para apresentar um caso, mostre a entrada, explique a transformação relevante e
aponte a verificação que confirma que regras proibidas foram removidas.

## Teoria (para a apresentação)
Simplificar uma GLC = obter uma gramática **equivalente** (mesma linguagem) sem partes desnecessárias.
Usado como pré-processamento para a Forma Normal de Chomsky, CYK e análise sintática.

**Ordem: ε → unitárias → inúteis.** Eliminar ε pode criar unitárias; eliminar unitárias pode deixar símbolos inúteis.

### 1. Produções ε
1. Anuláveis: `A` é anulável se `A -> ε` ou `A -> X1...Xn` com todos `Xi` anuláveis (ponto fixo).
2. Para cada produção, gerar todas as versões removendo qualquer subconjunto de símbolos anuláveis.
3. Remover as `A -> ε`. Se o inicial for anulável (ε ∈ L), cria-se `S' -> S | ε`.

### 2. Produções unitárias (`A -> B`)
1. Fecho unitário de `A` = {B | A ⇒* B só por unitárias}.
2. Para cada `B` no fecho de `A`, copiar para `A` as produções **não unitárias** de `B`.
3. Remover as unitárias.

### 3. Símbolos inúteis
- **Geradores:** `A` gera se alguma produção só tem terminais ou não-terminais já geradores (ponto fixo). Remover não geradores e produções que os usam.
- **Alcançáveis:** busca (BFS) a partir de `S`. Remover o que não foi visitado.
- Primeiro geradores, depois alcançáveis (ordem inversa pode deixar lixo).

### Complexidade
Com |G| = tamanho da gramática: geradores, alcançáveis e fecho unitário são polinomiais (O(|G|²) no pior caso com ponto fixo ingênuo, O(|G|) com contadores).
Eliminação de ε pode gerar até 2^k variantes por produção (k = nº de símbolos anuláveis), mas é limitada pelo tamanho da produção.

## Exemplo
Entrada:
```
S -> aAb | B | ε
A -> aA | ε
B -> C | b
C -> cC
D -> d
```
Saída final:
```
Z -> b | ε | aAb | ab
A -> aA | a
```
(`C` não gera nada, `D` é inalcançável, `Z` é o novo inicial por S ser anulável.)
#   E l i m i n a - o - d e - s - m b o l o s - i n - t e i s - e - p r o d u - e s - u n i t - r i a s  
 