"""기능 중심 테스트 — notes/keep.md의 줄마다 하나(번호 K1~K14, harness/CONTRACT.md의 표).

기대값(tests/expected/*.json)은 2022년 원본(태그 legacy-start, 원본 .venv)이 같은 예제 데이터에서 실제로 낸 출력이다.
올린 뒤에도 같은 테스트가 통과해야 한다. 원본의 버그도 그대로 지키며 「원본 동작」이라고 표시했다.
테스트와 기대값은 올리는 동안 고치지 않는다.
"""
import json
import os

from django.test import TestCase, override_settings

from tests import data, observe

EXPECTED_DIR = os.path.join(os.path.dirname(__file__), "expected")


def expected(name):
    with open(os.path.join(EXPECTED_DIR, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def seen(name, client):
    """관찰한 값을 JSON을 거치게 해서(튜플 → 리스트 등) 기대값 파일과 같은 꼴로 만든다."""
    return json.loads(json.dumps(observe.OBSERVERS[name](client)))


@override_settings(MEDIA_ROOT=data.media_root())
class ExampleSiteTestCase(TestCase):
    """원본 서버와 같은 예제 데이터를 테스트 DB에 넣고 시작한다."""

    maxDiff = None

    @classmethod
    def setUpTestData(cls):
        data.load_example_data()

    def check(self, name):
        self.assertEqual(seen(name, self.client), expected(name))


class MenuTests(ExampleSiteTestCase):
    def test_k1_menu_links_and_mobile_toggle(self):
        """K1 메뉴 6개와 링크, 모든 메뉴 링크가 열린다, ☰ 단추가 접힌 메뉴(nav)에 연결되어 있다."""
        self.check("k1_menu")


class BlogTests(ExampleSiteTestCase):
    def test_k2_blog_order_tags_and_posts(self):
        """K2 글 순서 · 태그별 글 · 글 화면의 본문."""
        self.check("k2_blog")


class BreadTests(ExampleSiteTestCase):
    def test_k3_breads_origin_and_type(self):
        """K3 빵마다 원산지와 종류, 빵 화면의 본문 · 재료."""
        self.check("k3_breads")

    def test_k12_breads_paging_is_the_originals_behaviour(self):
        """K12 원본 동작: ?page=2 · ?page=99 · ?page=abc가 모두 같은 빵 목록을 보인다."""
        self.check("k12_breads_paging")


class LocationTests(ExampleSiteTestCase):
    def test_k4_locations_hours_and_open_state_at_frozen_times(self):
        """K4 영업시간과 영업 상태 문구. 시각은 수요일 10:00 · 일요일 10:00 · 토요일 23:30으로 고정한다."""
        self.check("k4_locations")

    def test_k14_slugs_do_not_match_names_is_the_originals_data(self):
        """K14 원본 동작: 매장 · 빵 · 글의 주소가 목록에서 이어지는 대로이고, 매장 주소 이름이 매장 이름과 다르다(Hof = /locations/new-york/)."""
        self.check("k14_slugs")


class SearchTests(ExampleSiteTestCase):
    def test_k5_search_results(self):
        """K5 검색어마다 나오는 글 · 빵 · 매장, 없는 말, 빈 검색, 쪽 이동."""
        self.check("k5_search")


class ContactTests(ExampleSiteTestCase):
    def test_k6_contact_form_thanks_and_saved_submission(self):
        """K6 문의 폼 항목, 보내면 감사 화면과 제출 저장(테스트 DB), 빈 폼은 다시 보인다."""
        self.check("k6_contact")


class ApiTests(ExampleSiteTestCase):
    def test_k7_api_pages_images_documents(self):
        """K7 /api/v2/ 응답의 항목 이름과 값, 개수, 필터, 한도 오류."""
        self.check("k7_api")


class DataTests(ExampleSiteTestCase):
    def test_k8_data_counts_and_page_tree(self):
        """K8 페이지 31 · 이미지 37 · 문서 0 · 문의 제출 1, 페이지 트리와 이미지 제목."""
        self.check("k8_data")
        counts = seen("k8_data", self.client)
        self.assertEqual((counts["pages"], counts["images"], counts["documents"], counts["form_submissions"]), (31, 37, 0, 1))


class OtherScreensTests(ExampleSiteTestCase):
    def test_k9_home_composition(self):
        """K9 홈 제목 · 빵 4 · 매장 3 · 블로그 6편이 나오는 순서."""
        self.check("k9_home")

    def test_k10_gallery_and_about(self):
        """K10 갤러리와 소개 화면."""
        self.check("k10_pages")

    def test_k11_unknown_address_shows_404(self):
        """K11 없는 주소는 404 화면(매장 이름 주소 /locations/hof/도 404)."""
        self.check("k11_not_found")

    def test_k13_sitemap_uses_the_site_record_host_is_the_originals_behaviour(self):
        """K13 원본 동작: /sitemap.xml 주소가 사이트 설정의 호스트(http://127.0.0.1:8000/)로 시작한다."""
        self.check("k13_sitemap")
