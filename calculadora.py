#!/usr/bin/env python3
"""Calculadora completa — GUI (tkinter) com fallback para CLI."""

from __future__ import annotations

from calc_core import format_number, safe_eval


def run_gui() -> None:
    import tkinter as tk
    from tkinter import messagebox

    class Calculadora(tk.Tk):
        def __init__(self) -> None:
            super().__init__()
            self.title("Calculadora Completa")
            self.resizable(False, False)
            self.configure(bg="#1e1e2e")

            self.expression = tk.StringVar(value="")
            self.display_var = tk.StringVar(value="0")
            self.memory = 0.0
            self.history: list[str] = []
            self.just_evaluated = False
            self.angle_mode = tk.StringVar(value="DEG")
            self.last_answer = 0.0

            self._build_ui()
            self._bind_keys()

        def _build_ui(self) -> None:
            main = tk.Frame(self, bg="#1e1e2e", padx=12, pady=12)
            main.pack(fill="both", expand=True)

            header = tk.Frame(main, bg="#1e1e2e")
            header.pack(fill="x", pady=(0, 8))
            tk.Label(
                header,
                text="Calculadora",
                font=("Segoe UI", 14, "bold"),
                fg="#cdd6f4",
                bg="#1e1e2e",
            ).pack(side="left")

            mode = tk.Frame(header, bg="#1e1e2e")
            mode.pack(side="right")
            for value in ("DEG", "RAD"):
                tk.Radiobutton(
                    mode,
                    text=value,
                    variable=self.angle_mode,
                    value=value,
                    bg="#1e1e2e",
                    fg="#cdd6f4",
                    selectcolor="#313244",
                    activebackground="#1e1e2e",
                    activeforeground="#89b4fa",
                ).pack(side="left")

            tk.Label(
                main,
                textvariable=self.expression,
                anchor="e",
                font=("Consolas", 11),
                fg="#a6adc8",
                bg="#313244",
                padx=10,
                pady=4,
            ).pack(fill="x")

            tk.Label(
                main,
                textvariable=self.display_var,
                anchor="e",
                font=("Consolas", 28, "bold"),
                fg="#cdd6f4",
                bg="#313244",
                padx=10,
                pady=12,
            ).pack(fill="x", pady=(0, 10))

            body = tk.Frame(main, bg="#1e1e2e")
            body.pack(fill="both")

            hist_frame = tk.Frame(body, bg="#1e1e2e")
            hist_frame.pack(side="left", fill="y", padx=(0, 10))
            tk.Label(
                hist_frame,
                text="Histórico",
                font=("Segoe UI", 10, "bold"),
                fg="#cdd6f4",
                bg="#1e1e2e",
            ).pack(anchor="w")
            self.history_list = tk.Listbox(
                hist_frame,
                width=22,
                height=18,
                font=("Consolas", 9),
                bg="#313244",
                fg="#cdd6f4",
                selectbackground="#89b4fa",
                selectforeground="#1e1e2e",
                relief="flat",
                highlightthickness=0,
            )
            self.history_list.pack(fill="y", expand=True)
            self.history_list.bind("<Double-Button-1>", self._reuse_history)
            tk.Button(
                hist_frame,
                text="Limpar histórico",
                command=self._clear_history,
                bg="#45475a",
                fg="#cdd6f4",
                activebackground="#585b70",
                relief="flat",
                font=("Segoe UI", 8),
            ).pack(fill="x", pady=(6, 0))

            pad = tk.Frame(body, bg="#1e1e2e")
            pad.pack(side="left")

            rows = [
                [("MC", self.memory_clear, 1, "mem"), ("MR", self.memory_recall, 1, "mem"),
                 ("M+", self.memory_add, 1, "mem"), ("M-", self.memory_sub, 1, "mem"),
                 ("⌫", self.backspace, 1, "danger")],
                [("(", lambda: self.press("("), 1, "fn"), (")", lambda: self.press(")"), 1, "fn"),
                 ("%", self.percent, 1, "fn"), ("±", self.toggle_sign, 1, "fn"),
                 ("C", self.clear_all, 1, "danger")],
                [("sin", lambda: self.wrap_fn("sin"), 1, "fn"), ("cos", lambda: self.wrap_fn("cos"), 1, "fn"),
                 ("tan", lambda: self.wrap_fn("tan"), 1, "fn"), ("√", lambda: self.wrap_fn("sqrt"), 1, "fn"),
                 ("x²", self.square, 1, "fn")],
                [("ln", lambda: self.wrap_fn("ln"), 1, "fn"), ("log", lambda: self.wrap_fn("log"), 1, "fn"),
                 ("exp", lambda: self.wrap_fn("exp"), 1, "fn"), ("xʸ", lambda: self.press("**"), 1, "fn"),
                 ("n!", self.factorial, 1, "fn")],
                [("π", lambda: self.press_const("pi"), 1, "fn"), ("e", lambda: self.press_const("e"), 1, "fn"),
                 ("1/x", self.reciprocal, 1, "fn"), ("|x|", lambda: self.wrap_fn("abs"), 1, "fn"),
                 ("÷", lambda: self.press("/"), 1, "op")],
                [("7", lambda: self.press("7"), 1, "num"), ("8", lambda: self.press("8"), 1, "num"),
                 ("9", lambda: self.press("9"), 1, "num"), ("×", lambda: self.press("*"), 1, "op"),
                 ("CE", self.clear_entry, 1, "danger")],
                [("4", lambda: self.press("4"), 1, "num"), ("5", lambda: self.press("5"), 1, "num"),
                 ("6", lambda: self.press("6"), 1, "num"), ("−", lambda: self.press("-"), 1, "op"),
                 (".", lambda: self.press("."), 1, "num")],
                [("1", lambda: self.press("1"), 1, "num"), ("2", lambda: self.press("2"), 1, "num"),
                 ("3", lambda: self.press("3"), 1, "num"), ("+", lambda: self.press("+"), 1, "op"),
                 ("=", self.evaluate, 1, "eq")],
                [("0", lambda: self.press("0"), 2, "num"), ("00", lambda: self.press("00"), 1, "num"),
                 ("Ans", self.use_answer, 1, "fn"), ("=", self.evaluate, 1, "eq")],
            ]

            colors = {
                "num": ("#45475a", "#585b70", "#cdd6f4"),
                "op": ("#89b4fa", "#74c7ec", "#1e1e2e"),
                "fn": ("#313244", "#45475a", "#cba6f7"),
                "mem": ("#313244", "#45475a", "#94e2d5"),
                "eq": ("#a6e3a1", "#94e2d5", "#1e1e2e"),
                "danger": ("#f38ba8", "#eba0ac", "#1e1e2e"),
            }

            for r, row in enumerate(rows):
                c = 0
                for text, cmd, span, style in row:
                    bg, active, fg = colors[style]
                    tk.Button(
                        pad,
                        text=text,
                        command=cmd,
                        width=5 if span == 1 else 12,
                        height=2,
                        font=("Segoe UI", 11, "bold"),
                        bg=bg,
                        fg=fg,
                        activebackground=active,
                        activeforeground=fg,
                        relief="flat",
                        bd=0,
                    ).grid(row=r, column=c, columnspan=span, padx=3, pady=3, sticky="nsew")
                    c += span
            for i in range(5):
                pad.grid_columnconfigure(i, weight=1)
            self._update_memory_hint()

        def _bind_keys(self) -> None:
            self.bind("<Return>", lambda _e: self.evaluate())
            self.bind("<KP_Enter>", lambda _e: self.evaluate())
            self.bind("<BackSpace>", lambda _e: self.backspace())
            self.bind("<Escape>", lambda _e: self.clear_all())
            self.bind("<Delete>", lambda _e: self.clear_entry())
            for ch in "0123456789.+-*/()":
                self.bind(ch, lambda e, c=ch: self.press(c))
            self.bind("<KP_Add>", lambda _e: self.press("+"))
            self.bind("<KP_Subtract>", lambda _e: self.press("-"))
            self.bind("<KP_Multiply>", lambda _e: self.press("*"))
            self.bind("<KP_Divide>", lambda _e: self.press("/"))
            self.bind("<KP_Decimal>", lambda _e: self.press("."))
            for i in range(10):
                self.bind(f"<KP_{i}>", lambda e, d=str(i): self.press(d))

        def _current(self) -> str:
            return self.display_var.get()

        def _set_display(self, value: str) -> None:
            self.display_var.set(value if value else "0")

        def _update_memory_hint(self) -> None:
            title = "Calculadora Completa"
            if self.memory:
                title += f"  |  M={format_number(self.memory)}"
            self.title(title)

        def press(self, token: str) -> None:
            current = self._current()
            if self.just_evaluated:
                if token in "+-*/**":
                    self.expression.set(format_number(self.last_answer))
                else:
                    self.expression.set("")
                    current = "0"
                self.just_evaluated = False
            if current == "0" and token not in ".+-*/**":
                current = ""
            if token == ".":
                parts = (
                    current.replace("(", " ")
                    .replace(")", " ")
                    .replace("*", " ")
                    .replace("/", " ")
                    .replace("+", " ")
                    .replace("-", " ")
                )
                last = parts.split()[-1] if parts.split() else ""
                if "." in last:
                    return
            self._set_display(current + ("**" if token == "**" else token))

        def press_const(self, name: str) -> None:
            if self.just_evaluated:
                self.expression.set("")
                self.just_evaluated = False
                self._set_display(name)
                return
            current = self._current()
            self._set_display(name if current == "0" else current + name)

        def wrap_fn(self, name: str) -> None:
            current = self._current()
            if self.just_evaluated:
                self.expression.set("")
                self.just_evaluated = False
                current = format_number(self.last_answer)
            self._set_display(f"{name}(" if current in {"0", ""} else f"{name}({current})")

        def square(self) -> None:
            current = self._current()
            if self.just_evaluated:
                current = format_number(self.last_answer)
                self.just_evaluated = False
            self._set_display(f"({current})**2")

        def reciprocal(self) -> None:
            current = self._current()
            if self.just_evaluated:
                current = format_number(self.last_answer)
                self.just_evaluated = False
            self._set_display(f"1/({current})")

        def factorial(self) -> None:
            current = self._current()
            if self.just_evaluated:
                current = format_number(self.last_answer)
                self.just_evaluated = False
            self._set_display(f"factorial({current})")

        def percent(self) -> None:
            try:
                value = safe_eval(self._current(), angle_mode=self.angle_mode.get())
                self._set_display(format_number(value / 100))
            except Exception as exc:
                self._error(str(exc))

        def toggle_sign(self) -> None:
            current = self._current()
            if current.startswith("-") and current[1:].replace(".", "", 1).isdigit():
                self._set_display(current[1:])
            elif current.replace(".", "", 1).isdigit():
                self._set_display("-" + current)
            else:
                self._set_display(f"-({current})")

        def backspace(self) -> None:
            if self.just_evaluated:
                self.clear_all()
                return
            current = self._current()
            self._set_display(current[:-1] if len(current) > 1 else "0")

        def clear_entry(self) -> None:
            self._set_display("0")
            self.just_evaluated = False

        def clear_all(self) -> None:
            self.expression.set("")
            self._set_display("0")
            self.just_evaluated = False

        def memory_clear(self) -> None:
            self.memory = 0.0
            self._update_memory_hint()

        def memory_recall(self) -> None:
            self._set_display(format_number(self.memory))
            self.just_evaluated = False

        def memory_add(self) -> None:
            try:
                self.memory += safe_eval(self._current(), angle_mode=self.angle_mode.get())
                self._update_memory_hint()
            except Exception as exc:
                self._error(str(exc))

        def memory_sub(self) -> None:
            try:
                self.memory -= safe_eval(self._current(), angle_mode=self.angle_mode.get())
                self._update_memory_hint()
            except Exception as exc:
                self._error(str(exc))

        def use_answer(self) -> None:
            self.press(format_number(self.last_answer))

        def evaluate(self) -> None:
            raw = self._current().strip()
            if not raw:
                return
            try:
                result = safe_eval(raw, angle_mode=self.angle_mode.get())
                formatted = format_number(result)
                self.expression.set(raw)
                self._set_display(formatted)
                self.last_answer = result
                self.just_evaluated = True
                entry = f"{raw} = {formatted}"
                self.history.append(entry)
                self.history_list.insert(0, entry)
            except Exception as exc:
                self._error(str(exc))

        def _reuse_history(self, _event=None) -> None:
            selection = self.history_list.curselection()
            if not selection:
                return
            item = self.history_list.get(selection[0])
            if " = " in item:
                expr, result = item.rsplit(" = ", 1)
                self.expression.set(expr)
                self._set_display(result)
                try:
                    self.last_answer = float(result)
                except ValueError:
                    pass
                self.just_evaluated = True

        def _clear_history(self) -> None:
            self.history.clear()
            self.history_list.delete(0, tk.END)

        def _error(self, message: str) -> None:
            self.expression.set("Erro")
            self._set_display("0")
            self.just_evaluated = False
            messagebox.showerror("Erro", message)

    Calculadora().mainloop()


def main() -> None:
    try:
        run_gui()
    except Exception:
        from calculadora_cli import main as cli_main

        print("tkinter indisponível — abrindo calculadora em modo terminal.\n")
        cli_main()


if __name__ == "__main__":
    main()
