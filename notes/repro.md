# 1단계 — 문제 재현

기준: 태그 `legacy-start`(2022-04-11 원본, 커밋 `e6ce35a`). 명령과 출력은 재현 시점(2026-12-15)의 결과다.

## 1. 2022 설치 목록(`setup/lock-2022.txt`, 38개)을 Python 3.12에 설치

```
py -3.14 ../setup/kituv.py venv -p <키트 Python 3.12.16> <임시 venv>
py -3.14 ../setup/kituv.py pip install -p <임시 venv> -r ../setup/lock-2022.txt
```

결과: **설치 성공**(38개 모두, 오류 없음).

- `pillow==9.5.0`은 PyPI에 `Pillow-9.5.0-cp312-cp312-win_amd64.whl`이 있어 Windows Python 3.12에서 설치된다.
- 이미지 1부 설명("Pillow 9.5에는 Python 3.12용 설치 파일이 없다")은 **이 PyPI 기록과 맞지 않는다.** 정확히는 「Python 3.12 설치 파일은 있지만, 이 판이 3.12에서 동작하는지는 별개」다. 이 항목은 2단계에서 실제 import·테스트로 다시 확인한다.
- 설치 자체는 막히지 않았으므로 「설치 불가」는 재현되지 않았다.

## 2. 2022 판으로 앱 기동 확인(Python 3.12 + lock-2022)

```
manage.py check                      → System check identified no issues (0 silenced).
GET /                                → 200
GET /blog/                           → 200
GET /breads/                         → 200
GET /api/v2/pages/                   → 200
GET /admin/login/                    → 200
```

- 2022 설치 목록은 Python 3.12에서도 그대로 돈다. 다만 Python 3.10이 원래 환경이다(`runtime.txt`: `python-3.10.2`).
- 원본 `.venv`(Python 3.10.22, lock-2022) 서버도 같은 경로 `/`, `/admin/login/`이 200이다(0단계 확인).

## 3. 목표 판(Wagtail 8.1 · Django 6)을 현재 코드에 올렸을 때

```
py -3.14 ../setup/kituv.py pip install -p <임시 venv> "wagtail~=8.1.0" "django~=6.0.0"
→ wagtail 8.1, django 6.0.11, pillow 13.0.0, willow 1.12.0 설치 성공
manage.py check
→ ModuleNotFoundError: No module named 'wagtail.contrib.modeladmin'
```

**첫 번째 실패 지점:** `bakerydemo/base/wagtail_hooks.py`가 `wagtail.contrib.modeladmin`을 import한다. Wagtail 6부터 이 모듈이 코어에서 빠졌다. `check`는 여기서 멈추므로 뒤쪽 오류는 아직 보이지 않는다. 전체 범위는 2단계에서 정리한다.

## 4. 보안 취약점 기준선 (pip-audit, `setup/lock-2022.txt`)

```
py -3.14 ../setup/kituv.py tool run pip-audit -r <정리한 lock> --no-deps --disable-pip
→ Found 140 known vulnerabilities in 6 packages
```

| 패키지 | 판 | 취약점 수 |
|---|---|---|
| pillow | 9.5.0 | 71 |
| wagtail | 2.16.3 | 37 |
| django | 4.0.10 | 19 |
| djangorestframework | 3.15.1 | 7 |
| setuptools | 81.0.0 | 3 |
| soupsieve | 2.10 | 3 |
| **합계** | | **140** |

Pillow가 전체의 절반(71/140)이다.

## 재현 요약

| 질문 | 결과 |
|---|---|
| 2022 판이 Python 3.12에서 설치되나 | 예(38개 모두) |
| 2022 판에서 사이트가 뜨나 | 예(주요 경로 200) |
| 목표 판을 현재 코드에 올리면? | `wagtail.contrib.modeladmin` import 실패로 `check` 실패 |
| 취약점 | 140건(Pillow 71, Wagtail 37, Django 19 …) |

## 확인이 필요한 점

- 이미지의 「Pillow 9.5 · Python 3.12 설치 파일 없음」 주장은 틀렸다. 이 점을 알려 드립니다. 목표 판 선택(Pillow 13, Wagtail 8.1은 Pillow ≥ 9.1 요구)에는 영향이 없지만, 문제 설명으로는 정정이 필요합니다.

## 부록 — 원본 서버에서 직접 본 것(2026-12-15, `.venv` · 포트 8040)

- 홈 `/`: 제목 「Welcome to the Wagtail Bakery!」, 메뉴 6개(Breads · Locations · Blog · Gallery · Contact Us · About).
- 375px: ☰ 단추(`aria-label="Mobile menu"`)를 누르면 `#main-navigation`이 `collapse` → `collapse in`, `aria-expanded=true`가 된다(jQuery · bootstrap.js 동작).
- 캡처: `notes/screens/before/home-1280.png` · `home-375-closed.png` · `home-375-open.png`
