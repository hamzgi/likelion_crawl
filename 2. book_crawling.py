import requests
import csv
from bs4 import BeautifulSoup

url = "https://books.toscrape.com/"

req = requests.get(url)
print("상태코드:", req.status_code)

soup = BeautifulSoup(req.text, "html.parser")

# 책 목록 추출 (F12로 클래스 확인 후 ??? 채우기)
books = soup.select("???")
print("찾은 책 수:", len(books))

output_file = open("books.csv", "w", encoding="utf-8-sig", newline="")
writer = csv.writer(output_file)
writer.writerow(["제목", "가격", "재고", "별점"])

for book in books:
    title  = book.select_one("???").get("title")
    price  = book.select_one("???").get_text(strip=True)
    stock  = book.select_one("???").get_text(strip=True)
    rating = book.select_one("???").get("class")[1]
    writer.writerow([title, price, stock, rating])

output_file.close()
print("books.csv 저장 완료")
