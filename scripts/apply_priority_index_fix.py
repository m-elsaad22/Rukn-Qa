#!/usr/bin/env python3
"""Unique priority nationals + city pages. Never writes post 2973. Never deletes posts."""
from __future__ import annotations

import base64
import json
import os
import ssl
import time
import urllib.error
import urllib.request
from html import unescape
from pathlib import Path

from city_profiles import city_from_slug_title
from city_service_articles import build_city_article
from kayan_article_builder import classify
from priority_city_copy import is_priority
from priority_unique_articles import ARTICLES, EXPECT_PTYPE, SLUGS, TITLES, UNIQUE_H2, payload_for

_wp_user = os.environ.get("WP_USER", "cursor")
_wp_pass = os.environ.get("WP_APP_PASSWORD", "")
if not _wp_pass:
    raise SystemExit("Set WP_APP_PASSWORD")
AUTH = base64.b64encode(f"{_wp_user}:{_wp_pass}".encode()).decode()
BASE = "https://www.rukn-eltatawer.com/qa/wp-json"
SITE = "https://www.rukn-eltatawer.com/qa"
CTX = ssl.create_default_context()
HEADERS = {
    "Authorization": f"Basic {AUTH}",
    "User-Agent": "Mozilla/5.0 CursorPriorityIndex/1.0",
    "Content-Type": "application/json",
}
LOCKED = 2973
BATCH = 6


def api(path, method="GET", data=None, timeout=180):
    url = path if path.startswith("http") else BASE + path
    body = None if data is None else json.dumps(data).encode()
    last = None
    for attempt in range(5):
        req = urllib.request.Request(url, data=body, headers=HEADERS, method=method)
        try:
            with urllib.request.urlopen(req, context=CTX, timeout=timeout) as r:
                raw = r.read().decode() or "null"
                try:
                    return r.status, json.loads(raw), {k.lower(): v for k, v in r.headers.items()}
                except json.JSONDecodeError:
                    return r.status, raw, {k.lower(): v for k, v in r.headers.items()}
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            try:
                return e.code, json.loads(raw), {}
            except Exception:
                return e.code, raw[:800], {}
        except Exception as e:
            last = e
            time.sleep(2 * (attempt + 1))
    raise last


def note(msg):
    print(msg, flush=True)


def lockcheck():
    st, p, _ = api(f"/wp/v2/posts/{LOCKED}?context=edit&_fields=id,slug,status,title")
    title = unescape((p.get("title") or {}).get("raw") or (p.get("title") or {}).get("rendered") or "")
    ok = (
        st == 200
        and p.get("id") == LOCKED
        and p.get("slug") == "water-leak-detection-company-in-qatar"
        and p.get("status") == "publish"
        and title == "شركة كشف تسربات المياه في قطر"
    )
    note(f"LOCK 2973 ok={ok} title={title!r}")
    if not ok:
        raise SystemExit("Ranking post 2973 changed — aborting")
    st2, p2, _ = api(f"/wp/v2/posts/{LOCKED}?context=edit&_fields=content")
    raw = ((p2.get("content") or {}).get("raw") or "") if isinstance(p2, dict) else ""
    if "الحل النهائي 2026" not in raw or "لماذا أصبح البحث عن شركة كشف تسربات المياه في قطر" not in raw:
        raise SystemExit("Ranking post 2973 body marker missing — aborting")
    note("LOCK 2973 body markers present")


def push_snippet():
    snippet_path = Path(__file__).with_name("snippet-rukn-qatar.php")
    code = snippet_path.read_text(encoding="utf-8")
    if "rukn_qa_index_priority_v2" not in code:
        raise SystemExit("snippet missing index-priority patch")
    if "wp_safe_redirect(home_url(RUKN_QA_LEAK)" in code:
        raise SystemExit("snippet still 301s leak city posts")
    st, sn, _ = api("/code-snippets/v1/snippets/5")
    payload = {
        "name": "Rukn Qatar SEO and contact fix",
        "desc": sn.get("desc") if isinstance(sn, dict) else "",
        "code": code,
        "tags": sn.get("tags") if isinstance(sn, dict) else [],
        "scope": "global",
        "active": True,
        "priority": (sn.get("priority") if isinstance(sn, dict) else 10) or 10,
    }
    st, out, _ = api("/code-snippets/v1/snippets/5", "PUT", payload, timeout=180)
    err = out.get("code_error") if isinstance(out, dict) else out
    note(f"snippet PUT {st} err={err!r} len={len(code)}")
    if st not in (200, 201) or (isinstance(out, dict) and out.get("code_error")):
        raise SystemExit(f"snippet update failed: {out}")


def rm_meta(pid, **kwargs):
    if int(pid) == LOCKED:
        return
    meta = {}
    if kwargs.get("title"):
        meta["rank_math_title"] = f"{kwargs['title']} | ركن التطور قطر"
    if kwargs.get("description"):
        meta["rank_math_description"] = kwargs["description"]
    if kwargs.get("keyword"):
        meta["rank_math_focus_keyword"] = kwargs["keyword"]
    if kwargs.get("robots"):
        meta["rank_math_robots"] = kwargs["robots"]
    if kwargs.get("canonical"):
        meta["rank_math_canonical_url"] = kwargs["canonical"]
    if not meta:
        return
    return api(
        "/rankmath/v1/updateMeta",
        "POST",
        {"objectType": "post", "objectID": int(pid), "meta": meta},
    )


