#!/usr/bin/env python3
"""남녀역전판(버전 2) 산출물 만들기.

입력: 설계_원본.json (인물별 설계·검수·대조를 거친 결과), ../design_jobs.json (버전 1 디자인 글)
출력: cast_v2.json · v9_prompts.json · 역전판_설계.md · 이름_호칭_변환표.md

부정은 긍정 유도 우선 원칙(스킬 image-prompt-positive-first)에 따라 둘로 나눈다.
negative는 처음부터 넣는 부정이고 비워 둔다. negative_reserve는 그림이 어긋났을 때 하나씩 꺼내 쓰는 예비다.
끝에 규칙 검사를 돌리고 어긋난 곳을 화면에 적는다. 어긋난 곳이 있으면 종료 코드 1.
"""
import json, re, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "설계_원본.json"
V1 = HERE.parent / "design_jobs.json"

SHOT = "solo, full body, standing, looking at viewer, arms at sides, closed mouth, white background"
SHOT_BLIND = SHOT.replace("looking at viewer", "facing viewer")  # 아글라이아: 앞을 보지 못한다
BLIND = {"아글라이아"}
# 원작과 다르게 하려는 이유로만 들어간 부정 낱말은 뺀다(스킬 my-scale-risk, 버전 1과 같은 처리).
SOURCE_ONLY_NEG = {"아서": {"ahoge"}}
# 대조가 끝난 뒤 손으로 고친 곳. (칸, 옛 글, 새 글) — 옛 글이 없으면 멈춘다.
# 렌: 붉은 재킷에 주름치마와 긴 양말은 교복으로 읽힐 수 있다(성인 외형은 크랙 틀).
#     부정으로 막지 않고 긍정에서 바지로 바꿨다. 버전 1과 같은 붉은 재킷·검은 바지 윤곽이 된다.
PATCHES = {
    "렌": [
        ("outfit", "black pleated skirt, black thighhighs, black knee boots", "black military pants, black knee boots"),
        ("v9_v2", "black pleated skirt, black thighhighs, black knee boots", "black military pants, black knee boots"),
        ("v9_v2", "over a black pleated skirt, black thighhighs and black knee boots", "over black military pants tucked into black knee boots"),
        ("concept_ko", "아래는 검은 주름치마와 검은 긴 양말, 무릎 군화를 신는다", "아래는 검은 군복 바지와 무릎 군화를 신는다"),
        ("appearance_ko", "붉은 제복(검은 주름치마와 긴 양말)", "붉은 제복(검은 군복 바지와 무릎 군화)"),
        ("change", "하의: 검은 바지 → 검은 주름치마, 검은 긴 양말, 무릎 군화.",
         "하의: 검은 군복 바지와 무릎 군화. 버전 1의 검은 바지를 그대로 이었다. 처음 설계는 주름치마와 긴 양말이었는데 붉은 재킷과 만나면 교복으로 읽힐 수 있어 바지로 바꿨다."),
    ],
}

CHILD = {"petite", "loli", "shota", "child", "young", "teen", "teenage", "boy", "girl", "kid", "childish", "flat chest"}
EXPOSE = {"nude", "underwear", "nipples", "bikini", "panties", "topless", "lingerie", "swimsuit"}
BANNED = {"simple background", "masterpiece", "best quality"}
ANIMAL = re.compile(r"\b(feline|wolf|fox|cat|canine|lion|tiger)\b")
FACE_HAND = re.compile(r"\b(chin|cheek|cheeks|lips|mouth|finger|fingers)\b")


def tags(s):
    return [t.strip() for t in (s or "").split(",") if t.strip()]


def norm(s):
    return ", ".join(t.lower() for t in tags(s))


def v1_reserve(name, neg, pos):
    """버전 1 부정에서 공통 구도 부정을 떼고 인물 부정만 예비로 남긴다."""
    shot_neg = {t.lower() for t in tags(json.loads(V1.read_text(encoding="utf-8"))["shot_negative"])}
    have = {t.lower() for t in tags(pos)}
    return ", ".join(t for t in tags(neg) if t.lower() not in shot_neg and t.lower() not in have)


def split_v9(p):
    """V9 한 줄 글을 (태그 부분, 문장 목록)으로 나눈다."""
    if " . " not in p:
        return p, []
    head, tail = p.split(" . ", 1)
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", tail.strip()) if x.strip()]
    return head.strip(), sents


