"""테스트 데이터 — 원본 서버와 같은 예제 데이터를 테스트 DB에 넣는다.

`load_initial_data` 명령은 쓰지 않는다. 그 명령은 이미지를 MEDIA_ROOT(저장소의 bakerydemo/media)에
다시 저장하면서 같은 이름이 있으면 이름을 바꿔 중복으로 쌓는다. 여기서는 같은 fixture(bakerydemo.json)를
loaddata로 넣고, 이미지 파일은 임시 폴더에 복사해 쓴다.

Wagtail 2.16(원본)과 8.1(목표) 양쪽에서 돌아야 하므로, 판마다 달라진 import 경로만 이 파일에서 맞춘다.
"""
import atexit
import os
import shutil
import tempfile
from contextlib import contextmanager
from datetime import datetime
from unittest import mock

from django.conf import settings
from django.core.management import call_command

try:  # Wagtail 3.0+ (목표 판)
    from wagtail.models import Page, Site
except ImportError:  # Wagtail 2.x (원본)
    from wagtail.core.models import Page, Site

FIXTURES_DIR = os.path.join(settings.PROJECT_DIR, "base", "fixtures")
FIXTURE_FILE = os.path.join(FIXTURES_DIR, "bakerydemo.json")

_media_root = None


def media_root():
    """예제 이미지 원본을 복사해 둔 임시 폴더. 렌디션(축소 이미지)도 여기에 생긴다. 프로세스가 끝나면 지운다."""
    global _media_root
    if _media_root is None:
        _media_root = tempfile.mkdtemp(prefix="bakerydemo-media-")
        shutil.copytree(os.path.join(FIXTURES_DIR, "media"), _media_root, dirs_exist_ok=True)
        atexit.register(shutil.rmtree, _media_root, ignore_errors=True)
    return _media_root


def load_example_data():
    """load_initial_data와 같은 순서: 설치가 만든 기본 사이트 · 페이지를 지우고, fixture를 넣고, 색인을 만든다."""
    Site.objects.filter(hostname="localhost").delete()
    Page.objects.filter(title="Welcome to your new Wagtail site!").delete()
    call_command("loaddata", FIXTURE_FILE, verbosity=0)
    call_command("update_index", verbosity=0)


# 영업 상태(is_open)는 현재 시각에 따라 바뀐다(bakerydemo/locations/models.py의 datetime.now()).
# 테스트는 이 시각들로 고정한다.
FROZEN_TIMES = {
    "wed_10:00": datetime(2024, 1, 10, 10, 0),
    "sun_10:00": datetime(2024, 1, 14, 10, 0),
    "sat_23:30": datetime(2024, 1, 13, 23, 30),
}


@contextmanager
def frozen_now(moment):
    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return moment

    with mock.patch("bakerydemo.locations.models.datetime", FrozenDateTime):
        yield
