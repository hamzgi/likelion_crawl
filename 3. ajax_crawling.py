import requests
import csv

# Open-Meteo - 서울 날씨
url = "https://api.open-meteo.com/v1/forecast?latitude=37.5665&longitude=126.9780&current_weather=true&hourly=temperature_2m,precipitation_probability,windspeed_10m&timezone=Asia/Seoul&forecast_days=3"

req = requests.get(url)
print("상태코드:", req.status_code)

# HTML 파싱 없이 바로 JSON → 딕셔너리
data = req.json()

# 현재 날씨 확인
current = data["current_weather"]
print("=== 서울 현재 날씨 ===")
print("기온:", current["temperature"], "C")
print("풍속:", current["windspeed"], "km/h")
print("시각:", current["time"])
print()

# 시간별 예보 CSV 저장
output_file = open("weather.csv", "w", encoding="utf-8-sig", newline="")
writer = csv.writer(output_file)
writer.writerow(["시각", "기온(C)", "강수확률(%)", "풍속(km/h)"])

times = data["hourly"]["time"]
temps = data["hourly"]["temperature_2m"]
rain  = data["hourly"]["precipitation_probability"]
wind  = data["hourly"]["windspeed_10m"]

for i in range(len(times)):
    writer.writerow([times[i], temps[i], rain[i], wind[i]])

output_file.close()
print("weather.csv 저장 완료")
