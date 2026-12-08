#!/usr/bin/env python3
"""ComfyUI 일괄 실행기 — 작가가 이미 쓰는 워크플로에 작업 목록을 한 장씩 넣어 돌린다.

모델·로더·샘플러·품질 태그는 손대지 않는다. 바꾸는 것은 네 가지뿐이다.
  1) 긍정·부정 프롬프트 글: 워크플로 글에 {PROMPT}/{NEGATIVE} 자리가 있으면 그 자리에,
     없으면 기존 글(품질 태그 등) 뒤에 붙인다.
  2) seed   3) 저장 파일 이름(filename_prefix)   4) --size를 줬을 때만 가로·세로
batch_size는 1로 맞춘다(후보 번호와 파일이 1:1로 맞아야 고르기 쉽다).

준비: ComfyUI에서 평소 잘 돌던 워크플로를 열고, 모델을 새 모델로 바꾼 뒤
      메뉴 Workflow → Export (API) 로 저장한다(예: my_api.json).
사용:
  python run_comfy_batch.py --workflow my_api.json --check              # 바꿀 자리만 확인, 제출 안 함
  python run_comfy_batch.py --workflow my_api.json --per-char 1         # 인물당 1장 시험
  python run_comfy_batch.py --workflow my_api.json                      # 전체(인물당 20장)
  python run_comfy_batch.py --workflow my_api.json --only 렌,미유키      # 일부 인물만
끊겨도 다시 실행하면 run_log.csv에서 끝난 작업은 건너뛴다.
표준 라이브러리만 쓴다(ComfyUI 포터블의 python_embeded로도 돈다).
"""
import argparse, copy, csv, json, sys, time, uuid
import urllib.error, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXT_KEYS = ("text", "text_g", "text_l", "prompt", "wildcard_text", "populated_text", "string", "value")
COND_KEYS = ("conditioning", "conditioning_1", "conditioning_2", "conditioning_to", "conditioning_from",
             "positive", "negative", "cond", "base_cond")
SAVE_HINTS = ("SaveImage", "Image Save", "SaveImageWebsocket", "SaveImageExtended")


def is_link(v):
    return isinstance(v, list) and len(v) == 2 and isinstance(v[0], str)


def die(msg):
    print(f"[중지] {msg}")
    sys.exit(1)


