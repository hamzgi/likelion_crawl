# Quotes 크롤러 (tag 전체 페이지)

이 저장소에는 `quotes.toscrape.com`의 특정 태그를 전체 페이지 크롤링하여 CSV로 저장하고, 이를 HTML 테이블로 변환하는 스크립트가 포함되어 있습니다.

의존성 설치

```
pip install -r requirements.txt
```

사용법

```
python quotes_to_html.py TAG
```

예시

```
python quotes_to_html.py love
```

실행 후 `output/quotes_<TAG>.csv` 와 `output/quotes_<TAG>.html` 파일이 생성됩니다. HTML 파일을 브라우저로 열면 테이블 형태로 확인할 수 있고, 각 열 헤더를 클릭해 정렬할 수 있습니다.
