import flet as ft
import requests
import json
from pathlib import Path

def main(page: ft.Page):
    # 天気コードの対応表を読み込む
    weather_path = Path(__file__).parent / "assets" / "天気コード.json"

    with open(weather_path, encoding="utf-8") as f:
        weather_codes = json.load(f)

    # 天気アイコンと予報を表示
    def weather_row(date, weather, weather_code):
        icon = weather_codes.get(weather_code, [""])[0]

        controls = []

        if icon and (weather_path.parent / "weather" / icon).is_file():
            controls.append(
                ft.Image(
                    src=f"weather/{icon}",
                    width=50,
                    height=50
                )
            )

        controls.append(
            ft.Text(f"{date[:10]}  {weather}", expand=True)
        )

        return ft.Row(controls=controls)
    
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

            for date, weather, weather_code in zip(
                dates, area["weathers"], area["weatherCodes"]
            ):
                forecast_view.controls.append(
                    weather_row(date, weather, weather_code)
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

            for date, weather_code in zip(
                weekly_dates, area["weatherCodes"]
            ):
                weather = weather_codes.get(
                    weather_code, ["", "", "", "不明"]
                )[3]

                forecast_view.controls.append(
                    weather_row(date, weather, weather_code)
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
                    ft.Text(f"{date[:10]}  最低 {low} / 最高 {high}")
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
    page.add(
        ft.Text("天気予報", size=25),
        ft.Row(
            controls=[
                ft.Column(
                    controls=area_list,
                    scroll=ft.ScrollMode.AUTO,
                    width=250
                ),
                ft.VerticalDivider(),
                forecast_view
            ],
            expand=True
        )
    )


if __name__ == "__main__":
    ft.run(main)
