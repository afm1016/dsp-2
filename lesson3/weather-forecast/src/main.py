import flet as ft
import requests
import json
from pathlib import Path

def main(page: ft.Page):
    # 初期テーマ
    page.theme_mode = ft.ThemeMode.SYSTEM
    # 天気コードの対応表を読み込む
    weather_path = Path(__file__).parent / "assets" / "天気コード.json"

    with open(weather_path, encoding="utf-8") as f:
        weather_codes = json.load(f)

    # 天気予報をカード形式で表示
    def weather_card(date, weather, weather_code,
                     low="", high="", station=""):
        icon = weather_codes.get(weather_code, [""])[0]
        weather = "".join(weather.split())

        low = f"{low}℃" if low else "--"
        high = f"{high}℃" if high else "--"

        controls = [
            ft.Text(
                date[5:10].replace("-", "/"),
                size=16,
                weight=ft.FontWeight.BOLD
            ),
            ft.Container(
                content=ft.Image(
                    src=f"weather/{icon}",
                    width=65,
                    height=65
                ) if icon else None,
                height=65
            ),
            ft.Container(
                content=ft.Text(
                    weather,
                    size=14,
                    text_align=ft.TextAlign.CENTER,
                    max_lines=3,
                    overflow=ft.TextOverflow.ELLIPSIS,
                    tooltip=weather
                ),
                height=60,
                alignment=ft.Alignment.CENTER
            ),
            ft.Row(
                controls=[
                    ft.Text(low, color=ft.Colors.BLUE_400),
                    ft.Text("/"),
                    ft.Text(high, color=ft.Colors.RED_400)
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=5
            ),
            ft.Text(
                station or " ",
                size=11,
                color=ft.Colors.ON_SURFACE_VARIANT,
                max_lines=1
            )
        ]

        return ft.Container(
            content=ft.Column(
                controls=controls,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=5
            ),
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            border_radius=12,
            padding=12,
            col={"xs": 12, "sm": 6, "md": 4, "lg": 3}
        )
    
    # 地域データの取得
    url = "https://www.jma.go.jp/bosai/common/const/area.json"
    area_data = requests.get(url, timeout=10).json()

    # 地方区分と府県予報区を取得
    centers = area_data["centers"]
    offices = area_data["offices"]

    # 天気予報区域と気温予報地点の対応表
    forecast_areas = requests.get(
        "https://www.jma.go.jp/bosai/forecast/const/forecast_area.json",
        timeout=10
    ).json()

    weekly_areas = requests.get(
        "https://www.jma.go.jp/bosai/forecast/const/week_area.json",
        timeout=10
    ).json()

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
        # 選択中の地域をハイライト
        for center_tile in area_list:
            for office_tile in center_tile.controls:
                office_tile.selected = (office_tile.data == code)
        # 予報データ取得先の例外処理
        forecast_code = {
            "014030": "014100",
            "460040": "460100"
        }.get(code, code)

        url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{forecast_code}.json"
        print("選択した地域:", offices[code]["name"])
        print("アクセス先:", url)

        try:
            response = requests.get(url, timeout=10)
            print("HTTPステータス:", response.status_code)

            response.raise_for_status()
            forecast_data = response.json()

        except requests.exceptions.RequestException as error:
            print("データ取得エラー:", error)

            forecast_view.controls.clear()
            forecast_view.controls.append(
                ft.Text("天気予報を取得できませんでした。")
            )
            page.update()
            return

        print(forecast_data[0].keys())

        # 日付・地点ごとに気温を整理
        temperatures = {}
        station_names = {}

        # 週間気温予報
        temp_series = forecast_data[1]["timeSeries"][1]

        for area in temp_series["areas"]:
            station_code = area["area"]["code"]
            station_names[station_code] = area["area"]["name"]

            for date, low, high in zip(
                temp_series["timeDefines"],
                area["tempsMin"],
                area["tempsMax"]
            ):
                temperatures[(station_code, date[:10])] = [low, high]

        # 短期気温予報
        temp_series = forecast_data[0]["timeSeries"][2]
        report_date = forecast_data[0]["reportDatetime"][:10]

        for area in temp_series["areas"]:
            station_code = area["area"]["code"]
            station_names[station_code] = area["area"]["name"]

            for date, temp in zip(
                temp_series["timeDefines"], area["temps"]
            ):
                values = temperatures.setdefault(
                    (station_code, date[:10]), ["", ""]
                )

                if temp:
                    if date[11:13] == "00" and date[:10] > report_date:
                        values[0] = temp
                    elif date[11:13] == "09":
                        values[1] = temp

        # 短期予報から日付と天気を取得
        weather_series = forecast_data[0]["timeSeries"][0]
        dates = weather_series["timeDefines"]

        # 前回の表示内容を消去
        forecast_view.controls.clear()

        forecast_view.controls.append(
            ft.Text(
                offices[code]["name"],
                size=30,
                weight=ft.FontWeight.BOLD
            )
        )

        forecast_view.controls.append(
            ft.Divider(
                height=20,
                thickness=1,
                color=ft.Colors.OUTLINE_VARIANT
            )
        )

        forecast_view.controls.append(
            ft.Text(f"【今後{len(dates)}日間の天気予報】", size=22)
        )

        for area in weather_series["areas"]:
            if not any(
                mapping["class10"] == area["area"]["code"]
                for mapping in forecast_areas.get(code, [])
            ):
                continue
            forecast_view.controls.append(
                ft.Text(area["area"]["name"], size=20)
            )

            cards = []

            for date, weather, weather_code in zip(
                dates, area["weathers"], area["weatherCodes"]
            ):
                # 対応する気温予報地点を取得
                station_code = ""

                for mapping in forecast_areas.get(code, []):
                    if mapping["class10"] == area["area"]["code"]:
                        station_code = mapping["amedas"][0]
                        break

                low, high = temperatures.get(
                    (station_code, date[:10]), ["", ""]
                )

                cards.append(
                    weather_card(
                        date, weather, weather_code,
                        low, high,
                        station_names.get(station_code, "")
                    )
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
            ft.Text("【週間天気予報】", size=22)
        )

        for area in weekly_series["areas"]:
            if not any(
                mapping["week"] == area["area"]["code"]
                for mapping in weekly_areas.get(code, [])
            ):
                continue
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

                  # 週間予報に対応する気温予報地点
                station_code = ""

                for mapping in weekly_areas.get(code, []):
                    if mapping["week"] == area["area"]["code"]:
                        station_code = mapping["amedas"]
                        break

                low, high = temperatures.get(
                    (station_code, date[:10]), ["", ""]
                )

                cards.append(
                    weather_card(
                        date, weather, weather_code,
                        low, high,
                        station_names.get(station_code, "")
                    )
                )

            forecast_view.controls.append(
                ft.ResponsiveRow(
                    controls=cards,
                    spacing=10,
                    run_spacing=10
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
                    on_click=select_area,
                    content_padding=ft.Padding.only(left=32, right=16, top=0, bottom=0),
                    selected=False,
                    selected_tile_color="#374F65",
                    selected_color=ft.Colors.WHITE
                )
            )

        area_list.append(
            ft.ExpansionTile(
                title=ft.Text(center["name"]),
                subtitle=ft.Text(center_code),
                controls=office_list
            )
        )
    # テーマの切り替え
    def change_theme(e):
        page.theme_mode = e.control.data

        for item in theme_menu.items:
            item.checked = (item.data == page.theme_mode)

        page.update()
    # テーマ選択メニュー
    theme_menu = ft.PopupMenuButton(
        icon=ft.Icons.SETTINGS,
        icon_color=ft.Colors.WHITE,
        tooltip="テーマ設定",
        items=[
            ft.PopupMenuItem(
                content="ライトモード",
                data=ft.ThemeMode.LIGHT,
                checked=False,
                on_click=change_theme
            ),
            ft.PopupMenuItem(
                content="ダークモード",
                data=ft.ThemeMode.DARK,
                checked=False,
                on_click=change_theme
            ),
            ft.PopupMenuItem(
                content="システム設定に従う",
                data=ft.ThemeMode.SYSTEM,
                checked=True,
                on_click=change_theme
            )
        ]
    )
    page.title = "天気予報アプリ"
    page.padding = 0
    page.spacing = 0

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
                    ft.Text("Source:気象庁", color=ft.Colors.WHITE),
                    theme_menu
                ]
            ),
            bgcolor=ft.Colors.BLUE_GREY_900,
            padding=ft.Padding.symmetric(horizontal=20, vertical=15)
        ),
        ft.Container(
            content=ft.Row(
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
            ),
            padding=15,
            expand=True
        )
    )


if __name__ == "__main__":
    ft.run(main)