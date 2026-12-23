#!/usr/bin/env python3
"""レポートと稿を、GitHub の Pull Request の Artifacts に添付する。gh コマンドを使う。

使い方: python3 attach_to_pr.py <作業ディレクトリ> <owner/repo> <PR 番号> [--with-first] [--send]
--send を付けないと、添付するものの一覧と、リポジトリが公開かどうかだけを表示する。
添付するのは report.md、各稿の最終稿、base。--with-first を付けると初稿（r0）も添付する。
名前は eval.json の labels の表示名を使う（例：library-変更前-1-r5）。同じ名前で添付済みのものは、新しい内容に更新される。
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

from common import display, drafts, load

# https://docs.github.com/rest/pulls/artifacts （パブリックプレビュー。変わることがある）
API_VERSION = "2026-03-10"


def gh(*args: str, payload: dict | None = None) -> str:
    r = subprocess.run(
        ["gh", "api", *args, "-H", f"X-GitHub-Api-Version: {API_VERSION}", *(["--input", "-"] if payload else [])],
        input=json.dumps(payload) if payload else None, capture_output=True, text=True,
    )
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip())
    return r.stdout


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workdir", type=Path)
    ap.add_argument("repo")
    ap.add_argument("number", type=int)
    ap.add_argument("--with-first", action="store_true")
    ap.add_argument("--send", action="store_true")
    args = ap.parse_args()
    work = args.workdir.resolve()
    conf = load(work)

    items = [("00-report", work / "report.md")]
    for case in conf["cases"]:
        for series, files in drafts(conf, case):
            picked = [files[0]] if args.with_first and len(files) > 1 else []
            items += [(display(conf, series) + f.removesuffix(".md").removeprefix(series), work / "out" / f) for f in [*picked, files[-1]]]
    missing = [str(p) for _, p in items if not p.is_file()]
    if missing:
        sys.exit(f"ファイルがない: {', '.join(missing)}")

    try:
        private = json.loads(gh(f"repos/{args.repo}"))["private"]
    except RuntimeError as e:
        sys.exit(f"リポジトリを読めない: {e}")
    print(f"{args.repo} #{args.number}（{'非公開' if private else '公開。添付した内容は誰でも読める'}）")

    failed = []
    for name, path in items:
        if args.send:
            try:
                gh("-X", "PUT", f"repos/{args.repo}/pulls/{args.number}/artifacts/{quote(name)}",
                   payload={"type": "generic", "body": path.read_text(encoding="utf-8")})
            except RuntimeError as e:
                failed.append(name)
                print(f"失敗  {name}: {e}")
                continue
        print(f"{'添付した' if args.send else '添付する'}  {name}")
    print(f"{len(items) - len(failed)} / {len(items)} 件" + ("" if args.send else "（まだ添付していない。--send で添付する）"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