class Graph:
    def __init__(self, g):
        if "nodes" in g and "links" in g:
            die("화면 저장 형식(UI) 파일입니다. ComfyUI 메뉴 Workflow → Export (API)로 다시 저장해 주세요.")
        self.g = g

    def node(self, nid):
        return self.g.get(str(nid))

    def text_slot(self, nid, seen=None):
        """조건(conditioning) 줄을 거슬러 올라가 실제 글이 들어 있는 (노드, 키)를 찾는다."""
        seen = seen if seen is not None else set()
        if nid in seen:
            return []
        seen.add(nid)
        n = self.node(nid)
        if not n:
            return []
        ins = n.get("inputs", {})
        for k in TEXT_KEYS:
            if k in ins:
                v = ins[k]
                if isinstance(v, str):
                    return [(nid, k)]
                if is_link(v):  # 글이 별도 문자열 노드에서 들어오는 경우
                    src = self.node(v[0]) or {}
                    for kk in TEXT_KEYS:
                        if isinstance(src.get("inputs", {}).get(kk), str):
                            return [(v[0], kk)]
        out = []
        for k in COND_KEYS:
            v = ins.get(k)
            if is_link(v):
                out += self.text_slot(v[0], seen)
        return out

    def pick(self, slots, token, label):
        """글 칸이 여럿이면(조건 합치기 등) 한 칸에만 넣는다: 자리표시가 있는 칸, 없으면 첫 칸."""
        if len(slots) <= 1:
            return slots
        marked = [s for s in slots if token in self.g[s[0]]["inputs"][s[1]]]
        if marked:
            return marked
        print(f"[주의] {label} 글 칸이 {len(slots)}개입니다. 첫 칸 #{slots[0][0]}에만 넣습니다. "
              f"다른 칸에 넣으려면 그 칸 글에 {token} 를 적어 두세요.")
        return slots[:1]

    def plan(self):
        samplers = [nid for nid, n in self.g.items()
                    if is_link(n.get("inputs", {}).get("positive")) and is_link(n.get("inputs", {}).get("negative"))]
        if not samplers:
            die("positive·negative를 받는 샘플러(KSampler/CFGGuider 등)를 찾지 못했습니다.")
        pos, neg = [], []
        for s in samplers:
            ins = self.g[s]["inputs"]
            pos += [x for x in self.text_slot(ins["positive"][0]) if x not in pos]
            neg += [x for x in self.text_slot(ins["negative"][0]) if x not in neg]
        if not pos:
            die("긍정 프롬프트 글 칸을 찾지 못했습니다.")
        pos, neg = self.pick(pos, "{PROMPT}", "긍정"), self.pick(neg, "{NEGATIVE}", "부정")
        if set(pos) & set(neg):
            die("긍정과 부정이 같은 글 칸을 쓰고 있습니다. 워크플로를 확인해 주세요.")
        seeds, sizes, batches, saves = [], [], [], []
        for nid, n in self.g.items():
            ins, ct = n.get("inputs", {}), n.get("class_type", "")
            for k in ("seed", "noise_seed"):
                if k in ins:
                    v = ins[k]
                    if isinstance(v, (int, float)):
                        seeds.append((nid, k))
                    elif is_link(v):
                        src = self.node(v[0]) or {}
                        for kk in ("seed", "noise_seed", "value", "int", "number"):
                            if isinstance(src.get("inputs", {}).get(kk), (int, float)):
                                seeds.append((v[0], kk))
                                break
            if isinstance(ins.get("width"), int) and isinstance(ins.get("height"), int) and "latent" in ct.lower():
                sizes.append(nid)
            if isinstance(ins.get("batch_size"), int):
                batches.append(nid)
            if "filename_prefix" in ins and (any(h.lower() in ct.lower() for h in SAVE_HINTS) or "save" in ct.lower()):
                saves.append(nid)
        if not seeds:
            print("[주의] seed 칸을 찾지 못했습니다. 후보마다 같은 그림이 나올 수 있습니다.")
        if not saves:
            die("filename_prefix가 있는 저장 노드(SaveImage)를 찾지 못했습니다. PreviewImage만 있으면 파일이 남지 않습니다.")
        return dict(samplers=samplers, pos=pos, neg=neg, seeds=list(dict.fromkeys(seeds)), sizes=sizes,
                    batches=batches, saves=saves)

    def describe(self, p):
        def lab(nid):
            n = self.g[nid]
            return f"#{nid} {n.get('class_type', '?')}"
        print("샘플러:", ", ".join(lab(x) for x in p["samplers"]))
        for title, slots in (("긍정 글", p["pos"]), ("부정 글", p["neg"])):
            for nid, k in slots:
                cur = self.g[nid]["inputs"][k]
                print(f"{title}: {lab(nid)}.{k} — 지금 글 {len(cur)}자: {cur[:80]!r}{'…' if len(cur) > 80 else ''}")
        print("seed:", ", ".join(f"{lab(n)}.{k}" for n, k in p["seeds"]) or "없음")
        for nid in p["sizes"]:
            ins = self.g[nid]["inputs"]
            print(f"크기: {lab(nid)} {ins['width']}×{ins['height']}")
        print("저장:", ", ".join(f"{lab(n)} (지금 '{self.g[n]['inputs']['filename_prefix']}')" for n in p["saves"]))


def merge(orig, add, token):
    orig = orig or ""
    if token in orig:
        return orig.replace(token, add)
    base = orig.strip().rstrip(",").strip()
    return f"{base}, {add}" if base else add


def build(graph, plan, job, root, size):
    g = copy.deepcopy(graph.g)
    for nid, k in plan["pos"]:
        g[nid]["inputs"][k] = merge(g[nid]["inputs"][k], job["positive"], "{PROMPT}")
    for nid, k in plan["neg"]:
        g[nid]["inputs"][k] = merge(g[nid]["inputs"][k], job["negative"], "{NEGATIVE}")
    # seed 칸이 여럿이면(1차·2차 등) 원래 그래프의 간격을 지킨다. 예: 1차 seed, 2차 seed+1.
    orig = [graph.g[nid]["inputs"][k] for nid, k in plan["seeds"]]
    base = min(orig) if orig else 0
    for (nid, k), o in zip(plan["seeds"], orig):
        g[nid]["inputs"][k] = int(job["seed"]) + int(o - base)
    for nid in plan["batches"]:
        g[nid]["inputs"]["batch_size"] = 1
    if size:
        for nid in plan["sizes"]:
            g[nid]["inputs"]["width"], g[nid]["inputs"]["height"] = size
    for i, nid in enumerate(plan["saves"]):
        suffix = "" if i == 0 else f"_{i + 1}"
        g[nid]["inputs"]["filename_prefix"] = f"{root}/{job['prefix']}{suffix}"
    return g


