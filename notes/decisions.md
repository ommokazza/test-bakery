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
