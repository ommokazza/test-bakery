# 차이 분석 — 현재(legacy-start) → Wagtail 8.1 · Django 6 · Python 3.12

기준: 태그 `legacy-start` 코드. 확인 방법은 줄마다 적었다.
- **확인** = 목표 판을 설치한 임시 가상환경(Wagtail 8.1 · Django 6.0.11 · Pillow 13.0.0)의 소스를 직접 열어 봄, 또는 PyPI 메타데이터, 또는 명령 출력
- **추측** = 아직 실행해 보지 못함(4단계에서 확인)

목표 판 설치: `py -3.14 ..\setup\kituv.py pip install -p <임시 venv> "wagtail~=8.1.0" "django~=6.0.0"` → 성공(wagtail 8.1, django 6.0.11, pillow 13.0.0, willow 1.12.0).
현재 코드로 `manage.py check` → `ModuleNotFoundError: No module named 'wagtail.contrib.modeladmin'`(1단계 재현).

## 1. 패키지

| # | 올리기를 막는 것 | 근거 | 요구하는 범위 | 확인 |
|---|---|---|---|---|
| P1 | Django 4.0 고정 | `requirements/base.txt:1` `Django>=4.0,<4.1` | Wagtail 8.1은 `Django>=5.2`(PyPI 메타데이터). 6.0.11과 함께 설치됨 | 확인 |
| P2 | Wagtail 2.16 고정 | `requirements/base.txt:3` `wagtail>=2.16,<2.17` | 목표 8.1. Wagtail 8.1은 `Python>=3.11`(PyPI) → Python 3.10 환경(`runtime.txt`, `.venv`)에서는 설치 불가 | 확인 |
| P3 | Pillow 9.5.0 | `setup/lock-2022.txt`의 `pillow==9.5.0`. pip-audit 71건 | Wagtail 8.1은 `Pillow>=9.1.0`. 설치된 것은 13.0.0. **9.5.0은 cp312 wheel이 있어 3.12에 설치는 된다**(교안 설명과 다름) | 확인 |
| P4 | DRF 3.15.1 | pip-audit 7건 | Wagtail 8.1은 `djangorestframework>=3.18.0,<4.0`(PyPI) | 확인 |
| P5 | `wagtailfontawesome` | `requirements/base.txt:4`, `settings/base.py:65`. 이 패키지가 `pkg_resources`를 씀(`wagtail_hooks.py:2` 경고) | setuptools를 81에 고정해야 했던 까닭(`lock-2022.txt` 머리말). 목표 판에서는 삭제(결정됨) | 확인 |
| P6 | `django-debug-toolbar` 3.x | `requirements/base.txt:5`, `settings/base.py:66,78`, `urls.py:5,24` | 현행 9.0.0은 `django>=5.2`(PyPI). 3.8.1이 Django 6에서 도는지는 모름 → 9.x로 올림 | 확인(9.0.0 요구) · 추측(3.x 동작) |
| P7 | 취약점 | `pip-audit` 140건: pillow 71 · wagtail 37 · django 19 · DRF 7 · setuptools 3 · soupsieve 3 | 목표 판 목록으로 올린 뒤 다시 센다(5단계) | 확인 |
| P8 | 2022 목록의 나머지(django-filter 21.1 · taggit · treebeard · modelcluster 5.3 …) | `setup/lock-2022.txt` | Wagtail 8.1이 `django-modelcluster>=6.5` · `django-taggit>=5.0` · `django-treebeard>=4.8` · `django-filter>=23.3`을 요구(PyPI). 새 의존성: `django-ninja` · `django-tasks` · `django-permissionedforms` | 확인 |

## 2. 코드

