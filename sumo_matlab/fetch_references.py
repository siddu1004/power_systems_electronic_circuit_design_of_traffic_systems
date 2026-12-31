"""Fetch and verify the 8 external sources listed in Stage 6.
No personal data sent. Marks unreachable / paywalled / missing text honestly as 'not verified'.
Outputs:
  Results/Two_Way_SUMO_RESCO/data/reference_verification.json
  Results/Two_Way_SUMO_RESCO/data/reference_verification.csv
"""
import csv
import io
import json
import os
import re
import ssl
import urllib.request
from pathlib import Path

from pypdf import PdfReader

REPO = Path(__file__).resolve().parents[1]
OUT_DIR = REPO / "Results" / "Two_Way_SUMO_RESCO" / "data"
OUT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; AcademicVerificationBot/1.0)"}

SOURCES = [
    {
        "id": "IRC_SP_41_1994",
        "topic": "Saturation flow, IRC SP 41 (1994)",
        "url": "https://law.resource.org/pub/in/bis/irc/irc.gov.in.sp.041.1994.pdf",
        "kind": "pdf",
        "patterns": [r"525\s*[*xX×wW]", r"525\s*w", r"saturation\s+flow", r"5\.5\s*m|3\.5\s*m|18\s*m|7\.0\s*m"],
    },
    {
        "id": "NPTEL_SatFlow",
        "topic": "Saturation flow lecture notes (narrow roads)",
        "url": "https://archive.nptel.ac.in/content/storage2/courses/105104098/TransportationII/lecture8/text/node8.html",
        "kind": "html",
        "patterns": [r"525", r"saturation", r"width", r"1890|1860|1950|2250|2700|2990"],
    },
    {
        "id": "Indo_HCM_WCTR2019",
        "topic": "Saturation flow, Indo-HCM 2017 (WCTR 2019)",
        "url": "https://www.wctrs-society.com/wp-content/uploads/abstracts/mumbai/WCTR2019_Mumbai_263.pdf",
        "kind": "pdf",
        "patterns": [r"630", r"1140\s*[-–]\s*60\s*w", r"500\s*PCU", r"Indo[-\s]*HCM"],
    },
    {
        "id": "IJERT_Ahmedabad",
        "topic": "Criticism of 525 x width (Ahmedabad)",
        "url": "https://www.ijert.org/saturation-flow-rate-measurement-on-a-four-arm-signalized-intersection-of-ahmedabad-city",
        "kind": "html",
        "patterns": [r"525", r"saturation\s+flow", r"PCU", r"measured|observed"],
    },
    {
        "id": "Coimbatore_CMP",
        "topic": "Coimbatore Mobility Plan (Avinashi Rd SITRA 43,423)",
        "url": "https://www.scribd.com/document/772087865/Coimbatore-CMP-Final-Report-R1",
        "kind": "html",
        "patterns": [r"43,?423", r"SITRA", r"Avinashi"],
    },
    {
        "id": "Peelamedu_Study",
        "topic": "Count at Peelamedu (3419 PCU/h peak)",
        "url": "https://environmentclearance.nic.in/writereaddata/Form-2FB/Infra/22102019Z54T8C8STRAFFICCONGESTIONSTUDY.pdf",
        "kind": "pdf",
        "patterns": [r"3,?419", r"PCU", r"Peelamedu|Avinashi", r"peak|morning|evening|direction"],
    },
    {
        "id": "IS_7537_Draft",
        "topic": "Traffic signal standard, IS 7537 draft",
        "url": "https://services.bis.gov.in/tmp/PDDETD37726044_16122024_0.pdf",
        "kind": "pdf",
        "patterns": [r"24\s*V|48\s*V|230\s*V|voltage", r"LED", r"conflict", r"green|amber|red"],
    },
    {
        "id": "RESCO_GitHub",
        "topic": "RESCO benchmark repository (Ault & Sharon, NeurIPS 2021)",
        "url": "https://github.com/Pi-Star-Lab/RESCO",
        "kind": "html",
        "patterns": [r"Ault", r"Sharon", r"NeurIPS", r"2021"],
    },
]


def fetch(url: str, timeout: int = 35):
    req = urllib.request.Request(url, headers=HEADERS)
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return resp.status, resp.read(), resp.headers.get("Content-Type", "")
    except ssl.SSLError:
        ctx_nc = ssl._create_unverified_context()
        with urllib.request.urlopen(req, timeout=timeout, context=ctx_nc) as resp:
            return resp.status, resp.read(), resp.headers.get("Content-Type", "")


