#!/usr/bin/env python3
"""Link UAE (root) media into the Qatar library without copying files. Never writes post 2973."""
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
    "User-Agent": "Mozilla/5.0 CursorParentMedia/1.0",
    "Content-Type": "application/json",
}
LOCKED = 2973
PARENT_UPLOADS = "https://www.rukn-eltatawer.com/wp-content/uploads/"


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
                    return r.status, json.loads(raw), dict(r.headers)
                except json.JSONDecodeError:
                    return r.status, raw, dict(r.headers)
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            try:
                return e.code, json.loads(raw), dict(e.headers)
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
    if "import-parent-media" not in code or "RUKN_QA_PARENT_UPLOADS" not in code:
        raise SystemExit("snippet missing parent-media import")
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


def import_all():
    page = 1
    pages = []
    imported = exists = skip = error = 0
    parent_total = 0
    while True:
        st, out, _ = api("/rukn-qa/v1/import-parent-media", "POST", {"page": page, "per_page": 50})
        note(f"IMPORT page={page} http={st} {out if not isinstance(out, dict) else {k: out.get(k) for k in ('page','imported','exists','skip','error','count','total','pages','done','copied_files')}}")
        if st not in (200, 201) or not isinstance(out, dict):
            raise SystemExit(f"import failed page {page}: {out}")
        if out.get("code"):
            raise SystemExit(f"import error page {page}: {out}")
        pages.append(out)
        imported += int(out.get("imported") or 0)
        exists += int(out.get("exists") or 0)
        skip += int(out.get("skip") or 0)
        error += int(out.get("error") or 0)
        parent_total = int(out.get("total") or parent_total)
        total_pages = int(out.get("pages") or page)
        if out.get("done") or page >= total_pages:
            break
        page += 1
        time.sleep(0.35)
        if page % 5 == 0:
            lockcheck()
    return {
        "pages": pages,
        "imported": imported,
        "exists": exists,
        "skip": skip,
        "error": error,
        "parent_total": parent_total,
        "copied_files": 0,
    }


def sample_linked():
    st, rows, hdrs = api("/wp/v2/media?per_page=5&orderby=id&order=desc&_fields=id,source_url,mime_type,guid")
    total = hdrs.get("X-WP-Total") or hdrs.get("x-wp-total")
    linked = []
    for row in rows if isinstance(rows, list) else []:
        url = (row.get("source_url") or "")
        linked.append({"id": row.get("id"), "source_url": url, "parent": url.startswith(PARENT_UPLOADS)})
    return {"library_total": total, "sample": linked}


def main():
    lockcheck()
    push_snippet()
    lockcheck()
    st, before, _ = api("/rukn-qa/v1/parent-media")
    note(f"BEFORE {st} {before}")
    result = import_all()
    st, after, _ = api("/rukn-qa/v1/parent-media")
    note(f"AFTER {st} {after}")
    sample = sample_linked()
    note(f"SAMPLE {sample}")
    st, purged, _ = api("/rukn-qa/v1/purge-cache", "POST", {})
    note(f"PURGE {st} {purged}")
    lockcheck()
    summary = {
        "before": before,
        "after": after,
        "import": {k: result[k] for k in result if k != "pages"},
        "sample": sample,
        "locked": 2973,
        "copied_files": 0,
    }
    out = Path(__file__).resolve().parents[1] / "audit" / "parent-media-link.json"
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    note(json.dumps({"imported": result["imported"], "exists": result["exists"], "library": sample.get("library_total"), "copied_files": 0}, ensure_ascii=False))
    note("DONE apply_parent_media")


if __name__ == "__main__":
    main()