| # | 막는 것 · 깨지는 것 | 근거 (파일:줄) | 목표 판에서 | 확인 |
|---|---|---|---|---|
| C1 | `wagtail.core.*` import | `base/blocks.py:3` · `base/management/commands/load_initial_data.py:8` · `base/models.py:16-17` · `base/templatetags/navigation_tags.py:3` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `search/views.py:5` · `settings/base.py:60` · `urls.py:9` | `No module named 'wagtail.core'`. 새 경로: `wagtail` · `wagtail.models` · `wagtail.fields` · `wagtail.blocks` · `wagtail.urls` | 확인 |
| C2 | 앱 마이그레이션 8개가 `wagtail.core.fields/blocks`를 import | `base/migrations/0001_initial.py` · `0002_auto_20170329_0055.py` · `blog/migrations/0001_initial.py` · `0003_…` · `breads/migrations/0001_initial.py` · `0003_…` · `locations/migrations/0001_initial.py` · `0003_…` | `migrate` 자체가 시작되지 않음. import 경로만 바꿔 이력을 유지하는 쪽(교안 하네스 규칙: 기존 DB를 그대로 올림) | 확인(경로 삭제) · 추측(바꾼 뒤 migrate 성공) |
| C3 | 옛 패널 클래스 | `base/models.py:8-19` · `blog/models.py:13,16,18` · `breads/models.py:7-14` · `locations/models.py:10,13` — `StreamFieldPanel` 7 · `ImageChooserPanel` 12 · `SnippetChooserPanel` 1 · `PageChooserPanel` 4 | `wagtail.admin.edit_handlers` · `wagtail.snippets.edit_handlers`는 없음. `wagtail.images.edit_handlers`는 있으나 `ImageFieldComparison`만 있고 `ImageChooserPanel`은 없음. `PageChooserPanel`은 `wagtail.admin.panels`에 **그대로 있음**(`FieldPanel` 하위 클래스). 나머지는 `FieldPanel`로 | 확인 |
| C4 | StreamField 7곳 | `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` | 8.1의 `StreamField(block_types, use_json_field=True, …)`(`wagtail/fields.py:111`) → `use_json_field`를 안 써도 JSON. DB 열은 텍스트이므로 새 마이그레이션이 필요함 | 확인(시그니처) · 추측(기존 데이터 변환) |
| C5 | modeladmin | `base/wagtail_hooks.py:1-2,24-72` · `settings/base.py:57` | `wagtail.contrib.modeladmin` 없음. `SnippetViewSet`(`wagtail/snippets/views/snippets.py:508`)과 `SnippetViewSetGroup`(`:1274`)이 있음 → 이식(결정됨) | 확인 |
| C6 | `Query` 모델 위치 | `search/views.py:6` `from wagtail.search.models import Query`, `:36-40` `Query.get(...)` · `query.add_hit()` | `wagtail/search/models.py`에는 없고 `wagtail/contrib/search_promotions/models.py:12`(`add_hit` `:21`, `get` `:53`)로 옮겨짐. `search_promotions`는 이미 `settings/base.py:44`에 있음 | 확인 |
| C7 | 관리자 아이콘 `fa-*` | `base/blocks.py:48,59,66` · `base/wagtail_hooks.py:43,51,64` | `wagtailfontawesome`를 빼면 이 아이콘이 안 그려짐(관리 화면은 범위 밖이나 import 오류는 아님). 내장 SVG: `openquote` · `pilcrow` · `media` · `group` · `folder-open-inverse` · `snippet` 등이 있음 | 확인(내장 아이콘) · 추측(`fa-` 아이콘 렌더) |
| C8 | `USE_L10N` | `settings/base.py:152` | Django 6 `global_settings`에 없음(제거됨). 설정 파일에 남아 있어도 무시될 것 | 확인(없음) · 추측(무시) |
| C9 | 코드 이전 도구 | 교안 부록은 `wagtail updatemodulepaths`를 예로 듦 | 8.1 `wagtail/management/commands/`에 없음 → 텍스트 치환(`wagtail.core` → …)으로 직접 바꿈 | 확인 |
| C10 | 영업 상태가 현재 시각에 의존 | `locations/models.py:185-188` `datetime.now()` · `templates/locations/location_page.html:22` | 올려도 동작은 같으나, 테스트에서 시각을 고정해야 함(`bakerydemo.locations.models.datetime`을 대체) | 확인 |
| C11 | 템플릿 경로가 작업 폴더에 의존 | `settings/base.py:97` `'DIRS': ['bakerydemo/templates']` (상대 경로) | 저장소 맨 위에서 실행할 때만 맞음 → 테스트는 맨 위에서 돌려야 함 | 확인(읽음) · 추측(다른 폴더에서 실패) |
| C12 | `self` · `get_verbose_name` 템플릿 변수 | `templates/base.html:7`, `includes/head.html` 등 `self` 20곳 | 8.1에도 있음(`wagtail/models/pages.py:1334` `"self": self`, `:1789` `get_verbose_name`) | 확인 |
| C13 | 그대로 있는 것 | `wagtail.contrib.routable_page` · `forms` · `redirects` · `sitemaps` · `simple_translation` · `search_promotions` · `api.v2` · `embeds` · `locales`, `AbstractEmailForm`, `WagtailAPIRouter` · `PagesAPIViewSet` · 이미지/문서 API 뷰, `wagtail.search.backends.database` | 모두 8.1에 있음 | 확인 |

