# 문제 기록 — 풀 문제 8개(1~8 모두, 사용자가 고름 2026-12-15)

`notes/gap.md`의 줄에서, 올리기를 막는 줄과 `notes/keep.md`의 기능을 깨뜨릴 수 있는 줄만 문제로 올렸다. 문제 하나에 넷을 적는다: 문제 · 근거 · 완료 상태 · 확인 방법.

## 문제 목록

### 문제 1 — 의존성 선언이 목표 판과 충돌한다
- **문제**: `Django<4.1` · `wagtail<2.17`로 묶여 있어 목표 판을 설치할 수 없다. Wagtail 8.1은 Python 3.11 이상, Django 5.2 이상을 요구한다.
- **근거**: gap P1 P2 P3 P4 P6 P8 — `requirements/base.txt:1,3,5`, `setup/lock-2022.txt`
- **완료 상태**: 새 가상환경 `.venv312`(Python 3.12.16)에 Wagtail 8.1 · Django 6.0이 설치되고 `pip check`가 충돌을 알리지 않는다.
- **확인 방법**: `.\.venv312\Scripts\python.exe -m pip show wagtail django` → 8.1.x · 6.0.x, `--version` → 3.12.16
- **얽힘**: 문제 2~5와 함께 풀어야 한다(설치만 되고 코드는 안 돈다).

### 문제 2 — 삭제된 import 경로(`wagtail.core` · 옛 패널)
- **문제**: 앱 코드 10파일이 `wagtail.core.*`와 `edit_handlers`를 import한다. 8.1에서는 모듈이 없다. `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel`은 `FieldPanel`로 바꿔야 한다.
- **근거**: gap C1 C3 C9 — `base/models.py:8-19` · `blog/models.py:13-18` · `breads/models.py:7-14` · `locations/models.py:9-13` · `search/views.py:5` · `urls.py:9` · `settings/base.py:60` 등
- **완료 상태**: 앱 코드에 `wagtail.core` · `edit_handlers` 문자열이 없고 `manage.py check`가 오류 없이 끝난다.
- **확인 방법**: `.\.venv312\Scripts\python.exe manage.py check` · `grep -rn "wagtail.core" bakerydemo --include=*.py`(마이그레이션 제외)가 비어 있다.
- **얽힘**: 문제 3과 함께(마이그레이션 import).

### 문제 3 — 옛 마이그레이션 · StreamField 저장 방식 · DB 올리기
- **문제**: 앱 마이그레이션 8개가 `wagtail.core`를 import해서 `migrate`가 시작되지 않는다. StreamField는 JSON으로 저장하는 방식으로 바뀌었다. 지금 DB는 wagtailcore `0066`까지 적용된 상태다.
- **근거**: gap C2 C4 D1 D2 — `*/migrations/0001_initial.py` 등 8개, `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142`
- **완료 상태**: DB 복사본과 실제 DB에서 `migrate`가 성공하고, 페이지 31 · 이미지 37 · 문서 0 · 문의 제출 1건이 그대로이며, StreamField 본문이 화면에 같은 글로 나온다. `makemigrations --check --dry-run`이 비어 있다.
- **확인 방법**: `.\.venv312\Scripts\python.exe manage.py migrate` · 같은 데이터 수 테스트(keep 8) · `makemigrations --check --dry-run`
- **얽힘**: 문제 2와 함께. 결정(2026-12-15): 옛 마이그레이션은 import 경로만 고쳐 이력을 유지한다.

### 문제 4 — modeladmin이 코어에서 빠졌다
- **문제**: `wagtail.contrib.modeladmin`이 없어서 `base/wagtail_hooks.py`가 import 오류를 낸다. 이것이 `manage.py check`의 첫 실패 지점이다.
- **근거**: gap C5 C7 — `base/wagtail_hooks.py:1-2,24-72`, `settings/base.py:57`
- **완료 상태**: `SnippetViewSet` · `SnippetViewSetGroup`으로 옮겨 서버가 뜬다. 유저 화면은 영향이 없다(관리 화면은 범위 밖이므로 열린다(200)만 본다).
- **확인 방법**: `manage.py check` 통과, 서버에서 `/admin/login/` 200
- **얽힘**: 문제 7(아이콘)과 함께.

