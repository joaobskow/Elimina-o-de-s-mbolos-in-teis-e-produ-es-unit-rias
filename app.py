import tkinter as tk
from tkinter import ttk, messagebox

import glc

EXEMPLO = """S -> aAb | B | ε
A -> aA | ε
B -> C | b
C -> cC
D -> d"""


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
        self.entrada.insert("1.0", EXEMPLO)
        ttk.Button(esq, text="Executar algoritmo", command=self.executar).pack(fill="x", pady=(8, 2))
        ttk.Button(esq, text="Carregar exemplo", command=self.exemplo).pack(fill="x")

        # --- lado direito: etapas ---
        dir_ = ttk.Frame(self, padding=10)
        dir_.pack(side="left", fill="both", expand=True)

        self.titulo = ttk.Label(dir_, text="Clique em “Executar algoritmo”", font=("", 13, "bold"))
        self.titulo.pack(anchor="w")

        ttk.Label(dir_, text="O que o algoritmo fez:").pack(anchor="w", pady=(8, 0))
        self.passos = tk.Text(dir_, height=14, font=("Courier", 11), state="disabled", bg="#f6f6f6")
        self.passos.pack(fill="both", expand=True)

        ttk.Label(dir_, text="Gramática após esta etapa:").pack(anchor="w", pady=(8, 0))
        self.resultado = tk.Text(dir_, height=8, font=("Courier", 12), state="disabled", bg="#eef6ee")
        self.resultado.pack(fill="both", expand=True)

        nav = ttk.Frame(dir_)
        nav.pack(fill="x", pady=(8, 0))
        self.btn_ant = ttk.Button(nav, text="◀ Anterior", command=lambda: self.ir(-1), state="disabled")
        self.btn_ant.pack(side="left")
        self.lbl = ttk.Label(nav, text="")
        self.lbl.pack(side="left", padx=12)
        self.btn_prox = ttk.Button(nav, text="Próxima ▶", command=lambda: self.ir(1), state="disabled")
        self.btn_prox.pack(side="left")

    def exemplo(self):
        """Preenche o campo de entrada com a gramática demonstrativa."""
        self.entrada.delete("1.0", "end")
        self.entrada.insert("1.0", EXEMPLO)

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

    def mostrar(self):
        """Exibe a etapa atual e atualiza título, textos e botões de navegação."""
        e = self.etapas[self.atual]
        self.titulo.config(text=e["titulo"])
        self._set(self.passos, "\n".join(e["passos"]) or "(nada a fazer)")
        self._set(self.resultado, e["gramatica"] or "(linguagem vazia)")
        self.lbl.config(text=f"Etapa {self.atual + 1} de {len(self.etapas)}")
        self.btn_ant.config(state="normal" if self.atual > 0 else "disabled")
        self.btn_prox.config(state="normal" if self.atual < len(self.etapas) - 1 else "disabled")


if __name__ == "__main__":
    App().mainloop()
