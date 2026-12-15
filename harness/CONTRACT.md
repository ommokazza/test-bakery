# 검증 기준 — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

올리기가 끝났을 때 무엇이 참이어야 하는지, 내가 무엇을 돌려 확인하는지, 어디까지 고쳐도 되는지를 올리기 전에 적는다. 요청: `notes/request.md` · 체크리스트: `notes/keep.md` · 문제: `notes/problems.md`.
「테스트」 칸은 3단계(기능 고정)에서 채웠다. 4단계(올리기)에서는 이 문서도 고치지 않는다. 일부러 깨 보기 결과는 `notes/mutation.md`에 있다.

## 1. 목표 — 올리기가 끝나면 참인 것

| 항목 | 목표 | 확인 |
|---|---|---|
| Python | 3.12.16(키트 `.tools`의 CPython) | `.\.venv312\Scripts\python.exe --version` |
| Wagtail | 8.1.x | `.\.venv312\Scripts\python.exe -m pip show wagtail` |
| Django | 6.0.x | `.\.venv312\Scripts\python.exe -m pip show django` |
| 충돌 | 없다 | `py -3.14 ..\setup\kituv.py pip check -p .venv312` |
| 취약점 | 0건 또는 남은 것의 목록과 까닭 | `pip-audit`(설치 목록) |
| 원본 | 그대로다 | `.venv`(Wagtail 2.16.3) · 태그 `legacy-start` · `..\bakerydemodb.before` |

## 2. 유지할 기능 — keep.md의 줄마다 테스트가 붙는다

테스트 칸은 3단계에 채운다. 기대값은 원본(`.venv`)이 실제로 낸 출력이고 `tests/expected/`에 있다.

| 번호 | 유지할 기능 (keep.md 줄) | 테스트 |
|---|---|---|
| K1 | 메뉴: 홈 메뉴 6개와 링크, 375px의 ☰가 메뉴를 연다 | `tests/test_features.py` MenuTests.test_k1_menu_links_and_mobile_toggle |
| K2 | 블로그: 글 순서 6편, 태그 yeast → 3편, 태그 8개 | `tests/test_features.py` BlogTests.test_k2_blog_order_tags_and_posts |
| K3 | 빵: 빵마다 원산지(Origin)와 종류(Type), 11종 | `tests/test_features.py` BreadTests.test_k3_breads_origin_and_type |
| K4 | 매장: 영업시간과 영업 상태 문구(시각 고정), 6곳 | `tests/test_features.py` LocationTests.test_k4_locations_hours_and_open_state_at_frozen_times |
| K5 | 검색: bread · Reykjavik · ice · 없는 말 · 빈 검색 | `tests/test_features.py` SearchTests.test_k5_search_results |
| K6 | 문의: 보내면 감사 화면과 제출 저장(테스트 DB) | `tests/test_features.py` ContactTests.test_k6_contact_form_thanks_and_saved_submission |
| K7 | 외부 연동 API: pages 30 · images 37 · documents 0, 항목 이름과 값, limit>20 → 400 | `tests/test_features.py` ApiTests.test_k7_api_pages_images_documents |
| K8 | 데이터: 페이지 31 · 이미지 37 · 문서 0 · 문의 제출 1 | `tests/test_features.py` DataTests.test_k8_data_counts_and_page_tree |
| K9 | 홈 구성: 제목 · 빵 4 · 매장 3 · 블로그 6편 순서 | `tests/test_features.py` OtherScreensTests.test_k9_home_composition |
| K10 | 갤러리 · 소개가 열린다 | `tests/test_features.py` OtherScreensTests.test_k10_gallery_and_about |
| K11 | 없는 주소는 404 화면 | `tests/test_features.py` OtherScreensTests.test_k11_unknown_address_shows_404 |
| K12 | 원본 동작: `/breads/?page=2` · `?page=99`가 같은 11종 | `tests/test_features.py` BreadTests.test_k12_breads_paging_is_the_originals_behaviour |
| K13 | 원본 동작: `/sitemap.xml`이 `http://127.0.0.1:8000/…` | `tests/test_features.py` OtherScreensTests.test_k13_sitemap_uses_the_site_record_host_is_the_originals_behaviour |
| K14 | 원본 동작: 매장 slug가 이름과 다름(Hof = `/locations/new-york/`) | `tests/test_features.py` LocationTests.test_k14_slugs_do_not_match_names_is_the_originals_data |