## 3. 템플릿 · 프런트

| # | 막는 것 | 근거 | 해야 할 일 | 확인 |
|---|---|---|---|---|
| T1 | jQuery 1.12.4 · bootstrap.js 3.3.7 | `templates/base.html:42-43` | 지원이 끝난 JS. ☰ 접기와 드롭다운이 기댐 → 바닐라 `main.js`(결정됨). bootstrap.css 3는 그대로 | 확인 |
| T2 | html5shiv · respond (IE8용) | `templates/includes/head.html:46-47` | 삭제 | 확인 |
| T3 | ☰ 단추 | `templates/includes/header.html:8` `data-toggle="collapse" data-target="#main-navigation"` | `main.js`가 같은 클래스(`collapse` → `collapse in`)와 `aria-expanded`를 바꿔야 화면이 같다(375px에서 확인한 동작) | 확인(원본 동작) |
| T4 | 드롭다운 | `templates/tags/top_menu.html:7` `data-toggle="dropdown"` | 하위 메뉴가 있는 페이지가 있을 때만 쓰임(지금 데이터에서는 하위 메뉴가 안 보임 — 화면에서 못 봄) | 추측 |
| T5 | FontAwesome 글꼴 | `templates/includes/head.html:30-31` `{% load wagtailfontawesome %}` · `{% fontawesome_css %}`, `includes/footer.html:9-27`(아이콘 3), `tags/breadcrumbs.html:11`(홈 아이콘) | 패키지 삭제 → 인라인 SVG로 바꿈(결정됨). 글꼴 아이콘이 사라지면 화면이 달라짐 | 확인 |
| T6 | `glyphicon`(Bootstrap 3 글꼴) | `templates/search/search_box.html:8` | `static/css/bootstrap.min.css`와 `static/fonts/glyphicons-*`가 그대로 있어 유지됨 | 확인 |

## 4. 데이터

| # | 항목 | 근거 | 영향 | 확인 |
|---|---|---|---|---|
| D1 | wagtailcore 마이그레이션 | 작업본 DB는 `0066_collection_management_permissions`까지 적용(`showmigrations`). 8.1 패키지는 `0067`~`0098` | 중간 판을 거치지 않고 `migrate`로 올릴 수 있는 사슬이 있음 | 확인 |
| D2 | StreamField 열(모델 7개) | C4 | 앱 마이그레이션이 텍스트 → JSON을 처리하는지 4단계에서 DB 복사본으로 확인 | 추측 |
| D3 | 검색 색인 | `base/management/commands/load_initial_data.py:42` `call_command('update_index')` | 올린 뒤 색인을 다시 만들어야 검색(keep 5)이 같은 결과를 냄 | 추측 |
| D4 | 사이트 호스트 | `Site`: 127.0.0.1:8000(기본). `/sitemap.xml`이 이 주소로 나옴(keep 추가 줄) | DB 데이터라 그대로 유지됨 | 확인 |
| D5 | 데이터 수 | 페이지 31(루트 포함) · 이미지 37 · 문서 0 · 문의 제출 1건 | 올리기 전후 같아야 함(완료 조건 3) | 확인 |

