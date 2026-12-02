import tkinter as tk
from tkinter import ttk, messagebox

import glc
from exemplos import EXEMPLOS

COR_NOVA = "#1b7f3b"       # verde: produção criada nesta etapa
COR_REMOVIDA = "#c0392b"   # vermelho: produção removida nesta etapa


def separar_producoes(texto):
    """Transforma o texto da gramática em uma lista de pares (lado esquerdo, alternativa).

    Exemplo: "S -> aA | b" vira [("S", "aA"), ("S", "b")].
    Assim conseguimos comparar a gramática de uma etapa com a da etapa anterior.
    """
    pares = []
    for linha in texto.splitlines():
        if "->" not in linha:
            continue
        esq, dir_ = linha.split("->", 1)
        for alt in dir_.split("|"):
            pares.append((esq.strip(), alt.strip()))
    return pares


class App(tk.Tk):
    """Janela principal: recebe a GLC e apresenta etapas de simplificação."""

    def __init__(self):
        """Inicializa o estado da aplicação e monta os componentes visuais."""
        super().__init__()
        self.title("Simplificação de GLC — Símbolos inúteis, ε e unitárias")
        self.geometry("980x640")
        self.etapas = []
        self.atual = 0
        self._montar()

    def _montar(self):
        """Cria os campos de entrada, explicação, resultado e navegação."""
        # --- lado esquerdo: entrada ---
        esq = ttk.Frame(self, padding=10)
        esq.pack(side="left", fill="y")
        ttk.Label(esq, text="Gramática de entrada", font=("", 11, "bold")).pack(anchor="w")
        ttk.Label(esq, text="Formato:  S -> aSb | A | ε\n(maiúscula = não-terminal; 1ª linha = inicial)",
                  foreground="#555").pack(anchor="w", pady=(0, 6))
        self.entrada = tk.Text(esq, width=32, height=14, font=("Courier", 12))
        self.entrada.pack()
        self.entrada.insert("1.0", EXEMPLOS["Geral (passa por todas as etapas)"])
        ttk.Button(esq, text="Executar algoritmo", command=self.executar).pack(fill="x", pady=(8, 2))
        ttk.Label(esq, text="Carregar exemplo:").pack(anchor="w", pady=(12, 0))
        self.combo = ttk.Combobox(esq, values=list(EXEMPLOS), state="readonly")
        self.combo.pack(fill="x")
        self.combo.current(0)  # mostra o nome do exemplo que já vem carregado
        self.combo.bind("<<ComboboxSelected>>", self.carregar_exemplo)

        # --- lado direito: etapas ---
        dir_ = ttk.Frame(self, padding=10)
        dir_.pack(side="left", fill="both", expand=True)

        self.titulo = ttk.Label(dir_, text="Clique em “Executar algoritmo”", font=("", 13, "bold"))
        self.titulo.pack(anchor="w")

        ttk.Label(dir_, text="O que o algoritmo fez:").pack(anchor="w", pady=(8, 0))
        self.passos = tk.Text(dir_, height=14, font=("Courier", 11), state="disabled", bg="#f6f6f6")
        self.passos.pack(fill="both", expand=True)

        ttk.Label(dir_, text="Gramática após esta etapa:").pack(anchor="w", pady=(8, 0))
        legenda = ttk.Frame(dir_)
        legenda.pack(anchor="w")
        ttk.Label(legenda, text="■ produção nova", foreground=COR_NOVA).pack(side="left")
        ttk.Label(legenda, text="■ produção removida", foreground=COR_REMOVIDA).pack(side="left", padx=12)
        self.resultado = tk.Text(dir_, height=8, font=("Courier", 12), state="disabled", bg="white")
        self.resultado.pack(fill="both", expand=True)
        # "tags" do Tkinter: estilos aplicados a trechos do texto
        self.resultado.tag_configure("nova", foreground=COR_NOVA, background="#d9f2df",
                                     font=("Courier", 12, "bold"))
        self.resultado.tag_configure("removida", foreground=COR_REMOVIDA, overstrike=True)
        self.resultado.tag_configure("titulo_removidas", foreground=COR_REMOVIDA,
                                     font=("Courier", 11, "bold"))

        nav = ttk.Frame(dir_)
        nav.pack(fill="x", pady=(8, 0))
        self.btn_ant = ttk.Button(nav, text="◀ Anterior", command=lambda: self.ir(-1), state="disabled")
        self.btn_ant.pack(side="left")
        self.lbl = ttk.Label(nav, text="")
        self.lbl.pack(side="left", padx=12)
        self.btn_prox = ttk.Button(nav, text="Próxima ▶", command=lambda: self.ir(1), state="disabled")
        self.btn_prox.pack(side="left")

    def carregar_exemplo(self, _evento=None):
        """Coloca no campo de entrada o exemplo escolhido na lista e limpa o resultado anterior."""
        self.entrada.delete("1.0", "end")
        self.entrada.insert("1.0", EXEMPLOS[self.combo.get()])
        self.etapas = []
        self.titulo.config(text="Clique em “Executar algoritmo”")
        self._set(self.passos, "")
        self._set(self.resultado, "")
        self.lbl.config(text="")
        self.btn_ant.config(state="disabled")
        self.btn_prox.config(state="disabled")

    def executar(self):
        """Valida e simplifica a entrada, exibindo erros sem fechar a janela."""
        try:
            self.etapas = glc.simplificar(self.entrada.get("1.0", "end"))
        except ValueError as e:
            messagebox.showerror("Erro na gramática", str(e))
            return
        self.atual = 0
        self.mostrar()

    def ir(self, d):
        """Avança ou volta uma etapa, mantendo o índice dentro dos limites."""
        self.atual = max(0, min(len(self.etapas) - 1, self.atual + d))
        self.mostrar()

    @staticmethod
    def _set(widget, texto):
        """Atualiza o conteúdo de um widget de texto somente para leitura."""
        widget.config(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", texto)
        widget.config(state="disabled")

    def _mostrar_gramatica(self, atual, anterior):
        """Mostra a gramática da etapa, colorindo o que mudou em relação à anterior.

        - produção que existe agora e não existia antes -> verde (criada nesta etapa)
        - produção que existia antes e não existe agora -> vermelho riscado (removida)
        """
        antes = separar_producoes(anterior)
        agora = separar_producoes(atual)
        w = self.resultado
        w.config(state="normal")
        w.delete("1.0", "end")

        if not atual:
            w.insert("end", "(linguagem vazia)\n")
        for linha in atual.splitlines():
            esq, dir_ = linha.split("->", 1)
            esq = esq.strip()
            w.insert("end", f"{esq} -> ")
            for i, alt in enumerate(dir_.split("|")):
                alt = alt.strip()
                if i > 0:
                    w.insert("end", " | ")
                if (esq, alt) in antes:
                    w.insert("end", alt)            # já existia: cor normal
                else:
                    w.insert("end", alt, "nova")    # novidade desta etapa: verde
            w.insert("end", "\n")

        removidas = [p for p in antes if p not in agora]
        if removidas:
            w.insert("end", "\nRemovidas nesta etapa:\n", "titulo_removidas")
            for esq, alt in removidas:
                w.insert("end", f"{esq} -> {alt}", "removida")
                w.insert("end", "\n")
        w.config(state="disabled")

    def mostrar(self):
        """Exibe a etapa atual e atualiza título, textos e botões de navegação."""
        e = self.etapas[self.atual]
        self.titulo.config(text=e["titulo"])
        self._set(self.passos, "\n".join(e["passos"]) or "(nada a fazer)")
        # compara com a etapa anterior para colorir o que mudou
        anterior = self.etapas[self.atual - 1]["gramatica"] if self.atual > 0 else e["gramatica"]
        self._mostrar_gramatica(e["gramatica"], anterior)
        self.lbl.config(text=f"Etapa {self.atual + 1} de {len(self.etapas)}")
        self.btn_ant.config(state="normal" if self.atual > 0 else "disabled")
        self.btn_prox.config(state="normal" if self.atual < len(self.etapas) - 1 else "disabled")


if __name__ == "__main__":
    App().mainloop()