## 3. 완료 기준 — 내가 돌릴 명령과 기대하는 결과

명령은 저장소 맨 위(`modernize\bakerydemo`)에서 친다.

| 완료 조건(교안 1부) | 명령 | 기대하는 결과 |
|---|---|---|
| ① 목표 판으로 돈다 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `--version` | 8.1.x · 6.0.x · 3.12.16 |
| ② 유저 기능이 그대로 | `.\.venv312\Scripts\python.exe manage.py test tests` | 모두 통과, 테스트 수가 `baseline` 때와 같고 건너뛴 것이 없다 |
| ② 화면이 같다 | 새 서버(8040)에서 keep 줄마다 보고 `notes/screens/before`와 견준다 | 같다(달라지면 `notes/report.md`에 표시) |
| ③ API · 데이터 그대로 | 같은 테스트 + `manage.py shell`의 페이지 · 이미지 수 | 페이지 31 · 이미지 37 · 문서 0 · 문의 제출 1 |
| ③ 기대값이 그대로 | `git diff baseline -- tests/expected` | 비어 있다 |
| ④ 기준점과 결과 커밋 | `git log --oneline` · `git tag` · `git status` | 태그 `legacy-start` · `harness` · `baseline`과 올린 커밋이 있고, 남은 변경이 없다 |
| 점검 | `manage.py check` · `makemigrations --check --dry-run` | 경고 없이 끝난다 |
| 원본 보존 | `py -3.14 ..\setup\kituv.py pip list -p .venv` | 하네스를 만든 때(`harness/legacy-freeze.txt`)와 같다 |

「됐다」는 위 명령의 출력으로만 말한다. 눈으로 본 것은 「화면에서 보였다」로 구분해서 쓴다.

## 4. 변경 범위

| 구분 | 경로 | 비고 |
|---|---|---|
| 고쳐도 되는 것(4단계) | `bakerydemo/**`(앱 코드 · 템플릿 · 설정 · 마이그레이션 import) | 고칠 때마다 사람이 승인한다 |
| | `bakerydemo/static/js/**` · `bakerydemo/templates/**` | 문제 6 · 7 |
| | `requirements/base.txt`(+ 필요하면 dev 목록) · 새 잠금 파일 | 고칠 때마다 묻는다 |
| | `notes/**` | 묻지 않고 쓴다 |
| | `CLAUDE.md`의 「실행 환경」(`.venv312`) | 올린 뒤 |
| 3단계에만 만드는 것 | `tests/**`(테스트) · `tests/capture_expected.py` · `tests/expected/**`(한 번 만든다) | 베이스라인 뒤에는 고치지 않는다 |
| 고치면 안 되는 것 | `tests/expected/**`(베이스라인 뒤) · `tests/test_*.py`(베이스라인 뒤) | 틀려 보이면 멈추고 묻는다 |
| | `.venv/**` · 태그 `legacy-start` · `bakerydemodb`(승인 없이) · `..\bakerydemodb.before` | |
| | `..\setup\**` · `..\.tools\**` · 교안 | 키트 |
| 범위 밖 | `requirements/production.txt` · `Dockerfile` · `docker-compose.yml` · `Vagrantfile` · `.gitpod*` · `app.json` · `Procfile` · `runtime.txt` · `.travis.yml` | 5단계 보고에 남은 일로 적는다 |

## 5. 베이스라인 규칙

- 3단계가 끝나면 테스트와 이 문서를 커밋하고 태그 `baseline`을 단다. 이 커밋 뒤로 `tests/`를 고치지 않는다. 같은 커밋에서 `.claude/settings.json`의 deny에 `Edit(/tests/**)`를 더해 파일 도구로 고치는 길을 잠근다. 테스트 코드가 기대값에 쓰는 길은 `git diff baseline -- tests`가 비어 있는지로 매번 확인한다.
- 막히면 `baseline`과 `..\bakerydemodb.before`로 돌아와 판을 나눠 올린다(순서는 Wagtail 지원 표로 정한다).
