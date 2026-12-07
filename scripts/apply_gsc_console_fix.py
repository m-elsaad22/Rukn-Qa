#!/usr/bin/env python3
"""Apply Qatar /qa/ Search Console indexing fixes. Never rewrites post 2973 body."""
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

_wp_user = os.environ.get("WP_USER", "cursor")
_wp_pass = os.environ.get("WP_APP_PASSWORD", "")
if not _wp_pass:
    raise SystemExit("Set WP_APP_PASSWORD")
AUTH = base64.b64encode(f"{_wp_user}:{_wp_pass}".encode()).decode()
BASE = "https://www.rukn-eltatawer.com/qa/wp-json"
CTX = ssl.create_default_context()
HEADERS = {
    "Authorization": f"Basic {AUTH}",
    "User-Agent": "Mozilla/5.0 CursorGSCConsole/1.0",
    "Content-Type": "application/json",
}
LOCKED = 2973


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
                    return r.status, json.loads(raw)
                except json.JSONDecodeError:
                    return r.status, raw
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            try:
                return e.code, json.loads(raw)
            except Exception:
                return e.code, raw[:800]
        except Exception as e:
            last = e
            time.sleep(2 * (attempt + 1))
    raise last


def note(msg):
    print(msg, flush=True)


def lockcheck():
    st, p = api(f"/wp/v2/posts/{LOCKED}?context=edit&_fields=id,slug,status,title")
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
    st2, p2 = api(f"/wp/v2/posts/{LOCKED}?context=edit&_fields=content")
    raw = ((p2.get("content") or {}).get("raw") or "") if isinstance(p2, dict) else ""
    if "الحل النهائي 2026" not in raw or "لماذا أصبح البحث عن شركة كشف تسربات المياه في قطر" not in raw:
        raise SystemExit("Ranking post 2973 body marker missing — aborting")
    note("LOCK 2973 body markers present")


def push_snippet():
    snippet_path = Path(__file__).with_name("snippet-rukn-qatar.php")
    code = snippet_path.read_text(encoding="utf-8")
    if "rukn_qa_gsc_console_v1" not in code or "rukn_qa_inject_hreflang" not in code:
        raise SystemExit("snippet missing GSC console patch")
    if "rukn_qa_rewrite_fake_en_hrefs" not in code or "rukn_qa_ensure_document_title" not in code:
        raise SystemExit("snippet missing GSC crawlability patch")
    if "wp_safe_redirect(home_url(RUKN_QA_LEAK)" in code:
        raise SystemExit("snippet still 301s leak city posts")
    st, sn = api("/code-snippets/v1/snippets/5")
    payload = {
        "name": sn.get("name") if isinstance(sn, dict) else "Rukn Qatar SEO and contact fix",
        "desc": sn.get("desc") if isinstance(sn, dict) else "",
        "code": code,
        "tags": sn.get("tags") if isinstance(sn, dict) else [],
        "scope": "global",
        "active": True,
        "priority": (sn.get("priority") if isinstance(sn, dict) else 10) or 10,
    }
    st, out = api("/code-snippets/v1/snippets/5", "PUT", payload, timeout=180)
    err = out.get("code_error") if isinstance(out, dict) else out
    note(f"snippet PUT {st} err={err!r} len={len(code)}")
    if st not in (200, 201) or (isinstance(out, dict) and out.get("code_error")):
        raise SystemExit(f"snippet update failed: {out}")


def reindex_articles(rows):
    fixed = []
    for row in rows or []:
        pid = int(row.get("ID") or 0)
        ptype = row.get("post_type")
        slug = row.get("post_name")
        if pid in (0, LOCKED, 8990):
            continue
        if ptype not in ("post", "page"):
            continue
        if ptype == "page" and slug in ("contact-us-2",):
            continue
        st, out = api(
            "/rankmath/v1/updateMeta",
            "POST",
            {
                "objectType": "post",
                "objectID": pid,
                "meta": {"rank_math_robots": ["index", "follow"]},
            },
        )
        note(f"reindex {ptype} {pid} {slug} http={st}")
        fixed.append({"id": pid, "slug": slug, "type": ptype, "http": st})
        time.sleep(0.05)
    return fixed


def public_get(url, timeout=40):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 CursorGSCConsole/1.0", "Cache-Control": "no-cache"},
    )
    with urllib.request.urlopen(req, context=CTX, timeout=timeout) as r:
        return r.status, r.geturl(), r.read().decode("utf-8", "replace")


