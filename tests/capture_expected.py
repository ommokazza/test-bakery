"""기대값 만들기 — 원본(.venv, 태그 legacy-start)이 실제로 낸 출력을 tests/expected/*.json에 한 번 쓴다.

3단계에 한 번만 돌린다. 이미 파일이 있으면 멈춘다(덮어쓰지 않는다). 베이스라인 뒤에는 돌리지 않는다.

    .\.venv\Scripts\python.exe tests\capture_expected.py              # 기대값을 tests/expected/에 쓴다
    .\.venv\Scripts\python.exe tests\capture_expected.py --dry-run DIR # 쓰지 않고 DIR에 미리 본다
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bakerydemo.settings.dev")

import django  # noqa: E402

django.setup()

from django.db import transaction  # noqa: E402
from django.test import Client  # noqa: E402
from django.test.runner import DiscoverRunner  # noqa: E402
from django.test.utils import override_settings  # noqa: E402

from tests import data, observe  # noqa: E402


def main(argv):
    if len(argv) >= 2 and argv[0] == "--dry-run":
        target = argv[1]
    elif argv:
        print(__doc__)
        return 2
    else:
        target = os.path.join(ROOT, "tests", "expected")
        if os.path.isdir(target) and any(n.endswith(".json") for n in os.listdir(target)):
            print("tests/expected/에 이미 기대값이 있다. 덮어쓰지 않는다.")
            return 1
    os.makedirs(target, exist_ok=True)

    runner = DiscoverRunner(verbosity=0, interactive=False)
    runner.setup_test_environment()
    old = runner.setup_databases()
    try:
        with override_settings(MEDIA_ROOT=data.media_root()):
            data.load_example_data()
            client = Client()
            for name, observer in observe.OBSERVERS.items():
                # 테스트는 메서드마다 DB 변경을 되돌린다. 기대값도 같은 조건에서 뽑는다(문의 제출이 다음 값에 새지 않게).
                with transaction.atomic():
                    value = json.loads(json.dumps(observer(client)))
                    transaction.set_rollback(True)
                with open(os.path.join(target, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
                    json.dump(value, f, ensure_ascii=False, indent=2)
                    f.write("\n")
                print("쓴 파일:", name + ".json")
    finally:
        runner.teardown_databases(old)
        runner.teardown_test_environment()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
