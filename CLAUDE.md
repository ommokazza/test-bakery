# bakerydemo 현대화 — Claude 작업 규칙

Wagtail 공식 예제 빵집 사이트(2022-04-11, 태그 `legacy-start`)를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다. 유저가 쓰는 기능과 외부 연동 API는 그대로 둔다. 따라야 할 절차는 교안 `modernize-챌린지.html`(저장소에는 없다)이고, 오가는 기록은 `notes/`에 있다.

## 목표

- 목표 판: Wagtail 8.1 · Django 6 · Python 3.12. 지금(원본) 판: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22.
- 지킬 것: `notes/request.md`의 여덟 줄과 `notes/keep.md`의 체크리스트(14줄). 범위는 유저 화면과 `/api/v2/`뿐이다. 관리 화면(`/admin/`)은 서버가 뜨고 로그인 화면이 열리는 것만 본다.
- 풀 문제는 `notes/problems.md`의 8개다. 근거는 `notes/gap.md`, 내가 정한 판단은 `notes/decisions.md`에 까닭과 함께 있다.
- 범위 밖: `requirements/production.txt` · Docker · Heroku · Vagrant · gitpod · `runtime.txt`.

## 실행 환경

가상환경은 활성화하지 않고 Python을 경로로 부른다. 명령은 저장소 맨 위(이 폴더)에서 친다. `settings/base.py`의 템플릿 경로가 상대 경로(`bakerydemo/templates`)라서 다른 폴더에서는 템플릿을 못 찾는다.

| 용도 | 가상환경 Python(PowerShell) | Git Bash |
|---|---|---|
| 원본(Python 3.10 · Wagtail 2.16) — **읽기 전용** | `.\.venv\Scripts\python.exe` | `.venv/Scripts/python.exe` |
| 목표(Python 3.12 · Wagtail 8.1 · Django 6.0) — **지금 쓰는 판**(2026-12-15에 올림, 설치 목록은 `harness/target-freeze.txt`) | `.\.venv312\Scripts\python.exe` | `.venv312/Scripts/python.exe` |

