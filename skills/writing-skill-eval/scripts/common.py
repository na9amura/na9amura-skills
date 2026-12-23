"""eval.json の読み込みと、稿のファイル名の規則。make_prompts.py と metrics.py が使う。"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[A-Za-z0-9_]+$")


def fail(message: str) -> None:
    sys.exit(f"eval.json: {message}")


def load(workdir: Path) -> dict:
    path = workdir / "eval.json"
    if not path.is_file():
        sys.exit(f"{path} がない")
    try:
        conf = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        fail(f"JSON が不正: {e}")

    for key in ("role", "requester", "document", "versions", "cases"):
        if not conf.get(key):
            fail(f"{key} がない")
    conf.setdefault("runs", 2)
    conf.setdefault("sections", {})

    # ファイル名を「題材-版-回-段階」で区切るので、名前にハイフンを使わせない
    for name in [*conf["versions"], *conf["cases"]]:
        if not NAME_RE.match(name):
            fail(f"題材と版の名前は英数字とアンダースコアだけにする: {name}")
    if "base" in conf["versions"]:
        fail("版の名前に base は使えない（一度で書いた版の名前）")

    missing = [f for f in conf["versions"].values() if f and not (workdir / f).is_file()]
    for name, case in conf["cases"].items():
        if not case.get("inputs"):
            fail(f"cases.{name}.inputs がない")
        case.setdefault("rounds", 0)
        if bool(case.get("updates")) != bool(case["rounds"]):
            fail(f"cases.{name}: updates と rounds は両方書くか、両方省く")
        files = case["inputs"] + ([case["updates"]] if case.get("updates") else [])
        missing += [f for f in files if not (workdir / f).is_file()]
    if missing:
        fail(f"ファイルがない: {', '.join(missing)}")

    has_updates = any(c["rounds"] for c in conf["cases"].values())
    if has_updates and conf.get("base_version") not in conf["versions"]:
        fail("更新のある題材には base_version（一度で書いた版に使う版の名前）が要る")
    return conf


def drafts(conf: dict, case: str) -> list[tuple[str, list[str]]]:
    """(稿の系列名, 段階ごとのファイル名) を返す。段階は r0 が初稿。"""
    rounds = conf["cases"][case]["rounds"]
    series = [
        (f"{case}-{v}-{n}", [f"{case}-{v}-{n}-r{k}.md" for k in range(rounds + 1)])
        for v in conf["versions"]
        for n in range(1, conf["runs"] + 1)
    ]
    if rounds:
        series.append((f"{case}-base", [f"{case}-base.md"]))
    return series
