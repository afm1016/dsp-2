import flet as ft
import requests

def main(page: ft.Page):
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

            for date, weather in zip(dates, area["weathers"]):
                forecast_view.controls.append(
                    ft.Text(f"{date[:10]}  {weather}")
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
