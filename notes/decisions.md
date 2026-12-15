# 결정 기록 — 내가 정한 판단과 까닭

| 날짜 | 결정 | 까닭 |
|---|---|---|
| 2026-12-15 | 교안(`modernize-챌린지.html`)을 따른다. 커밋·푸시는 사용자가 승인하면 Claude가 한다 | 교안은 「커밋은 내가 한다」지만, 단계마다 커밋·푸시하라는 사용자의 지시를 따른다. 승인 없이는 커밋하지 않는다 |
| 2026-12-15 | 새 작업은 `main`에서 딴 `modernize` 브랜치. 이전 시도는 `modernize-v1`에 보존 | 사용자 지시 |
| 2026-12-15 | `keep.md`에 request 8줄 + 6줄을 둔다(홈 구성 · 갤러리 · 소개 · 404 · 원본의 버그 표시 3가지) | 사용자가 고름. 원본의 버그는 고치지 않고 지키며 표시만 한다 |
| 2026-12-15 | 풀 문제는 1~8 모두 | 사용자가 고름. 완료 조건 4개를 모두 채우려면 프런트(6 · 7)와 취약점 재확인(8)까지 필요하다 |
| 2026-12-15 | 옛 마이그레이션 8개는 import 경로만 고쳐 이력을 유지한다 | 사용자가 고름. 기존 DB(wagtailcore 0066까지 적용)를 그대로 올릴 수 있다 |
| 2026-12-15 | modeladmin → `SnippetViewSet` · `SnippetViewSetGroup` | 8.1에서 `wagtail.contrib.modeladmin` import가 실패한다. 공식 대체이며 외부 패키지를 더하지 않는다. 관리 화면은 범위 밖이므로 서버가 뜨고 로그인 화면이 열리는 것만 본다 |
| 2026-12-15 | jQuery · bootstrap.js · html5shiv · respond → 바닐라 `static/js/main.js`. bootstrap.css 3는 그대로 | 지원이 끝난 JS를 없애되 화면은 원본과 같아야 한다. CSS를 안 바꾸면 화면이 같다 |
| 2026-12-15 | FontAwesome → 관리자는 내장 아이콘, 화면은 인라인 SVG | `wagtailfontawesome`는 `pkg_resources`에 기대고 목표 판에서 쓰지 않는다 |
| 2026-12-15 | `production.txt` · Docker · Heroku · Vagrant · gitpod · `runtime.txt`는 범위 밖 | 로컬에서 검증할 수 없다. 5단계 보고에 남은 일로 적는다 |
| 2026-12-15 | 교안 복사본 `modernize-챌린지.html`은 `.git/info/exclude`로 커밋에서 뺀다 | 교안에 정답이 들어 있어 실습 폴더에 두지 말라고 한다. 저장소에는 올리지 않는다 |
| 2026-12-15 | 테스트 데이터는 `loaddata`(fixture)로 넣고 `load_initial_data`는 쓰지 않는다. 이미지는 임시 `MEDIA_ROOT`에 복사해 쓴다 | `load_initial_data`는 이미지를 저장소의 `bakerydemo/media`에 다시 저장해 같은 이름이면 이름을 바꿔 중복으로 쌓는다. 테스트가 저장소를 건드리면 안 된다 |
| 2026-12-15 | 영업 상태는 시각을 수요일 10:00 · 일요일 10:00 · 토요일 23:30으로 고정해서 본다 | `locations/models.py`의 `datetime.now()`에 의존한다. 시각을 고정하지 않으면 테스트가 시각에 따라 깨진다 |
| 2026-12-15 | 기대값은 관찰 함수(`tests/observe.py`)로 원본에서 한 번 뽑는다. 쓰는 길은 `tests/capture_expected.py` 하나이고 이미 있으면 멈춘다 | 사람이 옮겨 적으면 오타가 정답이 된다. 같은 함수를 테스트도 쓰므로 비교 조건이 같다. 쓰기 전에 사용자가 승인했다 |
| 2026-12-15 | 기대값은 관찰마다 DB 변경을 되돌린 상태에서 뽑는다 | 처음에는 문의 폼 제출이 다음 관찰(K8의 제출 수)에 새서 2건으로 기록됐다. 테스트는 메서드마다 되돌려 1건이므로 맞추었다 |
| 2026-12-15 | 태그 링크는 `follow=True`로 따라간다 | 원본 링크가 끝에 `/`가 없어 301을 돌려준다. 브라우저는 따라가므로 테스트도 따라가야 유저가 보는 결과다 |
| 2026-12-15 | 테스트에서 ☰의 실제 열림은 보지 않는다(마크업 연결까지) | 테스트 클라이언트는 JS를 돌리지 않는다. 5단계에 Playwright로 사람이 본다 |
| 2026-12-15 | 베이스라인 커밋에서 `Edit(/tests/**)`를 deny에 더해 `tests/`를 잠근다 | 3부에서 사용자가 고른 구멍 막기(베이스라인 뒤 `tests/` 잠금) |
| 2026-12-15 | 예제 데이터(fixture)를 새 판에 맞게 고친다: 모델 이름 2개, `permission_type`→`permission` 자연 키 6곳, 페이지 31개에 `locale: 1` | 새 판에서는 `loaddata`가 통과하지 못한다(gap.md N1~N3). 데이터 값은 바꾸지 않고 형식만 바꿨다. 이 fixture는 `load_initial_data`와 테스트가 같이 쓴다 |
| 2026-12-15 | 모델 5개(`People` · `FooterText` · `Country` · `BreadIngredient` · `BreadType`)의 `@register_snippet`을 지우고 `wagtail_hooks.py`의 `SnippetViewSetGroup` 두 개로만 등록한다 | 같은 모델을 두 번 등록하면 충돌한다. 원본에서는 스니펫 메뉴와 modeladmin 메뉴 양쪽에 보이던 것이 새 판에서는 「Bread Categories」 · 「Bakery Misc」 안에만 보인다(관리 화면은 범위 밖) |
| 2026-12-15 | 관리자 메뉴 아이콘을 `fa-suitcase`→`folder-open-inverse`, `fa-users`→`group`, `fa-cutlery`→`cogs`로 바꾼다. 블록 아이콘은 `fa-quote-left`→`openquote`, `fa-paragraph`→`pilcrow`, `fa-s15`→`media` | Wagtail 내장 SVG 아이콘 중 가장 가까운 것. 8.1에는 식기(cutlery) 아이콘이 없다 |
| 2026-12-15 | 화면 아이콘은 `templates/includes/icons.html`의 `<symbol>` 모음(FontAwesome 4.7 글꼴 파일의 글리프 경로 그대로)을 쓰고, 크기는 원본 측정값(푸터 2em 정사각, 원 지름 1.714em, 홈 아이콘 13×14px)에 맞춘다 | 모양을 새로 그리면 화면이 달라진다. 원본 글리프 경로를 그대로 옮기면 캡처 비교에서 같다. 글꼴 라이선스는 SIL OFL 1.1 |
| 2026-12-15 | `main.js`는 ☰ 접기(높이 전환 포함)와 드롭다운만 한다. Esc는 포커스가 드롭다운 안일 때만 닫는다 | 원본(bootstrap.js 3.3.7)과 같은 클래스 · aria 변화를 낸다. 같은 측정으로 확인함(375px ☰: 높이 337px, 열림 · 닫힘 상태 모두 일치) |
| 2026-12-15 | 새 마이그레이션 4개(`base 0007` `blog 0004` `breads 0004` `locations 0005`)를 만든다. 옛 마이그레이션은 import 경로만 고친다 | 블록 아이콘 · StreamField 정의 · 새 판의 필드 정의가 바뀌었다. 복사본 DB에 올려 64개가 오류 없이 적용됨을 확인 |
| 2026-12-15 | K5 검색 기대값에서 `bread`의 `Bagel`을 뺀다(사용자가 고름: 기대값을 고친다). 고친 곳: `tests/expected/k5_search.json`의 `bread` 3건(`page` 없음 · 2 · abc)의 `text`와 `results` 6곳 | 원본(2.16)은 이미지 색인 항목을 번호만으로 페이지에 이어(이미지 pk 39 「Rye Bread」 ↔ 페이지 pk 39 `Bagel`) 본문에 「bread」가 없는 Bagel을 결과에 냈다(gap.md N7). 새 판 결과가 맞다. 사람이 `fix_k5_expected.py`로 직접 고쳤고, 스크립트는 바뀌는 곳이 정확히 6곳일 때만 쓰며 복사본의 결과가 새 판의 실제 출력과 같음을 먼저 확인했다 |
| 2026-12-15 | 홈 CTA 단추의 화살표(CSS `:before`의 FontAwesome 글리프 `\f18e`)를 SVG 마스크로 바꾼다(`static/img/arrow-circle-o-right.svg`) | 새 판에서 글꼴이 없어 빈 칸으로 깨졌다(gap.md N10). 템플릿의 `fa-*`는 SVG로 바꿨지만 CSS의 글리프 문자는 놓쳤다. 같은 글리프 경로 · 같은 상자 크기로 그려 캡처 비교에서 같다 |
| 2026-12-15 | 화면 전후 비교는 홈 3장(데스크톱 전체 · 375px 닫힘 · 열림)만 캡처로 한다. 나머지 화면은 기능 테스트 14개가 지킨다 | 1단계에서 캡처한 것이 홈 3장뿐이다. 다른 화면의 전(前) 캡처는 원본을 다시 띄워야 하고, 원본 코드는 이제 `.venv`로 작업본 DB를 열 수 없다 |
