import sys
import math
from PyQt5.QtWidgets import (
    QApplication, QWidget, QGridLayout, QLineEdit, QPushButton, QSizePolicy, QVBoxLayout, QLabel
)
from PyQt5.QtCore import Qt
SAFE_FUNCS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "sinh": math.sinh,
    "cosh": math.cosh,
    "tanh": math.tanh,
    "log": math.log10,  
    "ln": math.log,     
    "sqrt": math.sqrt,
    "exp": math.exp,
    "abs": abs,
    "floor": math.floor,
    "ceil": math.ceil,
    "round": round,
    "pi": math.pi,
    "e": math.e,
    "deg": math.degrees,
    "rad": math.radians,
}

def safe_eval(expr: str) -> float:
    expr = expr.replace("^", "**")
    out = []
    i = 0
    while i < len(expr):
        if expr[i].isdigit() or (expr[i] == '.' and i + 1 < len(expr) and expr[i+1].isdigit()):
            start = i
            while i < len(expr) and (expr[i].isdigit() or expr[i] == '.'):
                i += 1
            num = expr[start:i]
            if i < len(expr) and expr[i] == '%':
                out.append(f"({num}/100)")
                i += 1
            else:
                out.append(num)
        else:
            out.append(expr[i])
            i += 1
    expr = "".join(out)
    try:
        return eval(expr, {"__builtins__": {}}, SAFE_FUNCS)
    except Exception as ex:
        raise ValueError(str(ex))
