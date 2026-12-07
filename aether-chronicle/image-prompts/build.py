#!/usr/bin/env python3
"""에테르 크로니클 상황 이미지 프롬프트 조립기.

입력: 워크플로 결과 JSON ({characters, changeLog, cross})
출력: batch1/ 아래 prompts.json · prompts.csv · 프롬프트_1차.md · lint.txt
"""
import csv, json, re, sys
from pathlib import Path

QUALITY = "masterpiece, best quality, amazing quality, very aesthetic, absurdres, newest"
NEGATIVE = ("lowres, worst quality, bad quality, low quality, displeasing, very displeasing, bad anatomy, "
            "bad hands, extra fingers, missing fingers, fused fingers, extra arms, extra legs, cropped, "
            "jpeg artifacts, signature, watermark, username, artist name, logo, text, speech bubble, blurry, "
            "multiple views, comic, 2koma, 4koma, nsfw, nude, loli, child, aged down")
SIZE = {"portrait": (832, 1216), "landscape": (1216, 832)}
CHAR_SITS = ["기본", "미소", "분노", "슬픔", "놀람", "당황", "진지", "냉소", "지휘", "교섭", "휴식", "전투", "술식", "부상", "기체"]
FIELD_SITS = ["지상전", "공중전", "해전"]
ORDER = ["아우렐리우스", "슈나이젤", "아이젠", "제리에", "코넬리아", "유페미아", "레오니다스", "아글라이아", "바론",
         "길버트", "리본즈", "헤르타", "타츠야", "미유키", "우르키오라", "렌", "크루제",
         "겐류사이", "시즈카", "아서", "가웨인", "랜슬롯", "전장"]
FACTION = {n: "아스카론 제국" for n in ORDER[:9]}
FACTION.update({n: "아크디아 연합" for n in ORDER[9:17]})
FACTION.update({n: "오르비스 자유연방" for n in ORDER[17:22]})
FACTION["전장"] = "전장"
# 원작을 가리키는 낱말. 태그 안의 단어 경계로 찾는다.
FORBIDDEN = ["gilgamesh", "fate", "code geass", "geass", "bleach", "gundam", "frieren", "honkai", "star rail",
             "mahouka", "schneizel", "aizen", "serie", "cornelia", "euphemia", "iskandar", "gilles",
             "durandal", "ribbons", "herta", "tatsuya", "miyuki", "ulquiorra", "shinn", "asuka", "creuset",
             "yamamoto", "genryuusai", "genryusai", "unohana", "retsu", "artoria", "saber", "gawain", "lancelot",
             "excalibur", "babylon", "enkidu", "zanpakutou", "zanpakuto", "espada", "arrancar", 
             "shinigami", "knightmare", "destiny", "dragoon", "murcielago", "aglaea", "aglaia",
             "britannia", "zaft", "type-moon", "shiba", "pendragon", "caster", "kirge", "quincy",
             "grimmjow", "bankai", "resurreccion", "mobile suit", "albion"]
FORBID_RE = re.compile(r"(?<![a-z])(" + "|".join(re.escape(w) for w in FORBIDDEN) + r")(?![a-z])", re.I)
WEIGHT_RE = re.compile(r"\(([^():]+):([0-9.]+)\)")


def split_tags(s):
    return [t.strip() for t in re.split(r",(?![^()]*\))", s or "") if t.strip()]


def norm(t):
    m = WEIGHT_RE.fullmatch(t)
    return (m.group(1) if m else t).strip().lower().replace("_", " ")


def join_unique(*parts):
    seen, out = set(), []
    for p in parts:
        for t in split_tags(p):
            k = norm(t)
            if k in seen:
                continue
            seen.add(k)
            out.append(t)
    return ", ".join(out)