def rewrite_nationals():
    rows = []
    for pid, kind in ARTICLES.items():
        if pid == LOCKED:
            raise SystemExit("locked id in nationals")
        title = TITLES[pid]
        slug = SLUGS[pid]
        payload = payload_for(pid, title, slug)
        if payload["words"] < 1100:
            raise SystemExit(f"{pid} only {payload['words']} words")
        if payload["ptype"] != EXPECT_PTYPE[kind]:
            raise SystemExit(f"{pid} classified {payload['ptype']} != {EXPECT_PTYPE[kind]}")
        marker = UNIQUE_H2[pid]
        if marker not in payload["html"]:
            raise SystemExit(f"{pid} missing marker {marker!r}")
        st, out, _ = api(
            "/rukn-qa/v1/post-blocks",
            "POST",
            {
                "id": pid,
                "content": payload["html"],
                "excerpt": payload["excerpt"],
                "meta": payload.get("meta") or {},
            },
        )
        note(f"NAT {pid} {slug} http={st} words={payload['words']} kind={kind}")
        if st not in (200, 201) or (isinstance(out, dict) and out.get("code") == "locked"):
            raise SystemExit(f"rewrite failed {pid}: {out}")
        rm_meta(
            pid,
            title=title,
            description=payload["desc"],
            keyword=title,
            robots=["index", "follow"],
            canonical=f"{SITE}/{slug}/",
        )
        api("/rukn-qa/v1/redirect-delete", "POST", {"from": slug})
        rows.append({"id": pid, "slug": slug, "words": payload["words"], "http": st})
        time.sleep(0.15)
        if len(rows) % 6 == 0:
            lockcheck()
    return rows


def fetch_posts():
    items = []
    page = 1
    while True:
        st, rows, hdr = api(
            f"/wp/v2/posts?per_page=100&page={page}&status=publish&context=edit&_fields=id,slug,title"
        )
        if st != 200 or not isinstance(rows, list) or not rows:
            if page == 1:
                raise SystemExit(f"posts fetch failed {st}")
            break
        items.extend(rows)
        pages = int(hdr.get("x-wp-totalpages") or 1)
        if page >= pages:
            break
        page += 1
        time.sleep(0.04)
    return items


def title_of(p):
    t = p.get("title") or {}
    return unescape(t.get("raw") or t.get("rendered") or "")


def rewrite_cities(posts):
    jobs = []
    skipped = 0
    for p in posts:
        pid = int(p["id"])
        if pid == LOCKED:
            continue
        slug = p.get("slug") or ""
        title = title_of(p)
        city = city_from_slug_title(slug, title)
        if city == "قطر":
            continue
        ptype = classify(title, slug)
        if not is_priority(title, slug, ptype):
            skipped += 1
            continue
        html, desc, words = build_city_article(title, slug)
        jobs.append(
            {
                "id": pid,
                "slug": slug,
                "title": title,
                "content": html,
                "excerpt": desc,
                "description": desc,
                "canonical": f"{SITE}/{slug}/",
                "words": words,
            }
        )
    note(f"city jobs {len(jobs)} skipped_non_priority {skipped}")
    updated = 0
    fails = []
    for i in range(0, len(jobs), BATCH):
        chunk = jobs[i : i + BATCH]
        payload = [{k: j[k] for k in ("id", "slug", "title", "content", "excerpt", "description", "canonical")} for j in chunk]
        st, out, _ = api("/rukn-qa/v1/bulk-publish-posts", "POST", {"items": payload}, timeout=180)
        n = out.get("updated") if isinstance(out, dict) else 0
        if st not in (200, 201) or not n:
            fails.append({"http": st, "ids": [j["id"] for j in chunk], "out": str(out)[:200]})
            note(f"CITY FAIL {i} http={st} {str(out)[:160]}")
        else:
            updated += int(n)
            if (i // BATCH) % 12 == 0:
                note(f"city {updated}/{len(jobs)} last={chunk[-1]['slug']} words={chunk[-1]['words']}")
                lockcheck()
        time.sleep(0.25)
    return {"jobs": len(jobs), "updated": updated, "fails": fails[:20]}


def fix_contact():
    st, pages, _ = api("/wp/v2/pages?slug=contact-us-2&status=publish&_fields=id,slug")
    if not isinstance(pages, list) or not pages:
        note("contact-us-2 missing")
        return None
    pid = pages[0]["id"]
    st, out, _ = api(
        "/rankmath/v1/updateMeta",
        "POST",
        {
            "objectType": "post",
            "objectID": int(pid),
            "meta": {
                "rank_math_canonical_url": f"{SITE}/contact-us/",
                "rank_math_robots": ["noindex", "follow"],
            },
        },
    )
    note(f"CONTACT-2 {pid} http={st}")
    return pid


def main():
    lockcheck()
    push_snippet()
    lockcheck()
    nats = rewrite_nationals()
    lockcheck()
    posts = fetch_posts()
    note(f"posts {len(posts)}")
    cities = rewrite_cities(posts)
    contact = fix_contact()
    st, flushed, _ = api("/rukn-qa/v1/flush-rewrites", "POST", {})
    note(f"FLUSH {st} {flushed}")
    st, purged, _ = api("/rukn-qa/v1/purge-cache", "POST", {})
    note(f"PURGE {st} {purged}")
    lockcheck()
    summary = {
        "locked": 2973,
        "nationals": nats,
        "cities": cities,
        "contact_us_2": contact,
        "posts": len(posts),
    }
    out = Path(__file__).resolve().parents[1] / "audit" / "priority-index-fix.json"
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    note(json.dumps({"nats": len(nats), "city_jobs": cities.get("jobs"), "city_updated": cities.get("updated")}, ensure_ascii=False))
    note("DONE apply_priority_index_fix")


if __name__ == "__main__":
    main()