def verify_live():
    import re

    checks = {}
    pages = {
        "home": "https://www.rukn-eltatawer.com/qa/",
        "leak": "https://www.rukn-eltatawer.com/qa/water-leak-detection-company-in-qatar/",
        "city": "https://www.rukn-eltatawer.com/qa/water-leak-detection-doha/",
        "cat": "https://www.rukn-eltatawer.com/qa/water-leak-detection/",
        "svc": "https://www.rukn-eltatawer.com/qa/services/water-leak-detection/",
        "en_leak": "https://www.rukn-eltatawer.com/qa/en/water-leak-detection-qatar-en/",
    }
    for name, url in pages.items():
        try:
            st, final, html = public_get(url)
        except Exception as e:
            checks[name] = {"error": str(e)}
            note(f"LIVE {name} error {e}")
            continue
        links = re.findall(r'<link[^>]*hreflang=["\']([^"\']+)["\'][^>]*>', html, flags=re.I)
        switch_en = re.findall(
            r'<a[^>]*kayan-lang-link[^>]*hreflang="en"[^>]*href="([^"]+)"|<a[^>]*href="([^"]+)"[^>]*kayan-lang-link[^>]*hreflang="en"',
            html,
            flags=re.I,
        )
        switch_en_urls = [a or b for a, b in switch_en]
        fake_en = re.findall(r'href="https://www\.rukn-eltatawer\.com/qa/en/([^"]+)"', html)
        fake_en = [
            p
            for p in fake_en
            if p
            and p not in (
                "",
                "water-leak-detection-qatar-en/",
                "roof-insulation-qatar-en/",
                "ac-maintenance-qatar-en/",
            )
        ]
        title = re.search(r"<title>(.*?)</title>", html, flags=re.I | re.S)
        cans = re.findall(r'<link[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', html, flags=re.I)
        robots = re.findall(r'<meta[^>]*name=["\']robots["\'][^>]*content=["\']([^"\']+)', html, flags=re.I)
        row = {
            "http": st,
            "final": final,
            "hreflang": links,
            "switch_en": switch_en_urls[:4],
            "fake_en_hrefs": fake_en[:8],
            "title": (title.group(1).strip()[:120] if title else ""),
            "canonical": cans[:2],
            "robots": robots[:2],
            "marker_2026": "الحل النهائي 2026" in html,
            "uae_leak_href": "https://www.rukn-eltatawer.com/water-leak-detection-company-in-qatar/" in html,
        }
        checks[name] = row
        note(f"LIVE {name} {st} title={row['title']!r} fake_en={len(fake_en)} hreflang={links}")
    return checks


def main():
    lockcheck()
    push_snippet()
    lockcheck()
    st, flushed = api("/rukn-qa/v1/flush-rewrites", "POST", {})
    note(f"FLUSH {st} {flushed}")
    st, audit = api("/rukn-qa/v1/gsc-audit")
    note(f"AUDIT {st} count={(audit or {}).get('noindex_count') if isinstance(audit, dict) else audit}")
    rows = (audit or {}).get("noindex") if isinstance(audit, dict) else []
    fixed = reindex_articles(rows)
    lockcheck()
    st, canon = api(
        "/rankmath/v1/updateMeta",
        "POST",
        {
            "objectType": "post",
            "objectID": LOCKED,
            "meta": {
                "rank_math_canonical_url": "https://www.rukn-eltatawer.com/qa/water-leak-detection-company-in-qatar/",
                "rank_math_robots": ["index", "follow"],
            },
        },
    )
    note(f"CANON 2973 {st}")
    st, svc = api(
        "/rankmath/v1/updateMeta",
        "POST",
        {
            "objectType": "post",
            "objectID": 1877,
            "meta": {
                "rank_math_canonical_url": "https://www.rukn-eltatawer.com/qa/water-leak-detection-company-in-qatar/",
                "rank_math_robots": ["noindex", "follow"],
            },
        },
    )
    note(f"SERVICE 1877 {st}")
    st, purged = api("/rukn-qa/v1/purge-cache", "POST", {})
    note(f"PURGE {st} {purged}")
    st, audit2 = api("/rukn-qa/v1/gsc-audit")
    live = verify_live()
    summary = {
        "locked": 2973,
        "noindex_before": rows,
        "reindexed": fixed,
        "noindex_after": (audit2 or {}).get("noindex") if isinstance(audit2, dict) else audit2,
        "purged": purged,
        "live": live,
    }
    out = Path(__file__).resolve().parents[1] / "audit" / "gsc-console-fix.json"
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    note("DONE apply_gsc_console_fix")


if __name__ == "__main__":
    main()