def main(src, outdir):
    data = json.loads(Path(src).read_text(encoding="utf-8"))
    chars = {c["name"].strip(): c for c in data["characters"]}
    lint = []
    cross = data.get("cross") or {}
    for rep in cross.get("replacements", []) or []:
        n = rep["name"].strip()
        if n not in chars:
            lint.append(f"[교차검토] 모르는 이름의 교체본 무시: {n}")
            continue
        old_sits = {k["situation"] for k in chars[n]["cuts"]}
        new_sits = {k["situation"] for k in rep["cuts"]}
        if not old_sits <= new_sits:
            lint.append(f"[교차검토] {n} 교체본에 빠진 상황 {sorted(old_sits - new_sits)} → 빠진 컷은 원본 유지")
            keep = [k for k in chars[n]["cuts"] if k["situation"] in old_sits - new_sits]
            rep = dict(rep, cuts=rep["cuts"] + keep)
        chars[n] = rep
        lint.append(f"[교차검토] {n} 교체본 적용")

    missing = [n for n in ORDER if n not in chars]
    extra = [n for n in chars if n not in ORDER]
    if missing:
        lint.append(f"[누락] 분류 없음: {missing}")
    if extra:
        lint.append(f"[확인] 예상 밖 분류: {extra}")

    records, sit_used = [], set()
    for n in [x for x in ORDER if x in chars] + extra:
        c = chars[n]
        outfits = {o["key"]: o["tags"] for o in c.get("outfits") or []}
        first_outfit = next(iter(outfits), "")
        expected = FIELD_SITS if n == "전장" else CHAR_SITS
        by_sit = {}
        for k in c["cuts"]:
            if k["situation"] in by_sit:
                lint.append(f"[중복] {n}_{k['situation']} 두 번 — 뒤의 것 버림")
                continue
            by_sit[k["situation"]] = k
        for s in expected:
            if s not in by_sit:
                lint.append(f"[누락] {n}_{s} 컷 없음")
        for s in by_sit:
            if s not in expected:
                lint.append(f"[확인] {n}_{s} — 이 분류에 예정 없던 상황")
        for s in [x for x in expected if x in by_sit] + [x for x in by_sit if x not in expected]:
            k = by_sit[s]
            if not k.get("include"):
                records.append(dict(name=n, faction=FACTION.get(n, c.get("faction", "")), situation=s,
                                    include=False, skip_reason=k.get("skip_reason", "")))
                continue
            ok = k.get("outfit", "")
            if outfits and ok not in outfits:
                lint.append(f"[의상] {n}_{s}: 의상 키 '{ok}' 없음 → '{first_outfit}' 사용")
                ok = first_outfit
            cut_tags = k.get("tags", "")
            if n != "전장" and "solo" not in [norm(t) for t in split_tags(cut_tags)]:
                cut_tags = "solo, " + cut_tags
            pos = join_unique(QUALITY, c.get("gender_tag", ""), c.get("base", ""), outfits.get(ok, ""), cut_tags)
            neg = join_unique(NEGATIVE, c.get("char_negative", ""), k.get("negative", ""))
            # 검사
            for label, text in (("긍정", pos), ("부정", neg)):
                for m in FORBID_RE.finditer(text):
                    lint.append(f"[금지어] {n}_{s} {label}: '{m.group(0)}'")
            weights = WEIGHT_RE.findall(pos)
            if len(weights) > 3 or any(float(w) > 1.3 for _, w in weights):
                lint.append(f"[가중치] {n}_{s}: {weights}")
            bare = WEIGHT_RE.sub("", pos)
            if "(" in bare or ")" in bare:
                lint.append(f"[괄호] {n}_{s}: 가중치가 아닌 괄호")
            n_cut = len(split_tags(k.get("tags", "")))
            if not 12 <= n_cut <= 40:
                lint.append(f"[길이] {n}_{s}: 컷 태그 {n_cut}개")
            sit_used.add(s)
            w, h = SIZE.get(k.get("ratio"), SIZE["portrait"])
            records.append(dict(name=n, faction=FACTION.get(n, c.get("faction", "")), situation=s, include=True,
                                file=f"{n}_{s}.png", width=w, height=h, outfit=ok, desc=k.get("desc", ""),
                                positive=pos, negative=neg))
        bl = len(split_tags(c.get("base", "")))
        if n != "전장" and not 8 <= bl <= 28:
            lint.append(f"[길이] {n} base {bl}개")

    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    cast = []
    for n in [x for x in ORDER if x in chars] + extra:
        c = chars[n]
        cast.append(dict(name=n, faction=FACTION.get(n, c.get("faction", "")), gender_tag=c.get("gender_tag", ""),
                         base=c.get("base", ""), outfits=c.get("outfits") or [], design_note=c.get("design_note", ""),
                         char_negative=c.get("char_negative", "")))
    made = [r for r in records if r["include"]]
    budget = dict(classes=len(cast), situations=len(sit_used), total=len(cast) + len(sit_used), cap=80,
                  situation_list=[s for s in CHAR_SITS + FIELD_SITS if s in sit_used])
    bundle = dict(quality=QUALITY, negative=NEGATIVE, budget=budget, cast=cast, cuts=records,
                  cross_findings=cross.get("findings", []), review_changes=data.get("changeLog", []))
    (out / "prompts.json").write_text(json.dumps(bundle, ensure_ascii=False, indent=1), encoding="utf-8")

    with open(out / "prompts.csv", "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f)
        wr.writerow(["file", "name", "situation", "width", "height", "positive", "negative", "desc"])
        for r in made:
            wr.writerow([r["file"], r["name"], r["situation"], r["width"], r["height"], r["positive"], r["negative"], r["desc"]])

    md = [f"# <에테르 크로니클> 상황 이미지 프롬프트 — 1차분 (기본 표정 · 포즈 · 전투)", "",
          f"- 컷 {len(made)}장 (생략 {len(records) - len(made)}칸) · 분류 {budget['classes']} + 상황 {budget['situations']} = **{budget['total']}/80칸**",
          f"- 상황어: {' · '.join(budget['situation_list'])}",
          "- 모델 기준: SDXL 애니 계열(Illustrious / NoobAI). 품질 헤더와 공통 부정은 모든 컷에 이미 들어 있다.",
          "- 해상도: 세로 832×1216 / 가로 1216×832 → 업로드 전 긴 변 1536px로 키운다.", "",
          "## 공통", "", "**품질 헤더**", "```", QUALITY, "```", "**공통 부정**", "```", NEGATIVE, "```", ""]
    for c in cast:
        md += [f"## {c['name']} — {c['faction']}", ""]
        if c["design_note"]:
            md += [f"> {c['design_note']}", ""]
        if c["base"]:
            md += ["**고정 태그 (base)**", "```", ", ".join(x for x in [c["gender_tag"], c["base"]] if x), "```"]
        for o in c["outfits"]:
            md += [f"**의상 · {o['key']}**", "```", o["tags"], "```"]
        md.append("")
        for r in [r for r in records if r["name"] == c["name"]]:
            if not r["include"]:
                md += [f"### ~~{r['name']}_{r['situation']}~~ — 생략: {r['skip_reason']}", ""]
                continue
            md += [f"### {r['file']} · {r['width']}×{r['height']}", "", r["desc"], "", "```", r["positive"], "```",
                   "<details><summary>부정</summary>", "", "```", r["negative"], "```", "</details>", ""]
    (out / "프롬프트_1차.md").write_text("\n".join(md), encoding="utf-8")
    (out / "lint.txt").write_text("\n".join(lint) + "\n", encoding="utf-8")
    print(f"컷 {len(made)} / 생략 {len(records) - len(made)} / 예산 {budget['total']}/80 / lint {len(lint)}줄")
    for l in lint:
        print(" ", l)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