def search_pdf(data: bytes, patterns):
    reader = PdfReader(io.BytesIO(data))
    n_pages = len(reader.pages)
    hits = {}
    for p in patterns:
        hits[p] = []
    for idx, page in enumerate(reader.pages, start=1):
        try:
            txt = page.extract_text() or ""
        except Exception:
            continue
        compact = re.sub(r"\s+", " ", txt)
        for p in patterns:
            if len(hits[p]) >= 3:
                continue
            m = re.search(p, compact, flags=re.I)
            if m:
                s = max(0, m.start() - 100)
                e = min(len(compact), m.end() + 140)
                hits[p].append({"page": idx, "excerpt": compact[s:e]})
    return n_pages, hits


def search_html(data: bytes, patterns):
    txt = data.decode("utf-8", errors="ignore")
    # Strip tags simply
    clean = re.sub(r"<script.*?</script>|<style.*?</style>", " ", txt, flags=re.S | re.I)
    clean = re.sub(r"<[^>]+>", " ", clean)
    clean = re.sub(r"\s+", " ", clean)
    hits = {}
    for p in patterns:
        hits[p] = []
        for m in re.finditer(p, clean, flags=re.I):
            if len(hits[p]) >= 3:
                break
            s = max(0, m.start() - 90)
            e = min(len(clean), m.end() + 140)
            hits[p].append({"page": None, "excerpt": clean[s:e]})
    return None, hits


def main():
    results = []
    for src in SOURCES:
        entry = {
            "id": src["id"],
            "topic": src["topic"],
            "url": src["url"],
            "status": "not verified",
            "http_status": None,
            "n_pages": None,
            "hits": {},
            "note": "",
        }
        try:
            code, raw, ctype = fetch(src["url"])
            entry["http_status"] = code
            if src["kind"] == "pdf":
                if not raw[:5].startswith(b"%PDF"):
                    entry["note"] = f"Response is not PDF (Content-Type: {ctype}, len={len(raw)})"
                else:
                    n_pages, hits = search_pdf(raw, src["patterns"])
                    entry["n_pages"] = n_pages
                    entry["hits"] = hits
                    any_hit = any(len(v) > 0 for v in hits.values())
                    entry["status"] = "verified" if any_hit else "opened_no_match"
            else:
                _, hits = search_html(raw, src["patterns"])
                entry["hits"] = hits
                any_hit = any(len(v) > 0 for v in hits.values())
                entry["status"] = "verified" if any_hit else "opened_no_match"
                if src["id"] == "Coimbatore_CMP" and not hits.get(r"43,?423"):
                    entry["status"] = "not verified"
                    entry["note"] = "Scribd page did not expose table text without login/JS."
        except Exception as exc:
            entry["note"] = f"{type(exc).__name__}: {exc}"
        results.append(entry)
        print(f"[{entry['status']:15s}] {src['id']} (http={entry['http_status']}, pages={entry['n_pages']}) {entry['note']}")

    # Also verify local RESCO README citation
    resco_readme = Path(r"C:\Users\saisi\.antigravity-ide\external\RESCO\README.md")
    if resco_readme.exists():
        txt = resco_readme.read_text(encoding="utf-8", errors="ignore")
        for r in results:
            if r["id"] == "RESCO_GitHub":
                m = re.search(r"Ault.*2021.*?\n", txt, flags=re.I)
                r["local_readme_excerpt"] = m.group(0).strip() if m else txt[:400]
                if "Ault" in txt and "Sharon" in txt:
                    r["status"] = "verified"

    (OUT_DIR / "reference_verification.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    with (OUT_DIR / "reference_verification.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "topic", "url", "status", "http_status", "n_pages", "matched_excerpt", "note"])
        for r in results:
            ex_parts = []
            for p, hs in r["hits"].items():
                if hs:
                    h0 = hs[0]
                    pg = f"p.{h0['page']}" if h0["page"] else "web"
                    ex_parts.append(f"[{pg}] {h0['excerpt'][:160]}")
            w.writerow([
                r["id"], r["topic"], r["url"], r["status"],
                r["http_status"], r["n_pages"], " | ".join(ex_parts), r["note"],
            ])
    print("Wrote", OUT_DIR / "reference_verification.csv")


if __name__ == "__main__":
    main()
