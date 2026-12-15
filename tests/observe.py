"""화면과 API에서 「유저가 보는 결과」만 뽑는다 — 글 · 순서 · 링크 · 숫자.

HTML의 class · 속성 · 이미지 주소(렌디션 해시) 같은 구현 세부는 기대값에 넣지 않는다.
각 함수는 Django 테스트 클라이언트를 받아 JSON으로 저장할 수 있는 값(dict · list · str · int)을 돌려준다.
테스트(test_features.py)와 기대값 생성(capture_expected.py)이 같은 함수를 쓴다.
"""
import json
import re

from bs4 import BeautifulSoup
from django.core import mail

from tests import data

HOSTS = re.compile(r"^https?://(testserver|127\.0\.0\.1(:\d+)?|localhost(:\d+)?)")


def norm(text):
    return re.sub(r"\s+", " ", (text or "").replace("\xa0", " ")).strip()


def path_of(href):
    return HOSTS.sub("", href or "")


def soup(response):
    return BeautifulSoup(response.content.decode("utf-8"), "html.parser")


def main_of(s):
    return s.find("main") or s.body or s


def page_view(client, path, **kwargs):
    """한 화면에서 유저가 보는 것: 상태 · 제목 · 큰 제목 · 본문 글 · 링크(글, 주소) · 그림 설명."""
    response = client.get(path, **kwargs)
    out = {"path": path, "status": response.status_code}
    if "text/html" in response.get("Content-Type", ""):
        s = soup(response)
        main = main_of(s)
        out.update(
            title=norm(s.title.get_text()) if s.title else "",
            h1=[norm(h.get_text()) for h in main.find_all("h1")],
            text=norm(main.get_text(" ")),
            links=[[norm(a.get_text()), path_of(a["href"])] for a in main.find_all("a", href=True)],
            images=[norm(i.get("alt")) for i in main.find_all("img")],
        )
    return out


# ---------------------------------------------------------------- K1 메뉴
def k1_menu(client):
    home = client.get("/")
    s = soup(home)
    nav = s.find(id="main-navigation")
    top = nav.find("ul").find_all("li", recursive=False)
    items = [[norm(li.find("a").get_text()), path_of(li.find("a")["href"])] for li in top]
    button = s.find("button", attrs={"aria-label": "Mobile menu"})
    target = button.get("data-target") or ("#" + button.get("aria-controls", ""))
    return {
        "items": items,
        "submenu_items": len(nav.find_all("li")) - len(top),
        "reachable": {href: client.get(href).status_code for _, href in items},
        "toggle": {
            "label": button.get("aria-label"),
            "initially_expanded": button.get("aria-expanded"),
            "reads": norm(button.find(class_="sr-only").get_text()),
            "controls": target,
            "controls_exists": s.select_one(target) is not None,
            "target_initially_collapsed": "collapse" in (nav.get("class") or []),
        },
    }


# ---------------------------------------------------------------- K2 블로그
def _blog_items(s):
    return [
        {
            "title": norm(li.select_one(".blog-list-title").get_text()),
            "intro": norm(li.select_one(".text p").get_text()),
            "footer": norm(li.select_one(".footer").get_text()),
            "href": path_of(li.find("a")["href"]),
        }
        for li in s.select(".blog-list-item")
    ]


def k2_blog(client):
    index = soup(client.get("/blog/"))
    tags = [[norm(a.get_text()), path_of(a["href"])] for a in index.select("ul.blog-tags li a")]
    per_tag = {}
    for name, href in tags:
        response = client.get(href, follow=True)  # 태그 링크는 끝에 /가 없어 브라우저처럼 따라간다
        s = soup(response)
        viewing = s.find("span", class_="outline")
        per_tag[name] = {
            "status": response.status_code,
            "followed": [[path_of(u), c] for u, c in response.redirect_chain],
            "viewing": norm(viewing.get_text()) if viewing else None,
            "titles": [i["title"] for i in _blog_items(s)],
        }
    posts = _blog_items(index)
    return {
        "index": posts,
        "tags": tags,
        "per_tag": per_tag,
        "posts": [page_view(client, p["href"]) for p in posts],
    }


# ---------------------------------------------------------------- K3 빵
def _bread_items(s):
    out = []
    for a in s.select(".bread-list-item"):
        meta = {norm(li.find("span").get_text()): norm(li.get_text().replace(li.find("span").get_text(), "", 1))
                for li in a.select(".bread-meta li")}
        out.append({"title": norm(a.find("h2").get_text()), "href": path_of(a["href"]), "meta": meta})
    return out


def k3_breads(client):
    index = soup(client.get("/breads/"))
    items = _bread_items(index)
    details = []
    for item in items:
        response = client.get(item["href"])
        s = soup(response)
        meta = {norm(li.find("h4").get_text()): norm(li.find("p").get_text())
                for li in s.select(".bread-meta > li") if li.find("p")}
        ingredients = [norm(x.get_text()) for x in s.select(".bread-meta li ul li")]
        details.append({"view": page_view(client, item["href"]), "meta": meta, "ingredients": ingredients})
    return {"index": items, "details": details}


