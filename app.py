"""GRE Vocabulary Mountains — Streamlit app.  Run: python -m streamlit run app.py"""
import json, random, re
from collections import defaultdict
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).parent
PROG_FILE = ROOT / "progress.json"
HEAD = re.compile(r"### ([+−])?\s*(.*?)\s*(?:\(([^)]*)\))?\s*(?:\[([EN])\])?\s*$")
LINE = re.compile(r"- ([^|]+)\|([^|]+)\|(.*)")
KINDS = ["Meaning", "Word", "Synonym", "Odd one out"]

st.set_page_config(page_title="GRE Mountains", page_icon="⛰️", layout="centered")


# ---------- data ----------
@st.cache_data
def load():
    rows = []
    for f in sorted(ROOT.glob("0*.md")):
        mid = mname = ""
        cl = {}
        for ln in f.read_text(encoding="utf-8").splitlines():
            if ln.startswith("## M"):
                mid, _, mname = ln[3:].partition(" ")
            elif ln.startswith("### "):
                h = HEAD.match(ln)
                side, name = h[1] or "", h[2]
                cl = dict(side=side, cluster=name, pos=h[3] or "", tag=h[4] or "", cid=f"{mid}|{side}{name}")
            elif e := LINE.match(ln):
                rows.append(dict(word=e[1].strip(), nepali=e[2].strip(), ctx=e[3].strip(),
                                 mid=mid, mountain=mname.strip(), part=f.stem, **cl))
    return rows


DATA = load()
BY_CID = defaultdict(list)
for r in DATA:
    BY_CID[r["cid"]].append(r)
MOUNTAINS = list(dict.fromkeys((r["mid"], r["mountain"]) for r in DATA))
ss = st.session_state


