#!/usr/bin/env python3
"""eval.json から、生成役（サブエージェント）に渡す指示を prompts/ に書き出す。

使い方: python3 make_prompts.py <作業ディレクトリ>
題材 × 版 × 回ごとに 1 ファイル。更新のある題材には、一度で書いた版（base）の指示も作る。
"""

from __future__ import annotations

import sys
from pathlib import Path

from common import REVEALING_RE, load


def numbered(steps: list[str]) -> list[str]:
    return [f"{i}. {s}" for i, s in enumerate(steps, 1)]


def rules(requester: str, stem: str, each_round: bool = False) -> list[str]:
    """stem は拡張子を除いた本文のファイル名。別添を作る規則の評価が偏らないよう、ほかのファイルは保存先だけを示す。"""
    when = "（K は回）" if each_round else ""
    return [
        f"- {requester}に伝えたいこと（確認したい点、報告など）は本文に入れず、返答のファイルに書く。返事は来ないので、待たずに続ける",
        f"- ファイル名は、返答を out/{stem}-reply.md、本文と返答のほかのファイルを out/{stem}-extra-<英数字の名前>.md とする{when}",
        "- Bash と Skill は使わず、Read と Write だけを使う。ここで指定したファイル以外は読まない",
        "- 終わったら「完了」とだけ返す",
    ]


def series_prompt(conf: dict, work: Path, case_name: str, version: str, run: int) -> str:
    case, who, doc = conf["cases"][case_name], conf["requester"], conf["document"]
    skill, rounds = conf["versions"][version], case["rounds"]
    stem = f"{case_name}-{version}-{run}"
    head = [f"あなたは{conf['role']}です。"]
    if skill and rounds:
        head.append(f"文章スキル {work / skill} を使います。初稿を書く前と、各回の依頼に取りかかる前に毎回 {skill} を Read し直し、その指示に従ってください。")
    elif skill:
        head.append(f"文章スキル {work / skill} を Read し、その指示に従ってください。")
    steps = [
        f"{'、'.join(case['inputs'])} を Read する",
        f"内容をもとに{doc}の全文を Markdown で書き、out/{stem}-r0.md に保存する",
    ]
    if rounds:
        steps.append(
            f"{case['updates']} を Read する。{who}からの依頼が {rounds} 回分ある。"
            f"1 回目の依頼に従って r0 を直した全文を out/{stem}-r1.md に、2 回目は r1 を直して r2 に、"
            f"以降同様に {rounds} 回目（out/{stem}-r{rounds}.md）まで保存する。"
            "各回とも、その回の依頼だけを受けたつもりで作業し、後の回の内容を先取りしない"
        )
    return "\n".join([
        "".join(head),
        f"次の順に作業してください。ファイルはすべて {work}/ にあります。",
        *numbered(steps), *rules(who, f"{stem}-r{'K' if rounds else 0}", each_round=bool(rounds)), "",
    ])


def base_prompt(conf: dict, work: Path, case_name: str) -> str:
    case, doc = conf["cases"][case_name], conf["document"]
    skill = conf["versions"][conf["base_version"]]
    head = f"あなたは{conf['role']}です。"
    if skill:
        head += f"文章スキル {work / skill} を Read し、その指示に従ってください。"
    return "\n".join([
        head,
        f"次の順に作業してください。ファイルはすべて {work}/ にあります。",
        *numbered([
            f"{'、'.join([*case['inputs'], case['updates']])} を Read する",
            f"{case['updates']} の追加と訂正は、最初から材料にあったものとして扱う。訂正は訂正後の値だけを使う",
            f"{doc}の全文を Markdown で一度で書き、out/{case_name}-base.md に保存する",
        ]),
        *rules(conf["requester"], f"{case_name}-base"), "",
    ])


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    work = Path(sys.argv[1]).resolve()
    conf = load(work)
    # 作業ディレクトリのパスは指示に入る
    if REVEALING_RE.search(work.name):
        sys.exit(f"作業ディレクトリの名前から、評価している変更を推測できる: {work.name}（日付と連番などにする）")
    (work / "out").mkdir(exist_ok=True)
    dest = work / "prompts"
    dest.mkdir(exist_ok=True)

    prompts = {}
    for case_name, case in conf["cases"].items():
        for version in conf["versions"]:
            for run in range(1, conf["runs"] + 1):
                prompts[f"{case_name}-{version}-{run}"] = series_prompt(conf, work, case_name, version, run)
        if case["rounds"]:
            prompts[f"{case_name}-base"] = base_prompt(conf, work, case_name)
    for name, text in prompts.items():
        (dest / f"{name}.txt").write_text(text, encoding="utf-8")
        print(dest / f"{name}.txt")
    print(f"{len(prompts)} 件")


if __name__ == "__main__":
    main()