# ---------------------------------------------------------------- K4 매장 (현재 시각을 고정해서 본다)
def _location(client, href):
    response = client.get(href)
    s = soup(response)
    status = s.select_one(".stand-first")
    return {
        "status": response.status_code,
        "state": norm(status.get_text()) if status else None,
        "hours": [[norm(t.select_one(".day").get_text()), norm(t.select_one(".hours").get_text())]
                  for t in s.select(".location-time")],
        "address": norm(s.select_one(".location-address address").get_text()) if s.select_one(".location-address address") else None,
    }


def k4_locations(client):
    index = soup(client.get("/locations/"))
    hrefs = []
    for a in main_of(index).find_all("a", href=True):
        h = path_of(a["href"])
        if h.startswith("/locations/") and h != "/locations/" and h not in hrefs:
            hrefs.append(h)
    result = {"index": page_view(client, "/locations/"), "locations": hrefs, "by_time": {}}
    for name, moment in data.FROZEN_TIMES.items():
        with data.frozen_now(moment):
            result["by_time"][name] = {h: _location(client, h) for h in hrefs}
    with data.frozen_now(data.FROZEN_TIMES["wed_10:00"]):
        result["views"] = [page_view(client, h) for h in hrefs]
    return result


# ---------------------------------------------------------------- K5 검색
def _search(client, query, **extra):
    response = client.get("/search/", {"q": query, **extra})
    s = soup(response)
    results = []
    for li in main_of(s).select("ul li"):
        h4 = li.find("h4")
        if not h4 or not h4.find("a"):
            continue
        a = h4.find("a")
        label = norm(h4.get_text().replace(a.get_text(), "", 1))
        results.append([label, norm(a.get_text()), path_of(a["href"])])
    return {"query": query, "extra": extra, "status": response.status_code,
            "text": norm(main_of(s).get_text(" ")), "results": results}


def k5_search(client):
    queries = ["bread", "Reykjavik", "ice", "Iceland", "yeast", "zzzz", ""]
    out = [_search(client, q) for q in queries]
    out.append(_search(client, "bread", page="2"))
    out.append(_search(client, "bread", page="abc"))
    return out


# ---------------------------------------------------------------- K6 문의
def _form_fields(s):
    form = [f for f in main_of(s).find_all("form") if f.find(attrs={"name": "subject"})][0]
    fields = []
    for field in form.find_all(["input", "textarea", "select"]):
        name = field.get("name")
        if name in (None, "csrfmiddlewaretoken", "q"):
            continue
        label = form.find("label", attrs={"for": field.get("id")}) if field.get("id") else None
        options = [norm(o.get_text()) for o in field.find_all("option")] if field.name == "select" else None
        fields.append({"name": name, "label": norm(label.get_text()) if label else None, "options": options})
    return fields


def k6_contact(client):
    from wagtail.contrib.forms.models import FormSubmission

    page = client.get("/contact-us/")
    before = FormSubmission.objects.count()
    payload = {"subject": "Hello", "your_name": "Tester", "your_email": "tester@example.com",
               "purpose": "Comment", "body": "Nice bread."}
    mail.outbox.clear()
    sent = client.post("/contact-us/", payload)
    after_send = FormSubmission.objects.count()
    submission = FormSubmission.objects.order_by("-id").first()
    form_data = submission.form_data
    if isinstance(form_data, str):  # 2.x는 JSON 글, 목표 판은 JSON 값
        form_data = json.loads(form_data)
    mails = [m.subject for m in mail.outbox]
    invalid = client.post("/contact-us/", {"subject": ""})
    return {
        "get": page_view(client, "/contact-us/"),
        "fields": _form_fields(soup(page)),
        "sent": {"status": sent.status_code, "text": norm(main_of(soup(sent)).get_text(" "))},
        "submissions": {"before": before, "after_send": after_send, "last_form_data": form_data},
        "mail": {"count": len(mails), "subjects": mails},
        "invalid": {"status": invalid.status_code, "text": norm(main_of(soup(invalid)).get_text(" ")),
                    "submissions_after": FormSubmission.objects.count()},
    }


# ---------------------------------------------------------------- K7 외부 연동 API
def _json(client, path):
    response = client.get(path)
    body = json.loads(response.content.decode("utf-8"))
    return response.status_code, body


def _clean(value):
    """호스트 이름은 테스트 클라이언트(testserver)와 사이트 설정(127.0.0.1:8000)에서 온다. 그대로 두되 testserver만 통일."""
    return json.loads(json.dumps(value).replace("http://testserver", "http://HOST"))


