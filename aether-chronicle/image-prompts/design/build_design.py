#!/usr/bin/env python3
"""캐릭터 디자인 후보 작업 목록 만들기 (22인 × 20장).

입력: ../batch1/prompts.json 의 cast (얼굴·머리·체형 base + 평상 의상)
출력: design_jobs.json · design_jobs.csv · 디자인_후보_목록.md

디자인 후보는 '같은 설정 문구 + 다른 seed' 20장이다. 프롬프트를 고정하고 seed만 바꿔야
후보끼리 공정하게 비교되고, 고른 한 장의 seed로 그대로 다시 뽑을 수 있다.
품질 태그와 공통 부정은 넣지 않는다 — 실행 시 사용자의 워크플로에 이미 있는 것을 쓴다.
"""
import csv, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "batch1" / "prompts.json"
PER_CHAR = 20
SEED_BASE = 1208000000  # 2^31 미만으로 둔다. 인물 i, 후보 k → SEED_BASE + i*100 + k

# 디자인 컷: 흰 배경 전신 정면. 기준 시트·참조 이미지로 바로 쓸 수 있게 단순하게.
SHOT = ("solo, full body, standing, looking at viewer, arms at sides, closed mouth, "
        "white background, even lighting")  # simple background는 PC 문장 검사 금지어
SHOT_NEG = ("multiple views, reference sheet, turnaround, character sheet, text, "
            "cropped legs, out of frame, dynamic pose, action, weapon swing, effects, "
            "scenery, detailed background, 2girls, 2boys, multiple girls, multiple boys")
WEIGHT_RE = re.compile(r"\(([^():]+):[0-9.]+\)")

# 12/08 PC 시험 22장(V1) 판정에 따른 인물별 손질. replace: 같은 자리에서 바꿈, add: 끝에 더함.
FIXES = {
    # 문서가 요구하는 것(땋아 올린 금발·푸른 리본·녹색 눈·푸른 예복·은빛 흉갑)은 남기고,
    # 원작 기사왕과 겹치는 부차 요소(프렌치 브레이드·옆머리·쓸어 넘긴 앞머리·작은 체구)를 바꾼다.
    "아서": dict(replace={"braided bun": "crown braid", "french braid": "braided updo", "sidelocks": "",
                          "swept bangs": "parted bangs", "blue coat": "navy blue coat"},
                 add_pos=["tall female", "sharp eyes"],
                 add_neg=["french braid", "long sidelocks", "short stature", "round face", "childish face"]),
    # 제복의 남색·시안이 배경으로 번져 파란 배경이 나왔다.
    "타츠야": dict(add_neg=["blue background", "gradient background", "dark background"]),
    # 설계 메모: 초록 빛은 제리에·우르키오라 몫. 슈트 줄의 청록이 초록 쪽으로 읽혀 은색으로 바꾼다.
    "랜슬롯": dict(replace={"teal lines": "silver lines"}, add_neg=["green", "green trim", "teal"]),
}


def apply_fix(name, pos, neg):
    f = FIXES.get(name)
    if not f:
        return pos, neg
    rep = {norm(k): v for k, v in f.get("replace", {}).items()}
    pt = [rep.get(norm(t), t) for t in tags(pos)]
    pt = [t for t in pt if t]  # 빈 글로 바꾼 태그는 뺀다
    # 더하는 외모 태그는 끝이 아니라 adult / mature 태그 바로 뒤에 둔다(앞쪽 태그가 더 세게 먹는다).
    anchor = max([i for i, t in enumerate(pt) if norm(t) in ("adult", "mature female", "mature male")], default=0)
    pt[anchor + 1:anchor + 1] = f.get("add_pos", [])
    return join(", ".join(pt)), join(neg, ", ".join(f.get("add_neg", [])))


def tags(s):
    return [t.strip() for t in (s or "").split(",") if t.strip()]


def norm(t):
    return t.strip().lower().replace("_", " ")


