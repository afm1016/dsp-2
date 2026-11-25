import flet as ft


def main(page: ft.Page):
    counter = ft.Text("0", size=50, data=0)
    minus_counter = ft.Text("0", size=50, data=0)

    # Hello World
    hello_world = ft.Text("Hello, World!", size=50)

    def increment_click(e: ft.Event[ft.FloatingActionButton]):
        counter.data += 1
        counter.value = str(counter.data)

    def decrement_click(e: ft.Event[ft.FloatingActionButton]):
        minus_counter.data -= 1
        minus_counter.value = str(minus_counter.data)

    page.floating_action_button = ft.FloatingActionButton(
        icon=ft.Icons.ADD, key="increment", on_click=increment_click
    )

    minus_button = ft.FloatingActionButton(
        icon=ft.Icons.REMOVE, key="decrement", on_click=decrement_click
    )

    page.add(
        ft.SafeArea(
            expand=True,
            content=ft.Container(
                content=ft.Row(
                    controls=[hello_world, counter, minus_counter, minus_button],alignment=ft.MainAxisAlignment.CENTER
                ),
                alignment=ft.Alignment.CENTER,
            ),
        )
    )


if __name__ == "__main__":
    ft.run(main)
