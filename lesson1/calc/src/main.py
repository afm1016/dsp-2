from dataclasses import field
import math
import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE

@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK

# 科学計算用UI追加(字崩れ防止)
@ft.control
class ScientificButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_700
    color: ft.Colors = ft.Colors.WHITE
    style: ft.ButtonStyle = field(
        default_factory=lambda: ft.ButtonStyle(
            padding=ft.Padding.symmetric(horizontal=8)
        )
    )

@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 350
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=20)
        # 科学計算用ボタンをscientific_panelにまとめる
        self.scientific_panel = ft.Column(
            visible=False,
            controls=[
                ft.Row(
                    controls=[
                        ScientificButton(content="sin", on_click=self.button_clicked),
                        ScientificButton(content="cos", on_click=self.button_clicked),
                        ScientificButton(content="tan", on_click=self.button_clicked),
                        ScientificButton(content="√x", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="log", on_click=self.button_clicked),
                        ScientificButton(content="ln", on_click=self.button_clicked),
                        ScientificButton(content="x²", on_click=self.button_clicked),
                        ScientificButton(content="eˣ", on_click=self.button_clicked),
                    ]
                ),
            ]
        )
        # モード切り替えボタンの定義
        self.mode_button = ExtraActionButton(
            content="科学計算",
            on_click=self.toggle_mode,
            expand=0,
            height=30,
        )
        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.mode_button],
                    alignment=ft.MainAxisAlignment.END,
                ),
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),
                # 科学計算ボタン追加
                self.scientific_panel,
                ft.Row(
                    controls=[
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    # モード切り替え処理
    def toggle_mode(self, e):
        self.scientific_panel.visible = not self.scientific_panel.visible

        if self.scientific_panel.visible:
            self.mode_button.content = "通常モードに戻る"
        else:
            self.mode_button.content = "科学計算"

        self.update()
    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")

        # エラー状態からの復帰
        if self.result.value == "Error":
            self.result.value = "0"
            self.reset()

        # オールクリア
        if data == "AC":
            self.result.value = "0"
            self.reset()

        # 数字・小数点の入力
        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                if data == ".":
                    self.result.value = "0."
                else:
                    self.result.value = data

                self.new_operand = False

            elif data == "." and "." in self.result.value:
                pass

            else:
                self.result.value = self.result.value + data

        # 科学計算
        elif data in ("sin", "cos", "tan", "√x", "log", "ln", "x²", "eˣ"):
            try:
                num = float(self.result.value)
                result = self.calculate_scientific(num, data)
                self.result.value = self.format_number(result)
                self.new_operand = True

                if self.result.value == "Error":
                    self.reset()

            except (ValueError, OverflowError) as error:
                print(f"計算エラー: {error}")
                self.result.value = "Error"
                self.reset()

        # 四則演算
        elif data in ("+", "-", "*", "/"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )

            if self.result.value == "Error":
                self.reset()
            else:
                self.operand1 = float(self.result.value)
                self.operator = data
                self.new_operand = True

        # 計算結果
        elif data == "=":
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()

        # 百分率
        elif data == "%":
            self.result.value = self.format_number(
                float(self.result.value) / 100
            )
            self.reset()

        # 符号反転
        elif data == "+/-":
            if float(self.result.value) > 0:
                self.result.value = "-" + str(self.result.value)

            elif float(self.result.value) < 0:
                self.result.value = self.format_number(
                    abs(float(self.result.value))
                )

        self.update()

    # 計算結果の表示形式を統一
    def format_number(self, num):
        if not math.isfinite(num):
            return "Error"

        return format(num, ".12g")

    # 科学計算処理
    def calculate_scientific(self, num, operator):
        angle = math.radians(num)

        if operator == "sin":
            if num % 180 == 0:
                return 0
            return math.sin(angle)

        elif operator == "cos":
            if num % 180 == 90:
                return 0
            return math.cos(angle)

        elif operator == "tan":
            if num % 180 == 90:
                raise ValueError
            return math.tan(angle)
        elif operator == "√x":
            return math.sqrt(num)

        elif operator == "log":
            return math.log10(num)

        elif operator == "ln":
            return math.log(num)

        elif operator == "x²":
            return num ** 2

        elif operator == "eˣ":
            return math.exp(num)

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)

        elif operator == "-":
            return self.format_number(operand1 - operand2)

        elif operator == "*":
            return self.format_number(operand1 * operand2)

        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    # create application instance
    calc = CalculatorApp()

    # add application's root control to the page
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)