- 서버: `.\.venv312\Scripts\python.exe manage.py runserver 8040` → http://127.0.0.1:8040/ . 0.0.0.0에는 켜지 않는다. 작업본 DB는 새 판으로 올라가 있어서 옛 `.venv`로는 이 코드가 돌지 않는다(원본 비교가 필요하면 `git archive legacy-start`로 scratchpad에 꺼내 쓴다).
- 테스트(Django 기본 러너): `.\.venv312\Scripts\python.exe manage.py test tests`
- 점검: `manage.py check` · `manage.py makemigrations --check --dry-run`
- 패키지 설치와 가상환경 만들기는 키트의 uv를 쓴다: `py -3.14 ..\setup\kituv.py pip install -p <가상환경> …` · `py -3.14 ..\setup\kituv.py venv -p ..\.tools\python\cpython-3.12.16-windows-x86_64-none\python.exe .venv312`. 키트의 `.tools\`는 읽기만 한다.
- 작업본 DB는 `bakerydemodb`(git이 무시한다). 올리기 전의 복사본은 저장소 밖 `..\bakerydemodb.before`다.
- 답과 보고는 한국어로 쓴다. 이 저장소 밖에 파일을 만들지 않는다(임시 파일은 세션의 scratchpad).

## 폴더 규칙

| 폴더 · 파일 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 요청 · 체크리스트 · 차이 분석 · 문제 · 결정 · 보고 | 묻지 않고 쓴다 |
| `tests/` | 기능 중심 테스트 | 테스트는 `feature-tests` 스킬이 쓴다. 베이스라인(태그 `baseline`) 뒤에는 고치지 않는다 |
| `tests/expected/` | 원본이 실제로 낸 출력(기대값) | **고치지 않는다.** 3단계에 원본에서 한 번 만들 때만 사람 승인으로 쓴다 |
| `requirements/` · `.claude/` · `harness/` | 의존성 · 하네스 | 고칠 때마다 묻는다 |
| `bakerydemo/` · `manage.py` | 앱 코드 | 4단계(올리기)에서 고친다. 그 전에는 고치지 않는다(일부러 깨 보기는 `git restore`로 되돌린다) |
| `.venv/` · `legacy-start` 태그 · `bakerydemodb` | 원본 가상환경 · 기준 커밋 · 작업본 DB | **건드리지 않는다.** DB 올리기(`migrate`)는 순서를 보여 주고 승인받은 뒤에만 한다 |
| `modernize-챌린지.html` | 교안 복사본(git 제외) | 읽기만 한다 |

## 공통 규칙

- 먼저 묻는다 → 답을 읽는다 → 맡긴 것만 한다. 판단이 필요하면 멈추고 묻는다(올릴 줄 · 계획 · 막힌 곳).
- 목표 판으로 **한 번에** 올린다. 판을 나눠 올리는 것은 사람이 정한다.
- 테스트가 실패하면 **테스트와 기대값은 그대로 두고** 멈춘다. 무엇이 깨졌는지 근거(파일:줄 · 명령 출력)와 함께 알린다. 원본 동작을 재현할지 기대값을 고칠지는 사람이 정한다.
- 기대값은 업무 규칙으로 계산한 값이 아니라 **2022년 원본이 실제로 낸 출력**이다. 원본의 버그도 지키고 표시만 한다.
- 작업본 DB(`bakerydemodb`)를 쓰는 서버에 문의 폼(POST)을 보내지 않는다. 제출이 실제 DB에 쌓인다. 문의는 테스트 DB에서만 확인한다. 서버를 켜는 것 자체는 괜찮다.
- 베이스라인(태그 `baseline`)을 단 커밋에서 `.claude/settings.json`의 deny에 `Edit(/tests/**)`를 더해 `tests/`를 잠근다. 그 뒤로 보고마다 `git diff baseline -- tests` 출력을 붙여 테스트 · 기대값이 그대로임을 보인다(테스트 코드가 기대값에 쓰는 길은 이 사후 검사로 잡는다).
- 원본 `.venv`를 바꾸지 않는다(패키지 설치 · 삭제 금지). 새 판은 `.venv312`에만 설치한다. 시작 상태는 `harness/legacy-freeze.txt`에 있다.
- 의존성은 하나씩 따로 올리지 않는다. 설치 목록은 `exclude_newer` 2026-12-05(키트 `setup/kit.json`) 기준으로 잠근다.
- **커밋 · 태그 · 푸시**: 사람이 승인하면 Claude가 한다. 체크포인트마다 커밋 메시지와 바뀐 파일을 보여 주고 승인을 받는다. `git reset --hard` · `git clean` · 강제 푸시는 하지 않는다. 커밋에 가상환경 · DB · 교안 복사본이 끼지 않았는지 `git status`로 확인한다.
- 판단한 것은 `notes/decisions.md`에 한 줄씩(날짜 · 결정 · 까닭) 적는다.
- 직접 확인하지 못한 것은 「추측」이라고 쓴다. 「됐다」는 명령 출력으로 말한다.

## 검사 명령

묻지 않고 실행해도 되는 명령이다(저장소 맨 위에서). `<py>`는 그 단계의 가상환경 Python이다.

| 하는 일 | 명령 |
|---|---|
| 기능 중심 테스트 | `<py> manage.py test tests` |
| 경고까지 보며 테스트 | `<py> -Wa manage.py test tests` |
| 점검 | `<py> manage.py check` |
| 빠진 마이그레이션 | `<py> manage.py makemigrations --check --dry-run` |
| 설치된 판 | `py -3.14 ..\setup\kituv.py pip list -p .venv312` (두 가상환경 모두 pip이 없다. 키트 uv로 본다) · Python은 `<py> --version` |
| 기대값이 그대로인지 | `git diff baseline2 -- tests` (비어 있어야 한다). `baseline`과의 차이는 `k5_search.json`의 `bread` 6곳뿐이다(`notes/decisions.md`: 원본의 번호 충돌 버그로 나오던 Bagel을 사람이 뺐다) |
| 데이터 수 | `<py> manage.py shell -c "…"` (페이지 31 · 이미지 37 · 문서 0 · 문의 제출 1) |

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표 — 줄마다 명령 출력 또는 파일:줄
3. 내가 판단할 것
4. 확인하지 못한 것은 「추측」
