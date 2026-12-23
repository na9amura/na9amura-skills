#!/usr/bin/env python3
"""out/ の稿の一覧を outputs.md に書き出す。レポートと一緒にユーザーに渡す。

使い方: python3 list_outputs.py <作業ディレクトリ> [--absolute]
リンクは outputs.md からの相対パス。--absolute を付けると絶対パスにする。
eval.json にない名前のファイル（別ファイルなど）は「その他」に並べる。欠けている稿があれば終了コード 1 を返す。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from common import display, drafts, load


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("workdir", type=Path)
    ap.add_argument("--absolute", action="store_true")
    args = ap.parse_args()
    work = args.workdir.resolve()
    conf = load(work)
    out = work / "out"
    prefix = f"{out}/" if args.absolute else "out/"
    seen, missing = set(), []

    def link(label: str, name: str, required: bool = True) -> str:
        if not (out / name).is_file():
            if required:
                missing.append(name)
                return "欠け"
            return ""
        seen.add(name)
        return f"[{label}]({prefix}{name})"

    lines = ["# 生成した稿の一覧", "",
             "r0 は初稿、r1 以降は各回の依頼を反映した稿。「一度で書いた版」（ファイル名では base）は、すべての依頼を最初から渡して書いた稿。返答は、生成役が依頼者に伝えた確認事項。", ""]
    lines += [f"- {conf['labels'][v]}：{f or 'スキルなし'}（ファイル名では {v}）" for v, f in conf["versions"].items()]
    for name in conf["cases"]:
        rounds = conf["cases"][name]["rounds"]
        lines += ["", f"## {name}", "",
                  "| 稿 | 最終稿 | 途中の稿 | 返答 |", "| --- | --- | --- | --- |"]
        for series, files in drafts(conf, name):
            label = "base" if series.endswith("-base") else f"r{rounds}"
            replies = [
                link(f"r{k}" if len(files) > 1 else label, f.replace(".md", "-reply.md"), required=False)
                for k, f in enumerate(files)
            ]
            lines.append("| {} | {} | {} | {} |".format(
                display(conf, series), link(label, files[-1]),
                " ".join(link(f"r{k}", f) for k, f in enumerate(files[:-1])) or "なし",
                " ".join(filter(None, replies)) or "なし",
            ))
    others = sorted(p.name for p in out.glob("*") if p.is_file() and p.name not in seen)
    if others:
        lines += ["", "## その他", "", *(f"- {link(n, n)}" for n in others)]
    (work / "outputs.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{work / 'outputs.md'}（稿と返答 {len(seen)} 件）")
    if missing:
        print(f"欠けている稿 {len(missing)} 本: {', '.join(missing)}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