## 5. keep.md 줄마다 위험

| keep 줄 | 위험 | 근거 행 |
|---|---|---|
| 1 메뉴 · ☰ | 높음 — JS를 바꾼다 | T1 T3 T4 C1(`navigation_tags.py:3`) |
| 2 블로그 순서 · 태그 | 중간 — 모델 · 마이그레이션 | C1 C2 C4, `blog/models.py`의 `RoutablePageMixin`(C13) |
| 3 빵 원산지 · 종류 | 중간 | C1 C2 C4, 스니펫 모델(`breads/models.py`) |
| 4 매장 영업시간 · 상태 | 중간 — 시각 의존 | C10 C1 C4 |
| 5 검색 | 높음 — import가 깨짐 · 색인 | C6 D3 C1 |
| 6 문의 | 중간 | C13(`forms`) · C3 · 템플릿 `form_page*.html` |
| 7 외부 연동 API | 중간 — 응답 키 · 값 | C13(`api.v2`), `api.py`. 응답 필드 변경은 추측 |
| 8 데이터 | 높음 | C2 C4 D1-D3 D5 |
| 추가: 홈 구성 · 갤러리 · 소개 · 404 | 중간 | C1(`navigation_tags.py`, `gallery_tags.py:3`) C3 |
| 추가: 원본의 버그 표시(page=2 · sitemap · slug) | 낮음 — 그대로 지킴 | D4, `breads/models.py:197` `Paginator(…, 12)` |

## 6. 이전 계획과 달라진 점

- 코드 이전 도구(`wagtail updatemodulepaths`)는 8.1에 없다 → 텍스트 치환으로 한다(C9).
- `PageChooserPanel`은 새 경로에서 그대로 쓸 수 있다 → `FieldPanel`로 바꿀 대상에서 뺀다(C3).
- `Query` 모델이 `search_promotions`로 옮겨졌다 → 계획에 없던 수정 지점이다(C6).
- 교안의 「Pillow 9.5에는 Python 3.12용 설치 파일이 없다」는 PyPI 기록과 다르다(P3).

## 7. 4단계(올리기) 중 새로 알게 된 것 — 2단계 분석에 없던 항목