def load_prog():
    try:
        return json.loads(PROG_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


if "prog" not in ss:
    ss.prog = load_prog()
    ss.score = [0, 0]  # right, wrong this session


def record(word, ok):
    s = ss.prog.setdefault(word, {"r": 0, "w": 0})
    s["r" if ok else "w"] += 1
    try:
        PROG_FILE.write_text(json.dumps(ss.prog, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass  # read-only host: progress lives for this session only


def weight(r):
    s = ss.prog.get(r["word"])
    if not s:
        return 2.0  # unseen
    return max(0.3, 1 + 2 * s["w"] - 0.5 * s["r"])


def pick(pool):
    return random.choices(pool, [weight(r) for r in pool])[0]


def siblings(c):
    if c["mid"] == "M62":  # secondary-meanings list: clusters are just parts of speech, not synonyms
        return []
    return [r for r in BY_CID[c["cid"]] if r["word"] != c["word"]]


def distinct(cands, key, n, exclude):
    seen, out = set(exclude), []
    random.shuffle(cands)
    for r in cands:
        if r[key] not in seen:
            seen.add(r[key]); out.append(r)
            if len(out) == n:
                break
    return out


def details(c):
    st.markdown(f"### {c['word']}")
    st.markdown(f"**{c['nepali']}**  \n_{c['ctx']}_")
    sib = ", ".join(r["word"] for r in siblings(c))
    st.caption(f"{c['mid']} {c['mountain']} · {c['side']} {c['cluster']} ({c['pos']}) {('['+c['tag']+']') if c['tag'] else ''}")
    if sib:
        st.caption(f"Group: {sib}")


# ---------- sidebar ----------
st.sidebar.title("⛰️ GRE Mountains")
mode = st.sidebar.radio("Mode", ["Flashcards", "Quiz", "Browse", "Progress"])
labels = [f"{i} {n}" for i, n in MOUNTAINS]
sel = st.sidebar.multiselect("Mountains (empty = all)", labels)
ids = {s.split()[0] for s in sel}
weak_only = st.sidebar.checkbox("Weak words only")
pool = [r for r in DATA if not ids or r["mid"] in ids]
if weak_only:
    pool = [r for r in pool if (s := ss.prog.get(r["word"])) and s["w"] >= s["r"]]
st.sidebar.caption(f"{len(pool)} words in pool · score {ss.score[0]}✓ {ss.score[1]}✗")
pool_key = (tuple(sorted(ids)), weak_only)

if not pool and mode in ("Flashcards", "Quiz"):
    st.info("No words in this selection yet. Untick 'Weak words only' or pick other mountains.")
    st.stop()


# ---------- flashcards ----------
def next_card():
    ss.card, ss.show, ss.card_key = pick(pool), False, pool_key


def rate(ok):
    record(ss.card["word"], ok)
    ss.score[0 if ok else 1] += 1
    next_card()


if mode == "Flashcards":
    direction = st.radio("Direction", ["Word → Meaning", "Meaning → Word"], horizontal=True)
    if ss.get("card_key") != pool_key or "card" not in ss:
        next_card()
    c = ss.card
    with st.container(border=True):
        if direction == "Word → Meaning":
            st.markdown(f"## {c['word']}")
            st.caption(f"{c['pos']} · {c['mid']} {c['mountain']}")
        else:
            st.markdown(f"## {c['nepali']}")
            st.markdown(f"_{c['ctx']}_")
            st.caption(f"{c['side']} {c['cluster']} ({c['pos']})")
    if not ss.show:
        st.button("Show answer", type="primary", use_container_width=True,
                  on_click=lambda: ss.update(show=True))
    else:
        with st.container(border=True):
            details(c)
        a, b = st.columns(2)
        a.button("✅ Knew it", use_container_width=True, on_click=rate, args=(True,))
        b.button("❌ Didn't", use_container_width=True, on_click=rate, args=(False,))


# ---------- quiz ----------
def make_q(kinds):
    kind = random.choice(kinds)
    c = pick(pool)
    sib = siblings(c)
    others = [r for r in DATA if r["cid"] != c["cid"]]
    if kind in ("Synonym", "Odd one out") and len(sib) < (1 if kind == "Synonym" else 2):
        kind = "Meaning"
    opposite = [r for r in DATA if r["mid"] == c["mid"] and r["side"] != c["side"] and r["cid"] != c["cid"]]
    if kind == "Meaning":
        prompt = f"Meaning of **{c['word']}**?"
        ds = distinct(others, "nepali", 3, {c["nepali"]})
        opts, ans = [c["nepali"]] + [d["nepali"] for d in ds], c["nepali"]
    elif kind == "Word":
        prompt = f"Which word means **{c['nepali']}**?  \n_{c['ctx']}_"
        near = [r for r in DATA if r["mid"] == c["mid"] and r["cid"] != c["cid"]]
        ds = distinct(near, "word", 2, {c["word"]})
        ds += distinct(others, "word", 3 - len(ds), {c["word"]} | {d["word"] for d in ds})
        opts, ans = [c["word"]] + [d["word"] for d in ds], c["word"]
    elif kind == "Synonym":
        right = random.choice(sib)
        prompt = f"Closest in meaning to **{c['word']}**?"
        ds = distinct(opposite, "word", 2, {right["word"], c["word"]})  # tricky: same mountain, other side
        far = [r for r in others if r["mid"] != c["mid"]]
        ds += distinct(far, "word", 3 - len(ds), {right["word"]} | {d["word"] for d in ds})
        opts, ans = [right["word"]] + [d["word"] for d in ds], right["word"]
    else:  # Odd one out
        three = [c] + random.sample(sib, 2)
        odd = (distinct(opposite, "word", 1, set()) or distinct(others, "word", 1, {t["word"] for t in three}))[0]
        prompt = "Which word does **not** belong with the others?"
        opts, ans = [t["word"] for t in three] + [odd["word"]], odd["word"]
    random.shuffle(opts)
    return dict(card=c, kind=kind, prompt=prompt, opts=opts, ans=ans)


def new_q(kinds):
    ss.q, ss.answered, ss.q_key = make_q(kinds), False, pool_key
    ss.qn = ss.get("qn", 0) + 1


def check(choice):
    ok = choice == ss.q["ans"]
    record(ss.q["card"]["word"], ok)
    ss.score[0 if ok else 1] += 1
    ss.answered, ss.last_ok = True, ok


if mode == "Quiz":
    kinds = st.multiselect("Question types", KINDS, default=KINDS) or KINDS
    if ss.get("q_key") != pool_key or "q" not in ss:
        new_q(kinds)
    q = ss.q
    st.caption(q["kind"])
    st.markdown(q["prompt"])
    choice = st.radio("Options", q["opts"], index=None, key=f"q{ss.qn}",
                      label_visibility="collapsed", disabled=ss.answered)
    if not ss.answered:
        st.button("Check", type="primary", disabled=choice is None, use_container_width=True,
                  on_click=check, args=(choice,))
    else:
        (st.success if ss.last_ok else st.error)(("Correct! " if ss.last_ok else "Answer: ") + q["ans"])
        with st.container(border=True):
            details(q["card"])
            if q["kind"] in ("Synonym", "Odd one out"):
                for w in q["opts"]:
                    r = next((x for x in DATA if x["word"] == w), None)
                    if r and r["word"] != q["card"]["word"]:
                        st.caption(f"**{w}** — {r['nepali']} · {r['side']} {r['cluster']}")
        st.button("Next →", type="primary", use_container_width=True, on_click=new_q, args=(kinds,))


# ---------- browse ----------
if mode == "Browse":
    qtxt = st.text_input("Search word or Nepali").strip().lower()
    shown = [m for m in MOUNTAINS if not ids or m[0] in ids]
    for mid, name in shown:
        rows = [r for r in DATA if r["mid"] == mid and (not qtxt or qtxt in r["word"].lower() or qtxt in r["nepali"])]
        if not rows:
            continue
        with st.expander(f"{mid} {name} ({len(rows)})", expanded=bool(qtxt) or len(shown) == 1):
            for cid in dict.fromkeys(r["cid"] for r in rows):
                g = [r for r in rows if r["cid"] == cid]
                h = g[0]
                st.markdown(f"**{h['side']} {h['cluster']}** · _{h['pos']}_ {('`'+h['tag']+'`') if h['tag'] else ''}")
                st.markdown("\n".join(f"- **{r['word']}** — {r['nepali']} · _{r['ctx']}_" for r in g))


# ---------- progress ----------
if mode == "Progress":
    p = ss.prog
    seen = [w for w in p if p[w]["r"] + p[w]["w"]]
    mastered = [w for w in seen if p[w]["r"] >= 3 and p[w]["r"] >= 3 * p[w]["w"]]
    weak = sorted((w for w in seen if p[w]["w"] >= p[w]["r"]), key=lambda w: p[w]["r"] - p[w]["w"])
    a, b, c3 = st.columns(3)
    a.metric("Seen", f"{len(seen)}/{len(DATA)}")
    b.metric("Mastered", len(mastered))
    c3.metric("Weak", len(weak))
    st.progress(len(mastered) / len(DATA))
    by_m = defaultdict(lambda: [0, 0])
    for r in DATA:
        by_m[r["mid"]][1] += 1
        if r["word"] in mastered:
            by_m[r["mid"]][0] += 1
    # markdown tables (st.dataframe needs pyarrow, which Windows policy may block)
    if weak:
        st.subheader("Weak words")
        look = {r["word"]: r for r in DATA}
        st.markdown("| Word | Nepali | ✓ | ✗ |\n|---|---|---|---|\n" + "\n".join(
            f"| {w} | {look[w]['nepali'] if w in look else ''} | {p[w]['r']} | {p[w]['w']} |" for w in weak[:100]))
    with st.expander("By mountain"):
        st.markdown("| Mountain | Mastered | Words |\n|---|---|---|\n" + "\n".join(
            f"| {i} {n} | {by_m[i][0]} | {by_m[i][1]} |" for i, n in MOUNTAINS))
    st.subheader("Backup")
    st.caption("The online app forgets progress when it restarts. Download a backup now and then; restore it after a restart.")
    st.download_button("⬇️ Download progress backup", json.dumps(ss.prog, ensure_ascii=False),
                       file_name="gre_progress.json", mime="application/json", use_container_width=True)
    up = st.file_uploader("Restore from backup", type="json")
    if up is not None and st.button("Restore (merge with current)", type="primary"):
        try:
            data = json.loads(up.getvalue().decode("utf-8"))
            for w, s in data.items():
                cur = ss.prog.setdefault(w, {"r": 0, "w": 0})
                cur["r"], cur["w"] = max(cur["r"], int(s.get("r", 0))), max(cur["w"], int(s.get("w", 0)))
            PROG_FILE.write_text(json.dumps(ss.prog, ensure_ascii=False), encoding="utf-8")
            st.success(f"Restored {len(data)} words.")
        except (ValueError, AttributeError, OSError) as e:
            st.error(f"Could not read that file: {e}")
    if st.button("Reset progress"):
        ss.prog = {}
        PROG_FILE.unlink(missing_ok=True)
        st.rerun()
