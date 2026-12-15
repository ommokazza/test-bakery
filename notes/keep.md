# 지킬 기능 체크리스트

한 줄 = 「유저가 하는 일 → 보이는 결과」. 값은 2022년 원본(`.venv`, 포트 8040)에서 2026-12-15에 직접 확인한 것이다.
`[확인]` = 원본 화면/응답에서 확인함. `[추가]` = request.md에 없지만 화면에서 찾아 사용자가 넣기로 한 줄(2026-12-15).

## request.md의 8줄 (모두 확인함)
1. [확인] 메뉴: 홈 상단 메뉴가 Breads · Locations · Blog · Gallery · Contact Us · About 순서로 나오고, 링크가 /breads/ · /locations/ · /blog/ · /gallery/ · /contact-us/ · /about/ 로 간다. 375px에서는 ☰(`aria-label="Mobile menu"`)를 누르면 메뉴가 열리고(`aria-expanded=true`) 항목 6개가 보인다
2. [확인] 블로그: /blog/ 글 순서가 The Great Icelandic Baking Show → Desserts with Benefits → Bread and Circuses → The Joy of (Baking) Soda → The Greatest Thing Since Sliced Bread → Tracking Wild Yeast 이다. 태그 yeast(/blog/tags/yeast/)를 누르면 Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda 세 글만 남는다. 태그는 baking · dessert · fermentation · fire · grain · sandwich · soda · yeast 여덟이다
3. [확인] 빵: /breads/ 에서 빵마다 「Origin / Type」이 보인다 — 예: Bolani = Afghanistan / Flatbread, Anadama = United States (New England) / Yeast bread, Bagel = Polish/Ashkenazi Jewish / Yeast bread. 목록은 11종이다
4. [확인] 매장: /locations/reykjavik/ 에 영업시간(MON 9 a.m. - 6 p.m. … SUN Closed)과 영업 상태 문구가 보인다. 이 문구(예: 「Sorry, this location is currently closed」)는 현재 시각에 따라 바뀐다 → 테스트에서 시각을 고정해야 한다. 매장은 6곳(Hof · Reykjavik · Vik · Selfoss · Höfn · Akranes)이다
5. [확인] 검색: /search/?q=bread → 빵(Bagel Bread · Black bread)과 글 네 편(Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread)이 나온다. q=Reykjavik → 매장 Reykjavik. q=ice → 매장 여섯. 없는 말(zzzz) → 「No results found」, 빈 검색 → 「You didn't search for anything!」
6. [확인] 문의: /contact-us/ 에서 Subject · Your Name · Your Email · Purpose(Comment · Question · Feedback) · Body를 보내면 「Thanks! We've received your message and will get back to you shortly.」가 뜨고 제출이 저장된다
7. [확인] 외부 연동 API: /api/v2/pages/ 의 total_count는 30이고, 항목은 id · meta{type, detail_url, html_url, slug, first_published_at, locale} · title이다. 형태는 홈 id 60 「Welcome to the Wagtail Bakery!」(base.HomePage) · Breads id 3 · Anadama id 34 … 이다. limit이 20을 넘으면 400이다. /api/v2/images/ total_count 37, /api/v2/documents/ total_count 0
8. [확인] 데이터: 페이지 31(루트 포함, API는 30) · 이미지 37 · 문서 0 · 문의 제출 1건(2019년 Scot Hacker)

## 추가한 줄 (사용자가 고름: 홈 구성 · 갤러리/소개/404 · 원본의 버그 표시)
- [추가] 홈: 제목 「Welcome to the Wagtail Bakery!」, 빵 4개(Anadama · Anpan · Appam · Arepa) · 매장 3곳(Hof · Reykjavik · Vik) · 블로그 6편(Tracking Wild Yeast · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread · Desserts with Benefits)이 나온다 — 블로그 목록과 순서가 다르다
- [추가] 갤러리 /gallery/ 와 소개 /about/ 이 200으로 열린다(갤러리는 이미지 모음)
- [추가] 없는 주소는 404 화면이 나온다
- [추가] 원본 동작: /breads/?page=2 · ?page=99 도 같은 11종을 보여 준다(쪽이 하나뿐이라 마지막 쪽으로 간다). 지키고 표시만 한다
- [추가] /sitemap.xml 은 200이고 주소가 http://127.0.0.1:8000/ 로 시작한다(사이트 설정의 호스트). 지키고 표시만 한다
- [추가] 매장 주소 slug가 이름과 다르다 — Hof = /locations/new-york/, Vik = /locations/london/ (원본의 데이터 특성). 지키고 표시만 한다