| # | 항목 | 근거(명령 · 파일) | 영향 · 처리 | 상태 |
|---|---|---|---|---|
| N1 | 예제 데이터 `base/fixtures/bakerydemo.json`이 새 판과 맞지 않음 ① `wagtailsearch.query` · `querydailyhits` 모델 이름 | `manage.py test` → `LookupError: App 'wagtailsearch' doesn't have a 'query' model` | `wagtailsearchpromotions.*`로 이름만 바꿈(3+3건) | 확인 |
| N2 | 같은 fixture ② `wagtailcore.grouppagepermission`의 `permission_type`(문자열)이 `permission`(auth.Permission 외래키)으로 바뀜 | `GroupPagePermission has no field named 'permission_type'`; `wagtail/migrations/0086_populate_grouppagepermission_permission.py` | `add→add_page`, `edit→change_page`, `publish→publish_page`, `lock→lock_page`. 번호에 의존하지 않도록 자연 키 `["add_page","wagtailcore","page"]` 6곳 | 확인 |
| N3 | 같은 fixture ③ 페이지에 필수 필드 `locale`이 생김 | `NOT NULL constraint failed: wagtailcore_page.locale_id` | 페이지 31개에 `"locale": 1` 추가(새 판 마이그레이션이 `en` 로케일 pk 1을 만든다. 복사본 DB에서 `[(1,'en')]` 확인) | 확인 |
| N4 | fixture 필드를 새 모델과 한 번에 대조 | scratchpad `Page.search_fields` 대조 스크립트: 새로 필수가 된 필드는 `wagtailcore.page.locale` 하나뿐, 알 수 없는 필드는 N1 · N2뿐 | 더 고칠 곳 없음 | 확인 |
| **N5** | **검색 질의 기록이 올리는 동안 사라진다(지워지는 데이터)** | 복사본 DB 올리기: `wagtailsearch_query` 8건 → 올린 뒤 `Query.objects.count()` 0. `wagtail/contrib/search_promotions/migrations/0004_copy_queries.py`는 Wagtail 6.0부터 `operations = []`이고, 주석에 「`wagtailsearch` 0008이 `Query` 테이블을 지우므로 올린 뒤에는 복사할 수 없다. Wagtail 5를 거치지 않은 프로젝트는 데이터를 잃는다」는 취지가 적혀 있음 | 실제 DB를 올리기 **전에** `wagtailsearch_query` · `wagtailsearch_querydailyhits`를 빼 두고, 올린 뒤 `wagtailsearchpromotions`의 두 테이블에 다시 넣는다(5절 순서에 넣을 것). 유저 화면에는 보이지 않는 기록이지만 관리 화면의 「인기 검색어」에 쓰인다(추측) | 확인 |
| N6 | 작업본 DB의 검색 질의 8건 가운데 5건(`bread` `ice` `reykjavik` `iceland` `zzzz`)은 1단계에서 내가 검색을 시험하며 생긴 것 | 작업본 DB 조회: `chocolate`(원래 3건: chocolate · london · circus) 뒤에 4~8번 | 검색은 `Query.add_hit()`로 DB에 기록한다. CLAUDE.md는 문의 POST만 막고 있어서 검색 GET의 기록은 놓쳤다. 원래 3건만 되돌릴지는 사용자가 정한다 | 확인 |
| **N7** | **검색 "bread"의 결과가 원본과 다르다: 원본만 `Bagel`이 나온다** | 원본(2.16) 테스트 DB 조회: `BreadPage.objects.live().search("bread")` → `['Bagel','Black bread']`, 그런데 `Bagel`의 색인 항목(`content_type=breadpage, object_id=39`)에는 본문이 비었고 제목이 `Bagel`뿐. 색인 `MATCH 'bread'`는 breadpage 중 `Black bread`만 맞춘다. 이미지 pk 39는 `Rye Bread`, 페이지 pk 39는 `Bagel` | 원본의 SQLite 검색이 **다른 모델(이미지)의 색인 항목을 번호(object_id)만으로 페이지에 잇는 버그**로 보인다(이미지 24 · 25 · 26도 「bread」를 담지만 같은 번호의 페이지가 없거나 빵이 아니라 걸러짐). 8.1은 `Bagel`을 내지 않는다. 같은 K5의 다른 검색어(Reykjavik · ice · Iceland · yeast · zzzz · 빈 검색)는 일치 | 확인(색인 조회) · 버그라는 해석은 추측 |
| N8 | `wagtailadmin.W003` 경고: `WAGTAILADMIN_BASE_URL` 미정의 | `manage.py check` | 관리 화면 알림 메일 링크용 설정. 유저 화면과 무관. 넣을지는 사용자가 정한다 | 확인 |
| N9 | 이 데이터에는 하위 메뉴가 있는 항목이 없어 드롭다운이 그려지지 않는다 | 홈 HTML에 `has-submenu` 0건 | 그래도 바닐라 JS 드롭다운을 scratchpad 복사본(글 2개를 메뉴에 노출)에서 원본과 같은 측정으로 견주어 일치함 | 확인 |
| N10 | CSS 안의 FontAwesome 글리프: `main.css:850`의 `.hero-cta-link:before { content: "\f18e"; font-family: FontAwesome }`(홈 「Learn more about Wagtail」 단추 끝의 원 안 화살표) | 4단계를 올린 뒤 홈 캡처 전후 비교에서 발견: 새 판은 글꼴이 없어 빈 칸(X 모양)으로 깨짐. 2단계 분석은 템플릿의 `fa-*`만 찾고 CSS의 글리프 문자를 찾지 않았다. 기능 테스트는 CSS를 보지 않아 못 잡았다 | `static/img/arrow-circle-o-right.svg`(FA 4.7 글꼴의 글리프 경로)를 CSS 마스크로 같은 상자(폭 1536/1792em, 높이 줄 높이)에 그림. 닫힘 캡처의 큰 차이 픽셀 271 → 87 | 확인 |
