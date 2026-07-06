#!/usr/bin/env python3
"""
Quotes.toscrape.com 태그 전체 크롤러

사용법:
  python quotes_to_html.py TAG

결과:
  quotes_<TAG>.csv
  quotes_<TAG>.html

의존성: requests, beautifulsoup4
"""
from __future__ import annotations

import argparse
import csv
import html as html_lib
import os
import sys
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup


BASE = "https://quotes.toscrape.com"


def fetch_page(session: requests.Session, url: str) -> BeautifulSoup:
    r = session.get(url)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")


def crawl_tag(tag: str) -> list[dict]:
    session = requests.Session()
    page_url = f"{BASE}/tag/{tag}/"
    results: list[dict] = []
    authors_cache: dict[str, dict] = {}

    while True:
        print(f"크롤링: {page_url}")
        try:
            soup = fetch_page(session, page_url)
        except requests.HTTPError as e:
            print("페이지를 불러오는 동안 오류가 발생했습니다:", e)
            break

        quote_divs = soup.select("div.quote")
        if not quote_divs:
            print("해당 태그에 인용문이 없습니다 또는 마지막 페이지입니다.")
            break

        for q in quote_divs:
            text_tag = q.find("span", class_="text")
            author_tag = q.find("small", class_="author")
            author_link_tag = q.find("a", href=True)

            text = text_tag.get_text(strip=True) if text_tag else ""
            author = author_tag.get_text(strip=True) if author_tag else ""
            author_href = author_link_tag["href"] if author_link_tag else None

            born_date = ""
            born_location = ""

            if author_href:
                author_url = BASE + author_href
                if author_url in authors_cache:
                    meta = authors_cache[author_url]
                    born_date = meta.get("born_date", "")
                    born_location = meta.get("born_location", "")
                else:
                    try:
                        a_soup = fetch_page(session, author_url)
                        bd = a_soup.select_one("span.author-born-date")
                        bl = a_soup.select_one("span.author-born-location")
                        born_date = bd.get_text(strip=True) if bd else ""
                        born_location = bl.get_text(strip=True) if bl else ""
                    except requests.HTTPError:
                        born_date = ""
                        born_location = ""
                    authors_cache[author_url] = {"born_date": born_date, "born_location": born_location}

            results.append({
                "quote": text,
                "author": author,
                "born_date": born_date,
                "born_location": born_location,
            })

        next_link = soup.select_one("li.next > a")
        if next_link and next_link.get("href"):
            page_url = BASE + next_link["href"]
            time.sleep(0.4)
            continue
        break

    return results


def write_csv(rows: list[dict], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["quote", "author", "born_date", "born_location"])
        for r in rows:
            writer.writerow([r["quote"], r["author"], r["born_date"], r["born_location"]])


def generate_html(rows: list[dict], out_path: Path, title: str) -> None:
    def esc(s: str) -> str:
        return html_lib.escape(s)

    table_rows = []
    for r in rows:
        table_rows.append(
            """
            <tr>
              <td>{quote}</td>
              <td>{author}</td>
              <td>{born_date}</td>
              <td>{born_location}</td>
            </tr>
            """.format(
                quote=esc(r["quote"]),
                author=esc(r["author"]),
                born_date=esc(r["born_date"]),
                born_location=esc(r["born_location"]),
            )
        )

    html_doc = f"""
<!doctype html>
<html lang="ko">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>{esc(title)}</title>
  <style>
    body {{ font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial; padding: 24px; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ padding: 12px 8px; border: 1px solid #ddd; text-align: left; }}
    th {{ background: #0b5fff; color: white; cursor: pointer; user-select: none; }}
    tr:nth-child(even) {{ background: #f9f9f9; }}
    caption {{ font-size: 1.2rem; margin-bottom: 8px; text-align: left; }}
  </style>
</head>
<body>
  <h1>{esc(title)}</h1>
  <p>CSV에서 변환된 결과 — 열 클릭으로 정렬 가능합니다.</p>
  <table id="quotesTable">
    <thead>
      <tr>
        <th data-col="0">명언</th>
        <th data-col="1">저자</th>
        <th data-col="2">생년월일</th>
        <th data-col="3">출생지</th>
      </tr>
    </thead>
    <tbody>
  __ROWS_PLACEHOLDER__
    </tbody>
  </table>

  <script>
    // 간단한 테이블 정렬 (문자열 기준)
    function sortTable(table, colIndex) {{
      const tbody = table.tBodies[0];
      const rows = Array.from(tbody.querySelectorAll('tr'));
      const asc = table.getAttribute('data-sort-' + colIndex) !== 'asc';
      rows.sort((a, b) => {{
        const A = a.children[colIndex].innerText.trim();
        const B = b.children[colIndex].innerText.trim();
        return A.localeCompare(B, 'en') * (asc ? 1 : -1);
      }});
      rows.forEach(r => tbody.appendChild(r));
      table.setAttribute('data-sort-' + colIndex, asc ? 'asc' : 'desc');
    }}

    document.querySelectorAll('#quotesTable th').forEach(th => {{
      th.addEventListener('click', () => sortTable(document.getElementById('quotesTable'), Number(th.dataset.col)));
    }});
  </script>
</body>
</html>
"""

    # 안전하게 자리표시자 교체
    html_doc = html_doc.replace("__ROWS_PLACEHOLDER__", "\n".join(table_rows))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_doc, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="quotes.toscrape.com 태그 전체 크롤러 및 CSV→HTML 변환")
    parser.add_argument("tag", help="크롤할 태그 이름 (예: love, life)")
    parser.add_argument("--outdir", default="output", help="출력 디렉터리 (기본: output)")
    args = parser.parse_args(argv)

    tag = args.tag.strip()
    if not tag:
        print("유효한 태그를 입력하세요.")
        return 1

    rows = crawl_tag(tag)
    if not rows:
        print("수집된 데이터가 없습니다.")
        return 1

    outdir = Path(args.outdir)
    csv_path = outdir / f"quotes_{tag}.csv"
    html_path = outdir / f"quotes_{tag}.html"

    write_csv(rows, csv_path)
    generate_html(rows, html_path, f"Quotes - tag: {tag}")

    print("완료:")
    print("  CSV ->", csv_path)
    print("  HTML ->", html_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
