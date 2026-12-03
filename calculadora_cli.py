#!/usr/bin/env python3
"""Calculadora completa em linha de comando (REPL)."""

from __future__ import annotations

import cmd
import sys

from calc_core import SAFE_CONSTS, SAFE_FUNCS, format_number, safe_eval


HELP_TEXT = """
Comandos:
  help                 Mostra esta ajuda
  hist                 Mostra o histórico
  clear / cls          Limpa o histórico
  mem                  Mostra a memória
  mc / mr / m+ / m-    Operações de memória
  deg / rad            Alterna modo de ângulo
  ans                  Insere o último resultado
  quit / exit / q      Sai

Exemplos:
  2 + 2
  (10 + 5) * 3 / 2
  sqrt(16)
  sin(30)              # em DEG por padrão
  log(1000)
  ln(e)
  2^8
  factorial(6)
  pi * 2
""".strip()


class CalculadoraREPL(cmd.Cmd):
    intro = (
        "Calculadora Completa (CLI)\n"
        "Digite expressões matemáticas ou 'help' para comandos. 'quit' para sair.\n"
    )
    prompt = "calc> "

    def __init__(self) -> None:
        super().__init__()
        self.angle_mode = "DEG"
        self.memory = 0.0
        self.ans = 0.0
        self.history: list[str] = []
        self._update_prompt()

    def _update_prompt(self) -> None:
        mem = f" M={format_number(self.memory)}" if self.memory else ""
        self.prompt = f"calc[{self.angle_mode}]{mem}> "

    def default(self, line: str) -> None:
        text = line.strip()
        if not text:
            return

        lower = text.lower()
        if lower in {"quit", "exit", "q"}:
            return self.do_quit("")
        if lower in {"help", "?"}:
            return self.do_help("")
        if lower in {"hist", "history"}:
            return self.do_hist("")
        if lower in {"clear", "cls"}:
            return self.do_clear("")
        if lower == "mem":
            return self.do_mem("")
        if lower == "mc":
            return self.do_mc("")
        if lower == "mr":
            return self.do_mr("")
        if lower == "m+":
            return self.do_mplus("")
        if lower == "m-":
            return self.do_mminus("")
        if lower == "deg":
            return self.do_deg("")
        if lower == "rad":
            return self.do_rad("")
        if lower == "ans":
            print(format_number(self.ans))
            return

        expr = text.replace("ans", format_number(self.ans))
        try:
            result = safe_eval(expr, angle_mode=self.angle_mode)
            formatted = format_number(result)
            self.ans = result
            entry = f"{text} = {formatted}"
            self.history.append(entry)
            print(formatted)
        except Exception as exc:
            print(f"Erro: {exc}")

    def do_help(self, _arg: str) -> None:
        print(HELP_TEXT)
        print("\nFunções:", ", ".join(sorted(SAFE_FUNCS)))
        print("Constantes:", ", ".join(sorted(SAFE_CONSTS)))

    def do_hist(self, _arg: str) -> None:
        if not self.history:
            print("(histórico vazio)")
            return
        for i, item in enumerate(self.history[-30:], 1):
            print(f"{i:>3}. {item}")

    def do_clear(self, _arg: str) -> None:
        self.history.clear()
        print("Histórico limpo.")

    def do_mem(self, _arg: str) -> None:
        print(format_number(self.memory))

    def do_mc(self, _arg: str) -> None:
        self.memory = 0.0
        self._update_prompt()
        print("Memória limpa.")

    def do_mr(self, _arg: str) -> None:
        print(format_number(self.memory))

    def do_mplus(self, _arg: str) -> None:
        self.memory += self.ans
        self._update_prompt()
        print(f"M = {format_number(self.memory)}")

    def do_mminus(self, _arg: str) -> None:
        self.memory -= self.ans
        self._update_prompt()
        print(f"M = {format_number(self.memory)}")

    def do_deg(self, _arg: str) -> None:
        self.angle_mode = "DEG"
        self._update_prompt()
        print("Modo: DEG")

    def do_rad(self, _arg: str) -> None:
        self.angle_mode = "RAD"
        self._update_prompt()
        print("Modo: RAD")

    def do_quit(self, _arg: str) -> bool:
        print("Até logo.")
        return True

    def do_EOF(self, _arg: str) -> bool:
        print()
        return self.do_quit("")

    def emptyline(self) -> None:
        return


def main() -> None:
    if len(sys.argv) > 1:
        expr = " ".join(sys.argv[1:])
        try:
            print(format_number(safe_eval(expr)))
        except Exception as exc:
            print(f"Erro: {exc}", file=sys.stderr)
            sys.exit(1)
        return
    CalculadoraREPL().cmdloop()


if __name__ == "__main__":
    main()