### 문제 5 — `Query` 모델이 옮겨져 검색이 깨진다
- **문제**: `search/views.py`가 `wagtail.search.models.Query`를 import한다. 8.1에서는 `wagtail.contrib.search_promotions.models.Query`다. 검색 색인도 다시 만들어야 한다.
- **근거**: gap C6 D3 — `search/views.py:6,36-40`
- **완료 상태**: `/search/?q=bread`가 원본과 같은 결과(빵 2 · 글 4)를 내고, `q=Reykjavik` · `q=ice` · 빈 검색 · 없는 말도 원본과 같다.
- **확인 방법**: keep 5의 테스트(기대값은 원본 출력), 화면에서 `/search/?q=bread`
- **얽힘**: 문제 3(색인 `update_index`).

### 문제 6 — 지원 끝난 화면 JS(jQuery · bootstrap.js)
- **문제**: ☰ 메뉴 접기와 드롭다운이 jQuery 1.12.4 · bootstrap.js 3.3.7에 기댄다.
- **근거**: gap T1 T2 T3 T4 — `templates/base.html:42-43` · `includes/head.html:46-47` · `includes/header.html:8` · `tags/top_menu.html:7`
- **완료 상태**: jQuery · bootstrap.js · html5shiv · respond가 없고, 375px에서 ☰를 누르면 메뉴가 열리고(`collapse in`, `aria-expanded=true`) 다시 누르면 닫힌다. 화면이 원본과 같다.
- **확인 방법**: 375px에서 ☰ 클릭, `notes/screens/before/home-375-open.png`와 견줌, keep 1 테스트
- **얽힘**: 문제 7과 독립.

### 문제 7 — FontAwesome 글꼴 아이콘
- **문제**: `wagtailfontawesome`는 목표 판에서 쓰지 않는다. 화면 아이콘(footer 3개 · 홈 breadcrumb)과 관리자 아이콘이 글꼴로 그려진다.
- **근거**: gap P5 C7 T5 — `includes/head.html:30-31` · `includes/footer.html:9-27` · `tags/breadcrumbs.html:11` · `base/blocks.py:48,59,66` · `base/wagtail_hooks.py:43,51,64`
- **완료 상태**: 패키지가 없고, 화면에 아이콘 4개가 같은 모양과 크기로 보이며 `fa-` 클래스가 없다. 관리자 아이콘은 내장 아이콘이다.
- **확인 방법**: 화면 캡처를 before와 견줌, `grep -rn "fa-\|fontawesome" bakerydemo --include=*.html --include=*.py`(마이그레이션 제외)
- **얽힘**: 문제 4.

### 문제 8 — 알려진 취약점
- **문제**: 140건(pillow 71 · wagtail 37 · django 19 · DRF 7 …).
- **근거**: gap P7 (`pip-audit`)
- **완료 상태**: 목표 판 설치 목록에서 취약점이 0건(또는 남은 것의 목록과 까닭을 적음).
- **확인 방법**: `py -3.14 ..\setup\kituv.py tool run pip-audit -r <설치 목록> --no-deps`
- **얽힘**: 문제 1을 풀면 같이 풀린다.

## 올리지 않은 줄

| gap 줄 | 이유 |
|---|---|
| C8 `USE_L10N` | Django가 무시한다(추측). 한 줄 삭제는 문제 2를 풀 때 같이 한다 |
| C10 영업 상태 시각 의존 | 올리면 달라지는 것이 아니라 테스트를 만들 때 고정할 것(3단계) |
| C11 템플릿 상대 경로 | 올리기와 무관. 테스트를 저장소 맨 위에서 돌린다 |
| C12 `self` · `get_verbose_name` | 8.1에도 있어 영향 없음 |
| C13 그대로 있는 모듈들 | 영향 없음 |
| T6 `glyphicon` · bootstrap.css 3 | 그대로 둔다(결정됨) |
| D4 사이트 호스트 | DB 데이터라 유지됨 |
| `requirements/production.txt` · Docker · Heroku · Vagrant · gitpod · `runtime.txt` | 범위 밖. 5단계 보고에 남은 일로 적는다 |