def main():
    src = json.loads(SRC.read_text(encoding="utf-8"))
    v1 = {c["name"]: c for c in json.loads(V1.read_text(encoding="utf-8"))["characters"]}
    designs = sorted(src["designs"], key=lambda d: d["nn"])
    for d in designs:
        for field, old, new in PATCHES.get(d["name"], []):
            if isinstance(d[field], list):  # 목록 칸은 옛 글로 시작하는 항목을 통째로 바꾼다
                hit = [i for i, x in enumerate(d[field]) if x.startswith(old)]
                if not hit:
                    sys.exit(f"손질할 글이 없음: {d['name']} {field}: {old}")
                d[field][hit[0]] = new
                continue
            if old not in d[field]:
                sys.exit(f"손질할 글이 없음: {d['name']} {field}: {old}")
            d[field] = d[field].replace(old, new)
    errs, warns = [], []

    def err(d, msg):
        errs.append(f"{d['nn']} {d['name']}: {msg}")

    def warn(d, msg):
        warns.append(f"{d['nn']} {d['name']}: {msg}")

    chars, v9v1, v9v2 = [], [], []
    for d in designs:
        name, g = d["name"], d["gender_tag"]
        drop = SOURCE_ONLY_NEG.get(name, set())
        neg = ", ".join(t for t in tags(d["char_negative"]) if t.lower() not in drop)
        base, outfit = ", ".join(tags(d["base"])), ", ".join(tags(d["outfit"]))
        shot = SHOT_BLIND if name in BLIND else SHOT
        bt, ot, nt = tags(base), tags(outfit), tags(neg)
        pos = [g] + bt + ot

        # ── 태그 규칙 검사
        if bt[:1] != ["adult"]:
            err(d, f"base가 adult로 시작하지 않음: {bt[:2]}")
        want_mature = "mature female" if g == "1girl" else "mature male"
        if want_mature not in bt:
            err(d, f"base에 {want_mature} 없음")
        if g == "1boy" and "male focus" not in bt:
            err(d, "남성판 base에 male focus 없음")
        if not 12 <= len(bt) <= 24:
            warn(d, f"base 태그 {len(bt)}개(12~24)")
        if not 8 <= len(ot) <= 14:
            warn(d, f"outfit 태그 {len(ot)}개(8~14)")
        if not 8 <= len(nt) <= 16:
            warn(d, f"부정 태그 {len(nt)}개(8~16)")
        low = [t.lower() for t in pos]
        for t, k in Counter(low).items():
            if k > 1:
                err(d, f"긍정에 같은 태그 두 번: {t}")
        both = set(low) & {t.lower() for t in nt}
        if both:
            err(d, f"긍정과 부정에 같은 태그: {sorted(both)}")
        for t in low:
            if t in CHILD or t in EXPOSE or t in BANNED:
                err(d, f"금지 낱말(긍정): {t}")
            if "_" in t or "(" in t or ")" in t or ":" in t:
                err(d, f"밑줄·괄호·가중치: {t}")
            if ANIMAL.search(t):
                err(d, f"짐승 낱말: {t}")
        opp = {"1boy", "male"} if g == "1girl" else {"1girl", "female"}
        if not opp & {t.lower() for t in nt}:
            err(d, "부정에 반대 성별 표지 없음")

        # ── 다른 방향(alt): 주 디자인의 부정에서 alt 긍정과 부딪히는 낱말을 뺀다
        ab, ao = tags(d["alt"]["base"]), tags(d["alt"]["outfit"])
        alt_low = {t.lower() for t in [g] + ab + ao}
        alt_neg = ", ".join(t for t in nt if t.lower() not in alt_low)
        if ab[:1] != ["adult"] or want_mature not in ab:
            err(d, "alt.base에 adult 또는 mature 표지 없음")
        for t in alt_low:
            if t in CHILD or t in EXPOSE or t in BANNED or ANIMAL.search(t):
                err(d, f"alt 금지 낱말: {t}")
        if norm(", ".join(ab + ao)) == norm(", ".join(bt + ot)):
            err(d, "alt가 주 디자인과 같음")

        # ── V9 글 검사
        for key, expect_head, who in (
            ("v9_v2", norm(f"safe, {g}, {base}, {outfit}, {shot}"), "woman" if g == "1girl" else "man"),
            ("v9_v1", norm("safe, " + v1[name]["positive"]), "man" if g == "1girl" else "woman"),
        ):
            head, sents = split_v9(d[key])
            if norm(head) != expect_head:
                a, b = tags(norm(head)), tags(expect_head)
                err(d, f"{key} 태그 부분이 기대와 다름 · 글에만: {[t for t in a if t not in b]} · 기대에만: {[t for t in b if t not in a]}"
                    + ("" if sorted(a) != sorted(b) else " · (순서만 다름)"))
            if len(sents) != 2:
                err(d, f"{key} 문장이 {len(sents)}개(2개여야 함)")
            words = sum(len(s.split()) for s in sents)
            if not 50 <= words <= 95:
                warn(d, f"{key} 문장 {words}단어(50~95)")
            if sents and not sents[0].startswith(f"An adult {who}"):
                err(d, f"{key} 첫 문장이 'An adult {who}'로 시작하지 않음: {sents[0][:40]}")
            body = " ".join(sents)
            # 얼굴 생김새를 말하는 구절(다문 입, 붉은 입술, 팬 뺨)은 손 자리가 아니므로 지우고 본다
            hands = re.sub(r"closed[- ]mouth|mouth closed|closed mouth|red lips|sunken cheeks", "", body)
            m = FACE_HAND.search(hands)
            if m:
                warn(d, f"{key} 문장에 손·얼굴 근처 낱말: {m.group(1)}")
            if re.search(r"[가-힣]", d[key]):
                err(d, f"{key}에 한글")
            if name in BLIND and "looking at viewer" in d[key] and key == "v9_v2":
                err(d, f"{key}에 looking at viewer")

        v2_head = f"safe, {g}, {base}, {outfit}, {shot}"
        v2_sents = split_v9(d["v9_v2"])[1]
        v1_sents = split_v9(d["v9_v1"])[1]
        prefix = f"{g}, adult, {want_mature}" + (", male focus" if g == "1boy" else "")
        chars.append(dict(
            index=int(d["nn"]), name=name, swap_name=d["swap_name"], swap_title=d["swap_title"], faction=d["faction"],
            gender_prefix=prefix, concept_ko=d["concept_ko"], appearance_ko=d["appearance_ko"],
            keep=d["keep"], change=d["change"], story_notes_ko=d["story_notes_ko"],
            base=base, outfit=outfit, negative="", negative_reserve=neg,
            designs=[
                dict(slot="C1", label_ko="원안 성별 바꿈(클라우드 설계)", concept_ko=d["concept_ko"],
                     tags=f"{g}, {base}, {outfit}", sentence=" ".join(v2_sents), negative="", negative_reserve=neg),
                dict(slot="C2", label_ko="다른 방향(클라우드 설계)", concept_ko=d["alt"]["concept_ko"],
                     tags=f"{g}, {', '.join(ab)}, {', '.join(ao)}", sentence="", negative="", negative_reserve=alt_neg),
            ]))
        v9v2.append(dict(index=int(d["nn"]), name=name, swap_name=d["swap_name"], prompt=f"{v2_head} . {' '.join(v2_sents)}",
                         negative="", negative_reserve=neg))
        v9v1.append(dict(index=int(d["nn"]), name=name, prompt=f"safe, {v1[name]['positive']} . {' '.join(v1_sents)}",
                         negative="", negative_reserve=v1_reserve(name, v1[name]["negative"], v1[name]["positive"])))

    # ── 이름 검사
    names = [c["swap_name"] for c in chars]
    for n, k in Counter(names).items():
        if k > 1:
            errs.append(f"버전 2 이름이 겹침: {n}")
    for c in chars:
        if not re.fullmatch(r"[가-힣]{2,6}", c["swap_name"]):
            errs.append(f"{c['index']:02d} {c['name']}: 버전 2 이름 꼴이 규칙 밖: {c['swap_name']}")

    (HERE / "cast_v2.json").write_text(json.dumps(dict(
        about="에테르 크로니클 남녀역전판(버전 2) 22인. 뒤집는 것은 성별·체형·옷의 재단뿐이고 머리색·눈색·고유 색·상징 소품·세력 배색은 버전 1과 같다. "
              "designs의 tags에는 구도 태그가 없다. PC가 평소 붙이는 구도 태그를 붙인다. 아글라이아는 looking at viewer 대신 facing viewer. "
              "부정은 긍정 유도 우선이다: negative는 비워 두고, negative_reserve는 그림이 어긋났을 때 어긋난 것 하나만 꺼내 쓴다.",
        shot=SHOT, shot_blind=SHOT_BLIND, characters=chars), ensure_ascii=False, indent=1), encoding="utf-8")
    (HERE / "v9_prompts.json").write_text(json.dumps(dict(
        about="DeltaMix V9 형식 한 줄 글(safe, 태그 . 영어 문장 둘). v1은 버전 1 원안 22인, v2는 버전 2 주 디자인 22인. 인물 부정은 처음부터 넣지 않는다(negative 빈 칸). negative_reserve는 어긋났을 때 하나씩 꺼내 쓰는 예비다. 공통 부정은 PC 것을 쓴다.",
        v1=v9v1, v2=v9v2), ensure_ascii=False, indent=1), encoding="utf-8")

    md = ["# 남녀역전판(버전 2) 설계 — 22인", "",
          "- 뒤집은 것: 성별, 체형과 얼굴선, 옷의 재단.",
          "- 지킨 것: 머리색, 눈색, 고유 색, 상징 소품, 세력 배색, 직책이 드러나는 옷의 종류.",
          "- 인물마다 주 디자인 하나와 다른 방향 하나가 있다. 태그는 `cast_v2.json`, V9 형식 글은 `v9_prompts.json`에 있다.", ""]
    fac = None
    for c in chars:
        if c["faction"] != fac:
            fac = c["faction"]
            md += [f"## {fac}", ""]
        d0, d1 = c["designs"]
        md += [f"### {c['index']:02d} {c['name']} → {c['swap_title']} {c['swap_name']}", "",
               c["concept_ko"], "", f"- **문서 외형 줄(버전 2):** {c['appearance_ko']}", "- **지킨 것:**"]
        md += [f"  - {x}" for x in c["keep"]]
        md += ["- **바꾼 것:**"] + [f"  - {x}" for x in c["change"]]
        md += [f"- **다른 방향:** {d1['concept_ko']}", "", "주 디자인 태그:", "```", d0["tags"], "```",
               "예비 부정(처음에는 넣지 않고, 어긋났을 때 하나씩 꺼내 쓴다):", "```", d0["negative_reserve"], "```", "다른 방향 태그:", "```", d1["tags"], "```", ""]
    (HERE / "역전판_설계.md").write_text("\n".join(md), encoding="utf-8")

    nm = ["# 버전 2 이름·호칭 변환표", "",
          "버전 1은 설정 문서의 성별 그대로이고, 버전 2는 22인 모두 성별을 뒤집은 판이다. 이 표는 이야기 글을 버전 2로 옮길 때 쓴다.", "",
          "## 1. 이름과 직함", "", "| 번호 | 버전 1 | 버전 2 | 메모 |", "|---|---|---|---|"]
    note = {n["name"]: n.get("note", "") for n in (src.get("names") or [])}
    v1title = {}
    for c in chars:
        nm.append(f"| {c['index']:02d} | {c['name']} | {c['swap_title']} {c['swap_name']} | {note.get(c['name'], '').replace('|', '/')} |")
    # 변환표 글은 제목 줄을 떼고, 그 안의 제목을 한 단계 내려 이 문서의 2절 아래에 넣는다
    table = [l for l in (src.get("story_table_ko") or "(없음)").strip().split("\n")]
    if table and table[0].startswith("# "):
        table = table[1:]
    table = [("#" + l if l.startswith("#") else l) for l in table]
    nm += ["", "## 2. 변환표", "", "\n".join(table).strip(), "", "## 3. 인물별 메모", ""]
    for c in chars:
        nm += [f"### {c['index']:02d} {c['name']} → {c['swap_name']}", ""] + [f"- {l.strip()}" for l in c["story_notes_ko"].split("\n") if l.strip()] + [""]
    if src.get("name_issues"):
        nm += ["## 4. 작가가 정할 것", ""] + [f"- {x}" for x in src["name_issues"]] + [""]
    (HERE / "이름_호칭_변환표.md").write_text("\n".join(nm), encoding="utf-8")

    print(f"인물 {len(chars)} · 오류 {len(errs)} · 경고 {len(warns)}")
    for e in errs:
        print("  [오류]", e)
    for w in warns:
        print("  [경고]", w)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
