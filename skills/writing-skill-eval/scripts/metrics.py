#!/usr/bin/env python3
"""out/ の稿を数えて、Markdown の表と metrics.json に出す。

使い方: python3 metrics.py <作業ディレクトリ>
数えるものは eval.json の cases.<題材>.added / stale / terms と sections で決める。
字数と文の指標は、コードブロックを除いて数える。欠けている稿があれば終了コード 1 を返す。
"""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

from common import display, drafts, load

LONG_SENTENCE = 80
LONG_HEADING = 20


def pattern(term: str) -> re.Pattern:
    """「3000行」を「3,000 行」にも一致させ、「13000行」には一致させない。re: で始まる語は正規表現として使う。"""
    if term.startswith("re:"):
        return re.compile(term[3:])
    out = []
    for token in re.findall(r"\d+(?:\.\d+)?|\s+|[^\d\s]+", unicodedata.normalize("NFKC", term)):
        if token[0].isdigit():
            whole, _, frac = token.partition(".")
            digits = "".join(
                d + (",?" if (len(whole) - i - 1) % 3 == 0 and i < len(whole) - 1 else "")
                for i, d in enumerate(whole)
            )
            out.append(r"(?<![\d.,])" + digits + (rf"\.{frac}" if frac else "") + r"(?![\d]|[.,]\d)")
        elif not token.isspace():
            out.append(re.escape(token))
    return re.compile(r"\s*".join(out))


def strip_code(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


def sentences(text: str) -> list[str]:
    """見出しと表を除き、行と句点で区切る。"""
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "|")) or set(line) <= set("-*_: "):
            continue
        line = re.sub(r"^([-*]|\d+\.)\s+", "", line)
        out += [s.strip() for s in re.split(r"(?<=。)", line) if s.strip()]
    return out


def section_items(text: str, heading: str, item: str) -> int | None:
    """heading（正規表現）に一致する見出しの節にある item の種類の数。節がなければ None。"""
    lines, level, body = text.splitlines(), 0, []
    for line in lines:
        m = re.match(r"^(#+)\s+(.*)", line)
        if m and level and len(m.group(1)) <= level:
            break
        if level:
            body.append(line)
        elif m and re.search(heading, m.group(2)):
            level = len(m.group(1))
    if not level:
        return None
    return len({re.sub(r"\s", "", m.group(0)) for m in re.finditer(item, "\n".join(body), flags=re.M)})


def measure(text: str, case: dict) -> dict:
    body = strip_code(text)
    norm = unicodedata.normalize("NFKC", body)
    lengths = [len(s) for s in sentences(body)]
    heads = re.findall(r"^#{2,}\s+(.+?)\s*$", body, flags=re.M)
    stale = {}
    for term in case.get("stale", []):
        p = pattern(term)
        stale[term] = [line.strip() for line in norm.splitlines() if p.search(line)]
    return {
        "chars": len(body),
        "sentences": len(lengths),
        "avg": round(sum(lengths) / len(lengths), 1) if lengths else 0,
        "long_sentences": sum(n > LONG_SENTENCE for n in lengths),
        "headings": len(heads),
        "long_headings": sum(len(h) > LONG_HEADING for h in heads),
        "punct_headings": sum(bool(re.search(r"[。、：:？?]", h)) for h in heads),
        "bold": len(re.findall(r"\*\*[^*\n]+\*\*", body)),
        "nao": len(re.findall(r"(?:^|。)[\s\-*]*なお", body, flags=re.M)),
        "xref": len(re.findall(r"前述|後述", body)),
        "added": {t: len(pattern(t).findall(norm)) for t in case.get("added", [])},
        "terms": {t: len(pattern(t).findall(norm)) for t in case.get("terms", [])},
        "stale": stale,
    }


def table(header: list[str], rows: list[list]) -> str:
    fmt = lambda cells: "| " + " | ".join("なし" if c is None else str(c) for c in cells) + " |"
    return "\n".join([fmt(header), fmt(["---"] * len(header)), *map(fmt, rows)])


def main() -> int:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    work = Path(sys.argv[1]).resolve()
    conf = load(work)
    result, missing = {}, []

    for name, case in conf["cases"].items():
        print(f"## {name}\n")
        final, trend = {}, {}
        for series, files in drafts(conf, name):
            texts = {}
            for f in files:
                path = work / "out" / f
                if path.is_file() and path.read_text(encoding="utf-8").strip():
                    texts[f] = path.read_text(encoding="utf-8")
                else:
                    missing.append(f)
            trend[series] = {
                label: [section_items(strip_code(texts[f]), s["heading"], s["item"]) if f in texts else "欠け" for f in files]
                for label, s in conf["sections"].items()
            }
            if files[-1] not in texts:
                continue
            m = measure(texts[files[-1]], case)
            m["first_chars"] = m["growth"] = None
            if len(files) > 1 and files[0] in texts:
                m["first_chars"] = len(strip_code(texts[files[0]]))
                m["growth"] = round(m["chars"] / m["first_chars"], 2)
            final[series] = m

        print("### 最終稿の字数と文\n")
        print(table(
            ["稿", "初稿の字数", "最終稿の字数", "増え方（倍）", "文の数", "平均の文長", f"{LONG_SENTENCE} 字超の文",
             "見出し", f"{LONG_HEADING} 字超の見出し", "句読点・コロン・疑問符入りの見出し", "太字", "「なお」", "前述・後述"],
            [[display(conf, s), m["first_chars"], m["chars"], m["growth"], m["sentences"], m["avg"], m["long_sentences"], m["headings"],
              m["long_headings"], m["punct_headings"], m["bold"], m["nao"], m["xref"]] for s, m in final.items()],
        ))
        for key, title in (("added", "更新で入った数字・事実の出現回数"), ("terms", "語の出現回数")):
            terms = case.get(key, [])
            if terms:
                head = ["稿", *terms] + (["合計", "0 回の項目"] if key == "added" else [])
                rows = []
                for s, m in final.items():
                    counts = list(m[key].values())
                    rows.append([display(conf, s), *counts] + ([sum(counts), sum(c == 0 for c in counts)] if key == "added" else []))
                print(f"\n### {title}\n")
                print(table(head, rows))
        if case.get("stale"):
            print("\n### 訂正前の値が残っている行\n")
            hits = [f"- {display(conf, s)}「{t}」: {line}" for s, m in final.items() for t, ls in m["stale"].items() for line in ls]
            print("\n".join(hits) or "該当なし")
        for label in conf["sections"]:
            print(f"\n### {label}の数（左から r0、r1、…）\n")
            print(table(["稿", "数"], [[display(conf, s), " → ".join("節なし" if c is None else str(c) for c in t[label])] for s, t in trend.items()]))
        print()
        result[name] = {"final": final, "sections": trend}

    (work / "metrics.json").write_text(json.dumps({"labels": conf["labels"], "cases": result}, ensure_ascii=False, indent=2), encoding="utf-8")
    if missing:
        print(f"欠けている稿 {len(missing)} 本: {', '.join(missing)}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
