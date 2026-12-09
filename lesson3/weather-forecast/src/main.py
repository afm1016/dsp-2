import flet as ft
import requests
import json
from pathlib import Path

def main(page: ft.Page):
    # 天気コードの対応表を読み込む
    weather_path = Path(__file__).parent / "assets" / "天気コード.json"

    with open(weather_path, encoding="utf-8") as f:
        weather_codes = json.load(f)

    # 天気予報をカード形式で表示
    def weather_card(date, weather, weather_code):
        icon = weather_codes.get(weather_code, [""])[0]

        controls = [
            ft.Text(
                date[5:10].replace("-", "/"),
                size=16,
                weight=ft.FontWeight.BOLD
            )
        ]

        if icon and (weather_path.parent / "weather" / icon).is_file():
            controls.append(
                ft.Image(
                    src=f"weather/{icon}",
                    width=75,
                    height=75
                )
            )

        controls.append(
            ft.Text(weather, text_align=ft.TextAlign.CENTER)
        )

        return ft.Container(
            content=ft.Column(
                controls=controls,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER
            ),
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            border_radius=12,
            padding=15,
            col={"xs": 12, "sm": 6, "md": 4, "lg": 3}
        )
    
    # 地域データの取得
    url = "https://www.jma.go.jp/bosai/common/const/area.json"
    area_data = requests.get(url, timeout=10).json()

    # 地方区分と府県予報区を取得
    centers = area_data["centers"]
    offices = area_data["offices"]

    # 地域コードと地域名を表示
    for code, office in offices.items():
        print(code, office["name"])

    # 天気予報の表示領域
    forecast_view = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO
    )

    # 選択した地域の天気予報を取得
    def select_area(e):
        code = e.control.data
        url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"
        forecast_data = requests.get(url, timeout=10).json()

        print("選択した地域:", offices[code]["name"])
        print(forecast_data[0].keys())

        # 短期予報から日付と天気を取得
        weather_series = forecast_data[0]["timeSeries"][0]
        dates = weather_series["timeDefines"]

        # 前回の表示内容を消去
        forecast_view.controls.clear()

        forecast_view.controls.append(
            ft.Text(offices[code]["name"], size=25)
        )

        for area in weather_series["areas"]:
            forecast_view.controls.append(
                ft.Text(area["area"]["name"], size=20)
            )

            cards = []

            for date, weather, weather_code in zip(
                dates, area["weathers"], area["weatherCodes"]
            ):
                cards.append(
                    weather_card(date, weather, weather_code)
                )

            forecast_view.controls.append(
                ft.ResponsiveRow(
                    controls=cards,
                    spacing=10,
                    run_spacing=10
                )
            )

        # 週間天気予報
        weekly_series = forecast_data[1]["timeSeries"][0]
        weekly_dates = weekly_series["timeDefines"]

        forecast_view.controls.append(ft.Divider())
        forecast_view.controls.append(
            ft.Text("週間天気予報", size=25)
        )

        for area in weekly_series["areas"]:
            forecast_view.controls.append(
                ft.Text(area["area"]["name"], size=20)
            )

            cards = []

            for date, weather_code in zip(
                weekly_dates, area["weatherCodes"]
            ):
                weather = weather_codes.get(
                    weather_code, ["", "", "", "不明"]
                )[3]

                cards.append(
                    weather_card(date, weather, weather_code)
                )

            forecast_view.controls.append(
                ft.ResponsiveRow(
                    controls=cards,
                    spacing=10,
                    run_spacing=10
                )
            )


        # 週間予報の最高・最低気温
        temp_series = forecast_data[1]["timeSeries"][1]
        temp_dates = temp_series["timeDefines"]

        forecast_view.controls.append(ft.Divider())
        forecast_view.controls.append(
            ft.Text("週間気温予報", size=25)
        )

        for area in temp_series["areas"]:
            forecast_view.controls.append(
                ft.Text(area["area"]["name"], size=20)
            )

            for date, low, high in zip(
                temp_dates, area["tempsMin"], area["tempsMax"]
            ):
                low = f"{low}℃" if low else "--"
                high = f"{high}℃" if high else "--"

                forecast_view.controls.append(
                    ft.Row(
                        controls=[
                            ft.Text(date[:10], expand=True),
                            ft.Text(f"最低 {low}", color=ft.Colors.BLUE_400),
                            ft.Text(f"最高 {high}", color=ft.Colors.RED_400)
                        ]
                    )
                )


        page.update()
    
    # 地域リストを格納するリスト
    area_list = []

    for center_code, center in centers.items():
        office_list = []

        for office_code in center["children"]:
            office_list.append(
                ft.ListTile(
                    title=ft.Text(offices[office_code]["name"]),
                    subtitle=ft.Text(office_code),
                    data=office_code,
                    on_click=select_area
                )
            )

        area_list.append(
            ft.ExpansionTile(
                title=ft.Text(center["name"]),
                subtitle=ft.Text(center_code),
                controls=office_list
            )
        )
    
    page.title = "天気予報アプリ"
    page.padding = 15

    page.add(
        ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.WB_SUNNY, color=ft.Colors.AMBER),
                    ft.Text(
                        "天気予報",
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.WHITE,
                        expand=True
                    ),
                    ft.Text("Source:気象庁", color=ft.Colors.WHITE)
                ]
            ),
            bgcolor=ft.Colors.BLUE_GREY_900,
            border_radius=12,
            padding=15
        ),
        ft.Row(
            controls=[
                ft.Container(
                    content=ft.Column(
                        controls=area_list,
                        scroll=ft.ScrollMode.AUTO
                    ),
                    width=250,
                    padding=10,
                    border_radius=12,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST
                ),
                forecast_view
            ],
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
            expand=True
        )
    )


if __name__ == "__main__":
    ft.run(main)
