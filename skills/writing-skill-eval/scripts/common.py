"""eval.json の読み込みと、稿のファイル名の規則。make_prompts.py と metrics.py が使う。"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[A-Za-z0-9_]+$")
LABEL_RE = re.compile(r"^\w+$")
# 生成役の指示に入ると、どの版かを推測できる語
REVEALING_RE = re.compile(r"(?i)(?<![a-z])(before|after|old|new|main|fix|base|pr[-_#]?\d+)(?![a-z])|変更|修正|前|後")
BASE_LABEL = "一度で書いた版"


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

    for key in ("role", "requester", "document", "runs", "versions", "labels", "cases"):
        if not conf.get(key):
            fail(f"{key} がない")
    conf.setdefault("sections", {})

    # ファイル名を「題材-版-回-段階」で区切るので、名前にハイフンを使わせない
    for name in [*conf["versions"], *conf["cases"]]:
        if not NAME_RE.match(name):
            fail(f"題材と版の名前は英数字とアンダースコアだけにする: {name}")
    for version, file in conf["versions"].items():
        for name in filter(None, (version, file)):
            if REVEALING_RE.search(name):
                fail(f"どの版かを推測できる名前は使えない: {name}（p、q のような名前にし、意味は labels に書く）")
    labels = conf["labels"]
    if set(labels) != set(conf["versions"]) or len(set(labels.values())) != len(labels):
        fail("labels には、versions と同じ名前ごとに、重ならない表示名を書く")
    for label in labels.values():
        if not LABEL_RE.match(label) or label == BASE_LABEL:
            fail(f"表示名は文字、数字、アンダースコアだけにし、「{BASE_LABEL}」は使わない: {label}")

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


def display(conf: dict, series: str) -> str:
    """稿の系列名を、表示名を使った名前にする（library-p-1 → library-変更前-1）。"""
    if series.endswith("-base"):
        return f"{series.removesuffix('-base')}-{BASE_LABEL}"
    case, version, run = series.split("-")
    return f"{case}-{conf['labels'][version]}-{run}"