def k7_api(client):
    pages = []
    status, first = _json(client, "/api/v2/pages/?limit=20&offset=0")
    pages += first["items"]
    _, second = _json(client, "/api/v2/pages/?limit=20&offset=20")
    pages += second["items"]
    default_status, default = _json(client, "/api/v2/pages/")
    over_status, over = _json(client, "/api/v2/pages/?limit=21")
    type_status, typed = _json(client, "/api/v2/pages/?type=breads.BreadPage&limit=20")
    slug_status, slugged = _json(client, "/api/v2/pages/?slug=anadama-bread")
    detail_status, detail = _json(client, "/api/v2/pages/34/")
    fields_status, fields = _json(client, "/api/v2/pages/?type=breads.BreadPage&fields=title,origin&limit=2")
    search_status, searched = _json(client, "/api/v2/pages/?search=yeast")
    images_status, images = _json(client, "/api/v2/images/?limit=20")
    images2_status, images2 = _json(client, "/api/v2/images/?limit=20&offset=20")
    docs_status, docs = _json(client, "/api/v2/documents/")
    return _clean({
        "pages": {"total_count": first["meta"]["total_count"], "items": pages},
        "default_list": {"status": default_status, "total_count": default["meta"]["total_count"], "returned": len(default["items"])},
        "limit_over_max": {"status": over_status, "body": over},
        "by_type": {"status": type_status, "total_count": typed["meta"]["total_count"], "titles": [i["title"] for i in typed["items"]]},
        "by_slug": {"status": slug_status, "items": slugged["items"]},
        "detail": {"status": detail_status, "body": detail},
        "fields": {"status": fields_status, "body": fields},
        "search": {"status": search_status, "total_count": searched["meta"]["total_count"], "titles": [i["title"] for i in searched["items"]]},
        "images": {"status": images_status, "total_count": images["meta"]["total_count"],
                   "items": images["items"] + images2["items"]},
        "documents": {"status": docs_status, "total_count": docs["meta"]["total_count"], "items": docs["items"]},
    })


# ---------------------------------------------------------------- K8 데이터
def k8_data(client):
    from wagtail.contrib.forms.models import FormSubmission
    from wagtail.documents import get_document_model
    from wagtail.images import get_image_model

    from bakerydemo.base.models import FooterText, People
    from bakerydemo.blog.models import BlogPage
    from bakerydemo.breads.models import BreadPage, BreadType, Country
    from bakerydemo.locations.models import LocationPage

    Page = data.Page
    return {
        "pages": Page.objects.count(),
        "live_pages": Page.objects.live().count(),
        "images": get_image_model().objects.count(),
        "documents": get_document_model().objects.count(),
        "form_submissions": FormSubmission.objects.count(),
        "blog_pages": BlogPage.objects.count(),
        "bread_pages": BreadPage.objects.count(),
        "location_pages": LocationPage.objects.count(),
        "bread_types": BreadType.objects.count(),
        "countries": Country.objects.count(),
        "people": People.objects.count(),
        "footer_texts": FooterText.objects.count(),
        "page_tree": [[p.id, p.title, p.depth, p.slug, p.live] for p in Page.objects.order_by("path")],
        "image_titles": sorted(get_image_model().objects.values_list("title", flat=True)),
    }


# ---------------------------------------------------------------- K9~K14 나머지 화면
def k9_home(client):
    return page_view(client, "/")


def k10_pages(client):
    return {"gallery": page_view(client, "/gallery/"), "about": page_view(client, "/about/")}


def k11_not_found(client):
    return {"missing": page_view(client, "/this-page-does-not-exist/"),
            "location_by_name": page_view(client, "/locations/hof/")}


def k12_breads_paging(client):
    out = {}
    for page in ("1", "2", "99", "abc"):
        s = soup(client.get("/breads/", {"page": page}))
        out[page] = {"titles": [i["title"] for i in _bread_items(s)],
                     "text_tail": norm(main_of(s).get_text(" "))[-60:]}
    return out


def k13_sitemap(client):
    response = client.get("/sitemap.xml")
    body = response.content.decode("utf-8")
    locs = re.findall(r"<loc>([^<]+)</loc>", body)
    return {"status": response.status_code, "content_type": response["Content-Type"].split(";")[0],
            "locs": locs, "count": len(locs)}


def k14_slugs(client):
    out = {}
    for name, index in (("locations", "/locations/"), ("breads", "/breads/"), ("blog", "/blog/")):
        s = main_of(soup(client.get(index)))
        seen = []
        for a in s.find_all("a", href=True):
            href = path_of(a["href"])
            if href.startswith(index) and href != index and "?" not in href and href not in seen:
                seen.append(href)
        out[name] = seen
    return out


OBSERVERS = {
    "k1_menu": k1_menu,
    "k2_blog": k2_blog,
    "k3_breads": k3_breads,
    "k4_locations": k4_locations,
    "k5_search": k5_search,
    "k6_contact": k6_contact,
    "k7_api": k7_api,
    "k8_data": k8_data,
    "k9_home": k9_home,
    "k10_pages": k10_pages,
    "k11_not_found": k11_not_found,
    "k12_breads_paging": k12_breads_paging,
    "k13_sitemap": k13_sitemap,
    "k14_slugs": k14_slugs,
}
