
import ast
import operator
from kivy.app import App
from kivy.clock import Clock
from kivy.animation import Animation
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.graphics import Color, RoundedRectangle

Window.clearcolor = (0.035, 0.05, 0.045, 1)

GREEN = (0.25, 1, 0.48, 1)
DARK = (0.07, 0.10, 0.09, 1)
BUTTON = (0.12, 0.17, 0.14, 1)


def safe_calculate(expression):
    operations = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
        ast.UAdd: operator.pos,
        ast.USub: operator.neg
    }

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value
            raise ValueError("Invalid number")

        if isinstance(node, ast.BinOp):
            op = type(node.op)
            if op not in operations:
                raise ValueError("Invalid operation")
            return operations[op](
                evaluate(node.left),
                evaluate(node.right)
            )

        if isinstance(node, ast.UnaryOp):
            op = type(node.op)
            if op not in operations:
                raise ValueError("Invalid operation")
            return operations[op](evaluate(node.operand))

        raise ValueError("Invalid expression")

    result = evaluate(ast.parse(expression, mode="eval"))

    if not isinstance(result, (int, float)):
        raise ValueError("Invalid result")

    if abs(result) > 1e100:
        raise ValueError("Number too large")

    return result


class CalculatorApp(App):

    def build(self):
        self.expression = ""

        root = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=12
        )

        title = Label(
            text="[b]JAVILLA[/b] [color=33ff77]CALCULATOR 2.0[/color]",
            markup=True,
            font_size=23,
            size_hint_y=0.13
        )
        root.add_widget(title)

        display_box = BoxLayout(
            orientation="vertical",
            size_hint_y=0.27,
            padding=15
        )

        with display_box.canvas.before:
            Color(*DARK)
            self.bg = RoundedRectangle(
                pos=display_box.pos,
                size=display_box.size,
                radius=[20]
            )

        display_box.bind(
            pos=self.update_bg,
            size=self.update_bg
        )

        self.display = Label(
            text="0",
            color=GREEN,
            font_size=42,
            halign="right",
            valign="middle",
            font_name="RobotoMono"
        )

        self.display.bind(
            size=lambda instance, value:
            setattr(instance, "text_size", value)
        )

        display_box.add_widget(self.display)
        root.add_widget(display_box)

        self.result = Label(
            text="Javilla Calculator",
            color=(0.65, 0.75, 0.68, 1),
            font_size=18,
            size_hint_y=0.12
        )
        root.add_widget(self.result)

        buttons = [
            ["AC", "DEL", "%", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "−"],
            ["1", "2", "3", "+"],
            ["00", "0", ".", "="]
        ]

        grid = GridLayout(
            cols=4,
            spacing=9,
            size_hint_y=0.48
        )

        for row in buttons:
            for value in row:
                btn = Button(
                    text=value,
                    font_size=25,
                    bold=True,
                    background_normal="",
                    background_color=self.button_color(value),
                    color=GREEN if value in ["=", "+", "−", "×", "÷"] else (1, 1, 1, 1)
                )

                btn.bind(
                    on_press=self.animate_button,
                    on_release=lambda instance, v=value:
                    self.press(v)
                )

                grid.add_widget(btn)

        root.add_widget(grid)

        return root

    def update_bg(self, instance, value):
        self.bg.pos = instance.pos
        self.bg.size = instance.size

    def button_color(self, value):
        if value == "=":
            return (0.10, 0.45, 0.23, 1)
        if value in ["AC", "DEL"]:
            return (0.35, 0.15, 0.15, 1)
        if value in ["+", "−", "×", "÷", "%"]:
            return (0.13, 0.27, 0.19, 1)
        return BUTTON

    def animate_button(self, button):
        original = button.background_color[:]

        anim = Animation(
            background_color=(0.25, 0.65, 0.35, 1),
            duration=0.08
        ) + Animation(
            background_color=original,
            duration=0.12
        )

        anim.start(button)

    def press(self, value):
        if value == "AC":
            self.expression = ""
            self.display.text = "0"
            self.result.text = "Cleared"
            return

        if value == "DEL":
            self.expression = self.expression[:-1]
            self.update_display()
            return

        if value == "=":
            self.calculate()
            return

        symbols = {
            "×": "*",
            "÷": "/",
            "−": "-"
        }

        self.expression += symbols.get(value, value)
        self.update_display()

    def update_display(self):
        self.display.text = self.expression or "0"

    def calculate(self):
        if not self.expression:
            return

        try:
            answer = safe_calculate(self.expression)

            if isinstance(answer, float) and answer.is_integer():
                answer = int(answer)

            self.result.text = "= " + str(answer)

            Animation(
                font_size=54,
                duration=0.15
            ).start(self.display)

            self.display.text = str(answer)

            Clock.schedule_once(
                lambda dt: Animation(
                    font_size=42,
                    duration=0.2
                ).start(self.display),
                0.2
            )

            self.expression = str(answer)

        except ZeroDivisionError:
            self.result.text = "Cannot divide by zero"
        except Exception:
            self.result.text = "Invalid calculation"

            Animation(
                color=(1, 0.2, 0.2, 1),
                duration=0.2
            ).start(self.display)

            Clock.schedule_once(
                lambda dt: Animation(
                    color=GREEN,
                    duration=0.3
                ).start(self.display),
                0.5
            )


if __name__ == "__main__":
    CalculatorApp().run()
