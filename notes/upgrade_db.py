"""실제 DB를 올릴 때 사라지는 검색 질의 기록을 빼 두었다가 다시 넣는다(gap.md N5).

Wagtail 5를 거치지 않고 8.1로 올리면 wagtailsearch 0008이 wagtailsearch_query · querydailyhits 테이블을 지우고,
새 앱(wagtailsearchpromotions)으로 복사하는 마이그레이션은 비어 있다. 그래서 올리기 전에 빼 둔다.

  1) 올리기 전 — 원본 DB를 읽기 전용으로 열어 JSON으로 뺀다(DB를 바꾸지 않는다)
       py -3.14 notes/upgrade_db.py export <db 경로> <나갈 json>
  2) 올린 뒤 — 새 판 가상환경으로, 비어 있는 새 테이블에 같은 번호 · 같은 값으로 다시 넣는다
       DJANGO_SETTINGS_MODULE=... .venv312/Scripts/python.exe notes/upgrade_db.py restore <json>
     새 테이블에 이미 질의가 있으면 아무것도 넣지 않고 멈춘다(두 번 넣지 않는다).
"""
import json
import sqlite3
import sys


def export(db_path, out_path):
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    queries = [list(r) for r in con.execute("select id, query_string from wagtailsearch_query order by id")]
    hits = [list(r) for r in con.execute("select id, date, hits, query_id from wagtailsearch_querydailyhits order by id")]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"queries": queries, "daily_hits": hits}, f, ensure_ascii=False, indent=1)
    print(f"뺐다: 질의 {len(queries)}건 · 일별 조회 {len(hits)}건 → {out_path}")


def restore(in_path):
    import os
    import sys as _sys
    _sys.path.insert(0, os.getcwd())
    import django
    django.setup()
    from django.db import transaction
    from wagtail.contrib.search_promotions.models import Query, QueryDailyHits

    data = json.load(open(in_path, encoding="utf-8"))
    if Query.objects.exists() or QueryDailyHits.objects.exists():
        sys.exit("새 테이블이 비어 있지 않다. 아무것도 넣지 않고 멈춘다")
    with transaction.atomic():
        Query.objects.bulk_create([Query(id=i, query_string=s) for i, s in data["queries"]])
        QueryDailyHits.objects.bulk_create(
            [QueryDailyHits(id=i, date=d, hits=h, query_id=q) for i, d, h, q in data["daily_hits"]]
        )
    print(f"다시 넣었다: 질의 {Query.objects.count()}건 · 일별 조회 {QueryDailyHits.objects.count()}건")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "export":
        export(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 3 and sys.argv[1] == "restore":
        restore(sys.argv[2])
    else:
        sys.exit(__doc__)
