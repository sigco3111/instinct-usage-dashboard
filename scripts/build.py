#!/usr/bin/env python3
"""data/*.json + src/index.template.html -> dist/index.html (+ dist/i2/index.html)

Builds one fully static page per Instinct from the same template:
  dist/index.html          <- i1  (data/usage.json + data/collaboration.json)
  dist/i2/index.html  <- i2 = COMPANY Instinct (data/usage_i2.json, no collaboration data)
Each page gets a small switch bar linking to the other one. The template itself
is not modified; the per-instinct differences are string replacements done here.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "src" / "index.template.html"
OUT_DIR = ROOT / "dist"

# key, data file, output subdir, label, page title
INSTINCTS = [
    {"key": "i1", "file": "usage.json", "sub": "", "label": "i1 (개인)", "title": "Instinct 사용량 대시보드"},
    {"key": "i2", "file": "usage_i2.json", "sub": "i2", "label": "i2 (COMPANY)", "title": "Instinct 사용량 대시보드 · i2"},
]

SWITCH_CSS = (
    "<style>.isw{display:flex;gap:8px;margin:0 0 22px;flex-wrap:wrap}"
    ".isw a{padding:7px 16px;border-radius:999px;border:1px solid #e4e9f3;background:#ffffff;color:#68738a;"
    "text-decoration:none;font-size:13px}"
    ".isw a.on{background:#4a7dff;border-color:#4a7dff;color:#fff;font-weight:600}</style>"
)


def switch_bar(current: dict) -> str:
    links = []
    for inst in INSTINCTS:
        href = ("./" if not current["sub"] else "../") + (inst["sub"] + "/" if inst["sub"] else "")
        cls = ' class="on" aria-current="page"' if inst is current else ""
        links.append(f'<a href="{href}"{cls}>{inst["label"]}</a>')
    return SWITCH_CSS + '<nav class="isw" aria-label="Instinct 선택">' + "".join(links) + "</nav>"


def main() -> None:
    template = TEMPLATE.read_text(encoding="utf-8")
    for ph in ("__USAGE_DATA__", "__COLLABORATION_DATA__"):
        if ph not in template:
            raise SystemExit(f"template placeholder {ph} not found")
    collab_path = ROOT / "data" / "collaboration.json"
    collab_i1 = json.loads(collab_path.read_text(encoding="utf-8")) if collab_path.exists() else {}

    for inst in INSTINCTS:
        data_path = ROOT / "data" / inst["file"]
        payload = json.loads(data_path.read_text(encoding="utf-8"))
        if inst["key"] == "i2":
            if set(payload) != {"days"} or any(set(d) != {"date", "total_percent"} for d in payload["days"]):
                raise SystemExit("COMPANY data must contain only daily dates and totals")
            out = OUT_DIR / "i2"
            out.mkdir(parents=True, exist_ok=True)
            source = (ROOT / "src" / "company.template.html").read_text(encoding="utf-8")
            text = json.dumps(payload, ensure_ascii=True).replace("<", "\\u003c")
            (out / "index.html").write_text(source.replace("__COMPANY_DATA__", text), encoding="utf-8")
            continue
        collab = collab_i1 if inst["key"] == "i1" else {}
        html = template
        # per-instinct title / heading / switch bar
        html = html.replace("<title>Instinct 사용량 대시보드</title>", f"<title>{inst['title']}</title>")
        html = html.replace(
            "<header>\n    <h1>Instinct 사용량 대시보드</h1>",
            switch_bar(inst) + f"\n  <header>\n    <h1>{inst['title']}</h1>",
        )
        html = html.replace("data/usage.json", "data/" + inst["file"])
        html = html.replace("__USAGE_DATA__", json.dumps(payload, ensure_ascii=False))
        html = html.replace("__COLLABORATION_DATA__", json.dumps(collab, ensure_ascii=False))
        out = OUT_DIR / inst["sub"] if inst["sub"] else OUT_DIR
        out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(html, encoding="utf-8")
        print(f"built {out.relative_to(ROOT)}/index.html [{inst['key']}] with {len(payload.get('days', []))} day record(s)")


if __name__ == "__main__":
    main()