class EngineerCalc(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Инженерный калькулятор")
        self.setMinimumWidth(380)
        self.memory = 0.0
        self.deg_mode = True 
        self.display = QLineEdit()
        self.display.setAlignment(Qt.AlignRight)
        self.display.setReadOnly(False)
        self.display.setText("")
        self.display.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.display.setFixedHeight(40)
        self.status = QLabel("")
        self.status.setStyleSheet("color: #888;")
        main_layout = QVBoxLayout()
        main_layout.addWidget(self.display)
        main_layout.addWidget(self.status)
        grid = QGridLayout()
        rows = [
            ["MC", "MR", "M+", "M-", "C", "⌫"],
            ["(", ")", "%", "//", "/", "*"],
            ["7", "8", "9", "-", "+", "="],
            ["4", "5", "6", "^", "sqrt", "x²"],
            ["1", "2", "3", "ln", "log", "exp"],
            ["0", ".", "±", "sin", "cos", "tan"],
            ["pi", "e", "!", "rad/deg", "abs", "mod"],
            ["floor", "ceil", "round", "asin", "acos", "atan"],
        ]
        for r, row in enumerate(rows):
            for c, label in enumerate(row):
                btn = QPushButton(label)
                btn.setMinimumSize(50, 40)
                btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                btn.clicked.connect(lambda _, t=label: self.handle_button(t))
                grid.addWidget(btn, r, c)
        main_layout.addLayout(grid)
        self.setLayout(main_layout)
        self.display.returnPressed.connect(self.evaluate)
    def keyPressEvent(self, event):
        key = event.key()
        if key in (Qt.Key_Enter, Qt.Key_Return):
            self.evaluate()
        elif key == Qt.Key_Escape:
            self.display.clear()
        elif key == Qt.Key_Backspace:
            self.backspace()
        else:
            super().keyPressEvent(event)
    def handle_button(self, t: str):
        if t == "C":
            self.display.clear()
            self.status.setText("")
            return
        if t == "⌫":
            self.backspace()
            return
        if t == "=":
            self.evaluate()
            return
        if t == "x²":
            self.insert_text("**2")
            return
        if t == "±":
            self.toggle_sign()
            return
        if t == "%":
            self.insert_text("%")
            return
        if t == "//":
            self.insert_text("//")
            return
        if t == "mod":
            self.insert_text("%")
            return
        if t == "^":
            self.insert_text("^")
            return
        if t == "!":
            self.apply_factorial()
            return
        if t == "sqrt":
            self.wrap_func("sqrt")
            return
        if t in ("sin", "cos", "tan", "asin", "acos", "atan", "ln", "log", "exp", "abs", "floor", "ceil", "round"):
            self.wrap_func(t)
            return
        if t in ("pi", "e"):
            self.insert_text(t)
            return
        if t == "rad/deg":
            self.deg_mode = not self.deg_mode
            mode = "градусы" if self.deg_mode else "радианы"
            self.status.setText(f"Тригонометрия: {mode}")
            return
        if t == "MC":
            self.memory = 0.0
            self.status.setText("Память очищена (MC)")
            return
        if t == "MR":
            self.insert_text(self.format_number(self.memory))
            self.status.setText(f"Память: {self.format_number(self.memory)} (MR)")
            return
        if t == "M+":
            val = self.try_eval_for_memory()
            if val is not None:
                self.memory += val
                self.status.setText(f"Память: {self.format_number(self.memory)} (M+)")
            return
        if t == "M-":
            val = self.try_eval_for_memory()
            if val is not None:
                self.memory -= val
                self.status.setText(f"Память: {self.format_number(self.memory)} (M-)")
            return
        self.insert_text(t)
    def insert_text(self, text: str):
        cursor = self.display.cursorPosition()
        current = self.display.text()
        new = current[:cursor] + text + current[cursor:]
        self.display.setText(new)
        self.display.setCursorPosition(cursor + len(text))
    def backspace(self):
        cursor = self.display.cursorPosition()
        if cursor > 0:
            current = self.display.text()
            new = current[:cursor-1] + current[cursor:]
            self.display.setText(new)
            self.display.setCursorPosition(cursor-1)
    def toggle_sign(self):
        text = self.display.text()
        if not text:
            self.display.setText("-")
            self.display.setCursorPosition(1)
            return
        cursor = self.display.cursorPosition()
        if cursor == 0:
            self.insert_text("-")
            return
        self.display.setText(f"-({text})")
        self.display.setCursorPosition(len(self.display.text()))
    def wrap_func(self, func: str):
        sel = self.display.selectedText()
        if sel:
            self.replace_selection(f"{func}({self.prepare_trig_arg(sel, func)})")
        else:
            self.insert_text(f"{func}(")
            self.insert_text(")")
            cursor = self.display.cursorPosition()
            self.display.setCursorPosition(cursor - 1)
    def prepare_trig_arg(self, arg: str, func: str) -> str:
        trig = {"sin", "cos", "tan"}
        atrig = {"asin", "acos", "atan"}
        if func in trig and self.deg_mode:
            return f"rad({arg})"
        if func in atrig and self.deg_mode:
            return arg
        return arg
    def replace_selection(self, text: str):
        start = self.display.selectionStart()
        if start is None or start < 0:
            self.insert_text(text)
            return
        sel_len = len(self.display.selectedText())
        current = self.display.text()
        new = current[:start] + text + current[start+sel_len:]
        self.display.setText(new)
        self.display.setCursorPosition(start + len(text))
    def apply_factorial(self):
        sel = self.display.selectedText()
        if sel:
            self.replace_selection(f"fact({sel})")
        else:
            self.insert_text("fact(")
            self.insert_text(")")
            cursor = self.display.cursorPosition()
            self.display.setCursorPosition(cursor - 1)
    def try_eval_for_memory(self):
        try:
            val = self.evaluate(return_result=True)
            return val
        except Exception:
            self.status.setText("Ошибка вычисления для памяти")
            return None
    def format_number(self, x: float) -> str:
        if isinstance(x, (int,)):
            return str(x)
        if abs(x) < 1e-6 or abs(x) >= 1e6:
            return f"{x:.10g}"
        return f"{x:.10f}".rstrip('0').rstrip('.')
    def evaluate(self, return_result=False):
        expr = self.display.text().strip()
        if not expr:
            return None if return_result else None
        env = dict(SAFE_FUNCS)
        def fact(n):
            if isinstance(n, float) and n.is_integer():
                n = int(n)
            if not isinstance(n, int) or n < 0:
                raise ValueError("Факториал только для неотрицательных целых")
            return math.factorial(n)
        env["fact"] = fact
        if self.deg_mode:
            env["sin"] = lambda x: math.sin(math.radians(x))
            env["cos"] = lambda x: math.cos(math.radians(x))
            env["tan"] = lambda x: math.tan(math.radians(x))
            env["asin"] = lambda x: math.degrees(math.asin(x))
            env["acos"] = lambda x: math.degrees(math.acos(x))
            env["atan"] = lambda x: math.degrees(math.atan(x))
        else:
            env["sin"] = math.sin
            env["cos"] = math.cos
            env["tan"] = math.tan
            env["asin"] = math.asin
            env["acos"] = math.acos
            env["atan"] = math.atan
        try:
            prepared = expr.replace("^", "**")
            out = []
            i = 0
            while i < len(prepared):
                if prepared[i].isdigit() or (prepared[i] == '.' and i + 1 < len(prepared) and prepared[i+1].isdigit()):
                    start = i
                    while i < len(prepared) and (prepared[i].isdigit() or prepared[i] == '.'):
                        i += 1
                    num = prepared[start:i]
                    if i < len(prepared) and prepared[i] == '%':
                        out.append(f"({num}/100)")
                        i += 1
                    else:
                        out.append(num)
                else:
                    out.append(prepared[i])
                    i += 1
            prepared = "".join(out)

            result = eval(prepared, {"__builtins__": {}}, env)
            if return_result:
                return result
            self.display.setText(self.format_number(result))
        except Exception as ex:
            self.status.setText(f"Ошибка: {ex}")

def main():
    app = QApplication(sys.argv)
    w = EngineerCalc()
    w.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()