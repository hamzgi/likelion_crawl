# pip install requests beautifulsoup4
import requests
import csv
from bs4 import BeautifulSoup

# 검색 키워드
keyword = "멋쟁이사자처럼"

url = f"https://search.naver.com/search.naver?where=news&query={keyword}&sort=1&start=1"

req = requests.get(url)

# requests.get 결과 확인
print("상태코드:", req.status_code)   # 200이면 성공

# requests.get 결과를 HTML 파일로 저장
with open("response.html", "w", encoding="utf-8") as f:
    f.write(req.text)
print("response.html 저장 완료")

# BeautifulSoup : 가져온 HTML을 분석 가능한 형태로 변환
soup = BeautifulSoup(req.text, "html.parser")

# F12에서 확인한 클래스명으로 제목 태그를 모두 찾아 리스트로 반환
titles = soup.select("span.sds-comps-text-type-headline1")
print("찾은 기사 수:", len(titles))  # 몇 개 찾았는지 확인
print()

# csv 형식으로 저장
output_file = open("result.csv", "w", encoding="utf-8-sig", newline="")
writer = csv.writer(output_file)
writer.writerow(["제목", "URL"])

for title in titles:
    text = title.get_text(strip=True)
    link = title.find_parent("a").get("href", "")
    if text:
        writer.writerow([text, link])

output_file.close()
print("result.csv 저장 완료")