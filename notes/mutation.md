# 일부러 깨 보기 — 테스트가 정말 버그를 잡는가

2022년 원본(`.venv`, 태그 `legacy-start` 코드)에서, keep.md의 줄마다 그 결과를 만드는 앱 코드에 버그를 **하나씩** 넣고 `manage.py test tests`를 돌린 뒤 `git restore`로 되돌렸다(2026-12-15). K1과 K2는 줄이 두 부분이라 버그를 둘씩 넣었다. 테스트 14개를 매번 전부 돌렸다.

## 결과: 16개 중 16개를 잡았다

| 넣은 버그 | 파일 | 결과 | FAIL한 테스트 |
|---|---|---|---|
| K1 메뉴(순서) | `bakerydemo/base/templatetags/navigation_tags.py` | FAIL(잡음) | test_k1_menu_links_and_mobile_toggle |
| K1 ☰ 연결 | `bakerydemo/templates/includes/header.html` | FAIL(잡음) | test_k1_menu_links_and_mobile_toggle |
| K2 글 순서 | `bakerydemo/blog/models.py` | FAIL(잡음) | test_k14_slugs_do_not_match_names_is_the_originals_data, test_k2_blog_order_tags_and_posts |
| K2 태그 걸러내기 | `bakerydemo/blog/models.py` | FAIL(잡음) | test_k2_blog_order_tags_and_posts |
| K3 빵 원산지 | `bakerydemo/templates/breads/breads_index_page.html` | FAIL(잡음) | test_k12_breads_paging_is_the_originals_behaviour, test_k3_breads_origin_and_type |
| K4 영업 상태 | `bakerydemo/locations/models.py` | FAIL(잡음) | test_k4_locations_hours_and_open_state_at_frozen_times |
| K5 검색에서 매장 빼기 | `bakerydemo/search/views.py` | FAIL(잡음) | test_k5_search_results |
| K6 감사 문구 | `bakerydemo/templates/base/form_page_landing.html` | FAIL(잡음) | test_k6_contact_form_thanks_and_saved_submission |
| K7 API 문서 끝점 | `bakerydemo/api.py` | FAIL(잡음) | test_k7_api_pages_images_documents |
| K8 데이터(푸터 글 지움) | `bakerydemo/base/fixtures/bakerydemo.json` | FAIL(잡음) | test_k8_data_counts_and_page_tree |
| K9 홈의 빵 수 | `bakerydemo/templates/base/home_page.html` | FAIL(잡음) | test_k9_home_composition |
| K10 갤러리 그림 수 | `bakerydemo/base/templatetags/gallery_tags.py` | FAIL(잡음) | test_k10_gallery_and_about |
| K11 404 문구 | `bakerydemo/templates/404.html` | FAIL(잡음) | test_k11_unknown_address_shows_404 |
| K12 쪽 크기 | `bakerydemo/breads/models.py` | FAIL(잡음) | test_k12_breads_paging_is_the_originals_behaviour, test_k14_slugs_do_not_match_names_is_the_originals_data, test_k3_breads_origin_and_type |
| K13 sitemap 주소 | `bakerydemo/urls.py` | FAIL(잡음) | test_k13_sitemap_uses_the_site_record_host_is_the_originals_behaviour |
| K14 매장 주소 이름 | `bakerydemo/base/fixtures/bakerydemo.json` | FAIL(잡음) | test_k11_unknown_address_shows_404, test_k4_locations_hours_and_open_state_at_frozen_times, test_k7_api_pages_images_documents, test_k8_data_counts_and_page_tree |

- 마지막에 `git status`: 앱 파일 변경 없음(`tests/`만 새 파일). 원본 `.venv` 설치 목록은 `harness/legacy-freeze.txt`와 같고, 작업본 DB는 페이지 31 · 이미지 37 · 문의 제출 1 그대로다.
- 다른 테스트가 같이 FAIL한 줄(예: K14 데이터 버그가 K4 · K7 · K8 · K11도 깨뜨림)은 한 데이터가 여러 화면에 쓰이기 때문이다. 어느 테스트가 먼저 잡는지가 아니라 「잡는다」가 요점이다.

## 이 테스트가 못 보는 것(알아 둘 점)

| 항목 | 이유 | 대신 하는 일 |
|---|---|---|
| ☰ 단추를 눌렀을 때 메뉴가 실제로 열리는지 | Django 테스트 클라이언트는 JavaScript를 돌리지 않는다. K1은 「단추가 접힌 메뉴에 연결되어 있다」(마크업)까지만 지킨다 | 5단계에 새 서버를 375px로 열어 ☰를 누른 화면을 `notes/screens/before/home-375-open.png`와 견준다(Playwright). 테스트가 아니라 사람 확인이다 |
| 영업 시간의 경계(예: 정확히 개점·폐점 시각) | 고정한 시각은 수요일 10:00 · 일요일 10:00 · 토요일 23:30 셋이다. 부등호 방향이 반대인 버그(`lte`→`gte`)는 잡지만 `lte`→`lt` 같은 경계 버그는 잡는지 모른다(추측, 시도하지 않음) | 필요하면 시각을 더 고정해 테스트를 보강한다(베이스라인 전에만 가능) |
| 이미지 모양(자르기 · 크기) | 렌디션 주소(해시)는 기대값에 넣지 않았다. 그림 설명(alt)과 개수만 본다 | 5단계 화면 캡처 비교 |
| 관리 화면(`/admin/`) | 범위 밖(교안). 서버가 뜨고 로그인 화면이 열리는 것만 5단계에 본다 | — |
| 검색 결과의 정확한 점수 순서 | 순서는 결과 줄 순서로 지킨다. 점수 자체는 보지 않는다 | — |
