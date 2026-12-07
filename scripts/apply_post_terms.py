#!/usr/bin/env python3
"""Assign city + service categories on every Qatar post. Never rewrites post 2973 body."""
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

from post_terms import CLUSTERS, terms_for

_wp_user = os.environ.get("WP_USER", "cursor")
_wp_pass = os.environ.get("WP_APP_PASSWORD", "")
if not _wp_pass:
    raise SystemExit("Set WP_APP_PASSWORD")
AUTH = base64.b64encode(f"{_wp_user}:{_wp_pass}".encode()).decode()
BASE = "https://www.rukn-eltatawer.com/qa/wp-json"
CTX = ssl.create_default_context()
HEADERS = {
    "Authorization": f"Basic {AUTH}",
    "User-Agent": "Mozilla/5.0 CursorPostTerms/1.0",
    "Content-Type": "application/json",
}
LOCKED = 2973


def api(path, method="GET", data=None, timeout=180):
    url = path if path.startswith("http") else BASE + path
    body = None if data is None else json.dumps(data, ensure_ascii=False).encode()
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
    if "set-post-terms" not in code or "ensure-terms" not in code:
        raise SystemExit("snippet missing term routes")
    if "wp_safe_redirect(home_url(RUKN_QA_LEAK)" in code:
        raise SystemExit("snippet still 301s leak city posts")
    st, sn, _ = api("/code-snippets/v1/snippets/5")
    note(f"snippet GET {st} active={sn.get('active') if isinstance(sn, dict) else sn}")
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


def fetch_posts():
    items = []
    page = 1
    while True:
        st, rows, hdr = api(
            f"/wp/v2/posts?per_page=100&page={page}&status=publish&context=edit&_fields=id,slug,title,status"
        )
        if st != 200 or not isinstance(rows, list) or not rows:
            if page == 1:
                raise SystemExit(f"posts fetch failed {st} {rows}")
            break
        items.extend(rows)
        pages = int(hdr.get("x-wp-totalpages") or 1)
        if page >= pages:
            break
        page += 1
        time.sleep(0.05)
    return items


def title_of(p):
    t = p.get("title") or {}
    return unescape(t.get("raw") or t.get("rendered") or "")


def collect(posts):
    mapped = []
    terms = {}
    for p in posts:
        pid = int(p["id"])
        slug = p.get("slug") or ""
        title = title_of(p)
        row = terms_for(pid, title, slug)
        mapped.append(row)
        for cat in row["categories"]:
            key = ("category", cat["slug"])
            prev = terms.get(key)
            if not prev or (cat.get("parent") and not prev.get("parent")):
                terms[key] = {
                    "taxonomy": "category",
                    "slug": cat["slug"],
                    "name": cat["name"],
                    "parent": cat.get("parent") or "",
                    "description": cat.get("description") or "",
                }
        if row.get("city"):
            c = row["city"]
            terms[("cities", c["slug"])] = {
                "taxonomy": "cities",
                "slug": c["slug"],
                "name": c["name"],
                "parent": "",
                "description": f"مقالات خدمات ركن التطور في {c['name']}، قطر.",
            }
    ordered = []
    for key, term in terms.items():
        if term["taxonomy"] == "cities" or not term.get("parent"):
            ordered.append(term)
    for key, term in terms.items():
        if term["taxonomy"] == "category" and term.get("parent"):
            ordered.append(term)
    return mapped, ordered


def chunks(seq, n):
    for i in range(0, len(seq), n):
        yield seq[i : i + n]


def main():
    lockcheck()
    push_snippet()
    lockcheck()
    posts = fetch_posts()
    note(f"posts {len(posts)}")
    mapped, terms = collect(posts)
    note(f"unique terms {len(terms)} mapped {len(mapped)}")
    created = updated = 0
    for batch in chunks(terms, 40):
        st, out, _ = api("/rukn-qa/v1/ensure-terms", "POST", {"terms": batch})
        note(f"ENSURE http={st} {out if not isinstance(out, dict) else {k: out.get(k) for k in ('created','updated','errors','ok')}}")
        if st not in (200, 201) or not isinstance(out, dict) or out.get("code"):
            raise SystemExit(f"ensure-terms failed: {out}")
        created += int(out.get("created") or 0)
        updated += int(out.get("updated") or 0)
        time.sleep(0.2)
    assigned = 0
    for i, batch in enumerate(chunks(mapped, 25), 1):
        payload = {
            "items": [
                {
                    "id": r["id"],
                    "categories": r["cat_slugs"],
                    "city": r.get("city_slug") or "",
                    "preserve_cities": bool(r.get("preserve_cities")),
                }
                for r in batch
            ]
        }
        st, out, _ = api("/rukn-qa/v1/set-post-terms", "POST", payload, timeout=180)
        ok = isinstance(out, dict) and out.get("ok")
        note(f"SET batch={i} http={st} count={out.get('count') if isinstance(out, dict) else out} ok={ok}")
        if st not in (200, 201) or not ok:
            raise SystemExit(f"set-post-terms failed: {out}")
        assigned += int(out.get("count") or 0)
        time.sleep(0.25)
        if i % 8 == 0:
            lockcheck()
    samples = []
    for slug in (
        "apartment-cleaning-doha",
        "water-leak-detection-doha",
        "house-cleaning-in-qatar",
        "water-leak-detection-company-in-qatar",
        "hospital-clinic-cleaning-doha",
        "ac-installation-and-maintenance-technician-in-qatar",
    ):
        st, rows, _ = api(
            f"/wp/v2/posts?slug={slug}&context=edit&_fields=id,slug,title,categories,cities"
        )
        samples.append({"slug": slug, "http": st, "rows": rows})
        note(f"SAMPLE {slug} {rows}")
    lockcheck()
    summary = {
        "posts": len(posts),
        "terms": len(terms),
        "created": created,
        "updated": updated,
        "assigned": assigned,
        "clusters": list(CLUSTERS),
        "samples": samples,
        "locked": 2973,
    }
    out = Path(__file__).resolve().parents[1] / "audit" / "post-terms.json"
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    note(json.dumps({"posts": len(posts), "terms": len(terms), "assigned": assigned}, ensure_ascii=False))
    note("DONE apply_post_terms")


if __name__ == "__main__":
    main()