def unweight(s):
    # 모델마다 가중치 문법 처리가 달라서(Anima 계열 포함) 디자인 컷은 맨 태그로만 쓴다.
    return WEIGHT_RE.sub(r"\1", s or "")


def join(*parts, drop=()):
    seen, out = set(norm(x) for x in drop), []
    for p in parts:
        for t in tags(unweight(p)):
            k = norm(t)
            if k in seen:
                continue
            seen.add(k)
            out.append(t)
    return ", ".join(out)


def main():
    data = json.loads(SRC.read_text(encoding="utf-8"))
    cast = [c for c in data["cast"] if c["name"] != "전장"]
    jobs, chars = [], []
    for ci, c in enumerate(cast):
        outfit = next((o for o in c["outfits"] if o["key"] == "평상"), c["outfits"][0])
        char_neg = tags(unweight(c["char_negative"]))
        # 인물 부정에 걸린 태그(예: 아글라이아의 looking at viewer)는 디자인 컷에서도 뺀다.
        pos = join(c["gender_tag"], c["base"], outfit["tags"], SHOT, drop=char_neg)
        neg = join(c["char_negative"], SHOT_NEG)
        pos, neg = apply_fix(c["name"], pos, neg)
        chars.append(dict(index=ci + 1, name=c["name"], faction=c["faction"], outfit=outfit["key"],
                          design_note=c["design_note"], positive=pos, negative=neg))
        for k in range(1, PER_CHAR + 1):
            jobs.append(dict(job_id=f"D{ci + 1:02d}-{k:02d}", name=c["name"], faction=c["faction"], cand=k,
                             seed=SEED_BASE + (ci + 1) * 100 + k,
                             prefix=f"{c['name']}/{c['name']}_디자인_{k:02d}",
                             positive=pos, negative=neg))
    bundle = dict(about="에테르 크로니클 캐릭터 디자인 후보 — 인물당 20장, 같은 문구에 seed만 다름",
                  per_char=PER_CHAR, shot=SHOT, shot_negative=SHOT_NEG, characters=chars, jobs=jobs)
    (HERE / "design_jobs.json").write_text(json.dumps(bundle, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(HERE / "design_jobs.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["job_id", "name", "cand", "seed", "prefix", "positive", "negative"])
        for j in jobs:
            w.writerow([j["job_id"], j["name"], j["cand"], j["seed"], j["prefix"], j["positive"], j["negative"]])
    md = ["# 캐릭터 디자인 후보 — 22인 × 20장", "",
          f"- 총 {len(jobs)}장. 인물마다 같은 문구에 seed만 바꾼 20장이다. 마음에 드는 번호를 고르면 그 seed가 기준 디자인이 된다.",
          "- 구도: 흰 배경 · 전신 · 정면 · 평상복. 고른 그림은 이후 표정·전투 컷의 참조 이미지로 쓴다.",
          "- 품질 태그와 공통 부정은 여기에 없다. 실행기가 작가 워크플로에 이미 적힌 것을 그대로 살리고 그 뒤에 붙인다.",
          f"- 공통 구도 태그: `{SHOT}`", f"- 공통 구도 부정: `{SHOT_NEG}`", ""]
    for c in chars:
        first = SEED_BASE + c["index"] * 100 + 1
        md += [f"## {c['index']:02d}. {c['name']} — {c['faction']} · 의상 {c['outfit']}", "",
               f"> {c['design_note']}", "",
               f"seed {first} ~ {first + PER_CHAR - 1} · 파일 `{c['name']}/{c['name']}_디자인_01` ~ `_{PER_CHAR:02d}`", "",
               "```", c["positive"], "```",
               "<details><summary>부정</summary>", "", "```", c["negative"], "```", "</details>", ""]
    (HERE / "디자인_후보_목록.md").write_text("\n".join(md), encoding="utf-8")
    print(f"인물 {len(chars)} · 작업 {len(jobs)}장")


if __name__ == "__main__":
    sys.exit(main())