def http(server, path, body=None, timeout=60):
    req = urllib.request.Request(server.rstrip("/") + path,
                                 data=None if body is None else json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8") or "{}")


def wait_done(server, pid, timeout):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            h = http(server, f"/history/{pid}")
        except urllib.error.URLError:
            h = {}
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error":
                return "error", h[pid]
            if st.get("completed", True):
                return "ok", h[pid]
        time.sleep(2)
    return "timeout", None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workflow", required=True, help="Export (API)로 저장한 워크플로 JSON")
    ap.add_argument("--jobs", default=str(HERE / "design_jobs.json"))
    ap.add_argument("--server", default="http://127.0.0.1:8188")
    ap.add_argument("--root", default="aether_design", help="ComfyUI output 아래 폴더 이름")
    ap.add_argument("--only", default="", help="쉼표로 구분한 인물 이름")
    ap.add_argument("--per-char", type=int, default=0, help="인물당 앞에서부터 N장만(시험용)")
    ap.add_argument("--size", default="", help="예: 832x1216. 비우면 워크플로 크기 그대로")
    ap.add_argument("--check", action="store_true", help="바꿀 자리와 첫 작업만 보여 주고 제출하지 않음")
    ap.add_argument("--no-wait", action="store_true", help="기다리지 않고 큐에 한꺼번에 넣음")
    ap.add_argument("--timeout", type=int, default=900, help="한 장 최대 대기 초")
    ap.add_argument("--log", default=str(HERE / "run_log.csv"))
    a = ap.parse_args()

    graph = Graph(json.loads(Path(a.workflow).read_text(encoding="utf-8")))
    plan = graph.plan()
    size = None
    if a.size:
        try:
            w, h = (int(x) for x in a.size.lower().split("x"))
            size = (w, h)
        except ValueError:
            die("--size는 832x1216 꼴로 적어 주세요.")
        if not plan["sizes"]:
            print("[주의] latent 크기 노드를 찾지 못해 --size를 적용하지 못합니다.")

    jobs = json.loads(Path(a.jobs).read_text(encoding="utf-8"))["jobs"]
    if a.only:
        want = {x.strip() for x in a.only.split(",") if x.strip()}
        unknown = want - {j["name"] for j in jobs}
        if unknown:
            die(f"작업 목록에 없는 이름: {sorted(unknown)}")
        jobs = [j for j in jobs if j["name"] in want]
    if a.per_char:
        jobs = [j for j in jobs if j["cand"] <= a.per_char]

    done = set()
    logp = Path(a.log)
    if logp.exists():
        with open(logp, encoding="utf-8-sig") as f:
            done = {r["job_id"] for r in csv.DictReader(f) if r.get("status") == "ok"}
    todo = [j for j in jobs if j["job_id"] not in done]

    graph.describe(plan)
    print(f"작업 {len(jobs)}장 중 남은 것 {len(todo)}장 (이미 끝난 {len(jobs) - len(todo)}장 건너뜀)")
    if a.check or not todo:
        if todo:
            g = build(graph, plan, todo[0], a.root, size)
            print(f"\n[첫 작업 {todo[0]['job_id']}] seed {todo[0]['seed']}")
            for nid, k in plan["pos"]:
                print("긍정 →", g[nid]["inputs"][k][:400])
            for nid, k in plan["neg"]:
                print("부정 →", g[nid]["inputs"][k][:300])
            print("저장 →", g[plan["saves"][0]]["inputs"]["filename_prefix"])
        return

    try:
        http(a.server, "/system_stats", timeout=10)
    except Exception as e:
        die(f"ComfyUI({a.server})에 연결하지 못했습니다: {e}. ComfyUI를 먼저 켜 주세요.")

    new = not logp.exists()
    client = str(uuid.uuid4())
    with open(logp, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time", "job_id", "name", "cand", "seed", "prompt_id", "status", "seconds"])
        for i, job in enumerate(todo, 1):
            g = build(graph, plan, job, a.root, size)
            t0 = time.time()
            try:
                r = http(a.server, "/prompt", {"prompt": g, "client_id": client})
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", "replace")
                die(f"{job['job_id']} 제출 거부(HTTP {e.code}): {body[:800]}")
            pid = r.get("prompt_id", "")
            if r.get("node_errors"):
                die(f"{job['job_id']} 노드 오류: {json.dumps(r['node_errors'], ensure_ascii=False)[:800]}")
            status = "queued"
            if not a.no_wait:
                status, _ = wait_done(a.server, pid, a.timeout)
            sec = round(time.time() - t0, 1)
            w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), job["job_id"], job["name"], job["cand"], job["seed"],
                        pid, status, sec])
            f.flush()
            print(f"[{i}/{len(todo)}] {job['job_id']} {job['name']} #{job['cand']:02d} seed {job['seed']} → {status} ({sec}s)")
            if status == "error":
                die(f"{job['job_id']} 생성 중 오류. ComfyUI 창의 오류를 확인해 주세요.")
    print("끝. 후보표는 make_sheets.py로 만든다.")


if __name__ == "__main__":
    main()
