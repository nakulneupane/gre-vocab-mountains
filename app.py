"""GRE Vocabulary Mountains — Learning (S/A group pages) + Matching quiz.
Run: python -m streamlit run app.py      Data: groups/g*.md"""
import random, re
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).parent
MOUNT = re.compile(r"## (M\d+) (.*)")
GROUP = re.compile(r"### (\d+)([SA]) (.*)")
LINE = re.compile(r"- ([^|]+)\|([^|]+)\|(.*)")
N_MATCH = 5

st.set_page_config(page_title="GRE Mountains", page_icon="⛰️", layout="centered")


def data_signature():
    """Changes whenever a group file changes, so the cache below reloads after a push."""
    return tuple((f.name, f.stat().st_size, f.stat().st_mtime_ns) for f in sorted((ROOT / "groups").glob("g*.md")))


@st.cache_data
def load(sig):  # sig (no underscore!) is part of the cache key
    pages, lines = [], []
    for f in sorted((ROOT / "groups").glob("g*.md")):
        mid = mname = ""
        pg = None
        for ln in f.read_text(encoding="utf-8").splitlines():
            if m := MOUNT.match(ln):
                mid, mname = m[1], m[2].strip()
            elif m := GROUP.match(ln):
                pg = dict(mid=mid, mountain=mname, num=int(m[1]), side=m[2], title=m[3].strip(), note="", lines=[])
                pages.append(pg)
            elif ln.startswith("> ") and pg is not None:
                pg["note"] = ln[2:].strip()
            elif (m := LINE.match(ln)) and pg is not None:
                item = dict(id=len(lines), words=[w.strip() for w in m[1].split(" / ")],
                            gloss=m[2].strip(), ctx=m[3].strip(), mid=mid, mountain=mname)
                pg["lines"].append(item)
                lines.append(item)
    where = {(p["mid"], p["num"], p["side"]): i for i, p in enumerate(pages)}
    for p in pages:
        p["partner"] = where.get((p["mid"], p["num"], "A" if p["side"] == "S" else "S"))
    return pages, lines


def detail(it):
    """Meaning block: Nepali, then nuance, then example (context is 'nuance — example')."""
    nuance, _, ex = it["ctx"].partition(" — ")
    txt = f"{it['gloss']}  \n{nuance}"
    return txt + (f"  \n_e.g. {ex}_" if ex else "")


PAGES, LINES = load(data_signature())
MOUNTAINS = list(dict.fromkeys((p["mid"], p["mountain"]) for p in PAGES))
LABELS = [f"{m} {n}" for m, n in MOUNTAINS]
FIRST = {m: next(i for i, p in enumerate(PAGES) if p["mid"] == m) for m, _ in MOUNTAINS}
ss = st.session_state

st.sidebar.title("⛰️ GRE Mountains")
section = st.sidebar.radio("Section", ["Learning", "Quiz"], horizontal=True)


# ---------------- Learning ----------------
def go(i):
    ss.pg = max(0, min(len(PAGES) - 1, i))
    st.query_params["p"] = str(ss.pg)


def jump():
    go(FIRST[ss.jump.split()[0]])


if section == "Learning":
    if "pg" not in ss:
        try:
            ss.pg = max(0, min(len(PAGES) - 1, int(st.query_params.get("p", 0))))
        except ValueError:
            ss.pg = 0
    p = PAGES[ss.pg]
    ss.jump = f"{p['mid']} {p['mountain']}"
    st.sidebar.selectbox("Jump to mountain", LABELS, key="jump", on_change=jump)
    hide = st.sidebar.toggle("Hide meanings (self-test)")
    st.sidebar.caption(f"{len(LINES)} meaning lines · {len(PAGES)} pages")

    st.caption(f"{p['mid']} {p['mountain']} · page {ss.pg + 1}/{len(PAGES)}")
    if p["side"] == "S":
        st.markdown(f"### 🟢 S — {p['title']}")
    else:
        st.markdown(f"### 🔴 A — {p['title']}")
    if p["note"]:
        st.info(p["note"], icon="📝")
    for it in p["lines"]:
        with st.container(border=True):
            st.markdown(f"**{' / '.join(it['words'])}**")
            if hide:
                with st.expander("Show meaning"):
                    st.markdown(detail(it))
            else:
                st.markdown(detail(it))

    if p["partner"] is not None:
        opp = PAGES[p["partner"]]
        words = ", ".join(w for it in opp["lines"] for w in it["words"])
        st.markdown(f"**↔ Antonyms ({opp['title']}):** {words}")
        if p["side"] == "S" and p["partner"] == ss.pg + 1:
            st.caption("Next page: these antonyms in detail →")
    else:
        st.caption("No direct GRE antonym group for this page.")

    a, b = st.columns(2)
    a.button("← Prev", use_container_width=True, disabled=ss.pg == 0, on_click=go, args=(ss.pg - 1,))
    b.button("Next →", type="primary", use_container_width=True,
             disabled=ss.pg == len(PAGES) - 1, on_click=go, args=(ss.pg + 1,))


# ---------------- Quiz (matching) ----------------
def new_q(pool, qkey):
    used = ss.setdefault("used", {}).setdefault(qkey, set())
    fresh = [l for l in pool if l["id"] not in used]
    if len({l["gloss"] for l in fresh}) < N_MATCH:  # cycled through this pool: start over
        used.clear()
        fresh = list(pool)
    random.shuffle(fresh)
    picked, glosses = [], set()
    for l in fresh + random.sample(LINES, len(LINES)):  # pad from all lines if pool is small
        if l["gloss"] not in glosses:
            picked.append(l)
            glosses.add(l["gloss"])
            if len(picked) == N_MATCH:
                break
    used.update(l["id"] for l in picked)
    items = [dict(word=random.choice(l["words"]), line=l) for l in picked]
    opts = [l["gloss"] for l in picked]
    random.shuffle(opts)
    ss.q = dict(items=items, opts=opts, key=qkey)
    ss.qn = ss.get("qn", 0) + 1
    ss.checked = False


def check():
    right = sum(ss.get(f"m{ss.qn}_{i}") == it["line"]["gloss"] for i, it in enumerate(ss.q["items"]))
    ss.last_right = right
    ss.score = [ss.get("score", [0, 0])[0] + right, ss.get("score", [0, 0])[1] + N_MATCH]
    ss.checked = True


if section == "Quiz":
    order = st.sidebar.radio("Questions", ["Mountain-wise", "Random"])
    if order == "Mountain-wise":
        msel = st.sidebar.selectbox("Mountain", LABELS, key="qm")
        mid = msel.split()[0]
        pool, qkey = [l for l in LINES if l["mid"] == mid], mid
    else:
        pool, qkey = LINES, "ALL"
    sc = ss.get("score", [0, 0])
    st.sidebar.caption(f"Score: {sc[0]}/{sc[1]}")

    if ss.get("q") is None or ss.q["key"] != qkey:
        new_q(pool, qkey)
    q = ss.q
    st.markdown("### Match each word to its meaning")
    if order == "Mountain-wise":
        st.caption(msel + ("" if len(pool) >= N_MATCH else " · small mountain: extra words added from others"))
    for i, it in enumerate(q["items"]):
        st.selectbox(f"**{i + 1}. {it['word']}**", q["opts"], index=None, placeholder="Choose meaning…",
                     key=f"m{ss.qn}_{i}", disabled=ss.checked)
    if not ss.checked:
        st.button("Check", type="primary", use_container_width=True, on_click=check)
    else:
        st.markdown(f"**{ss.last_right}/{N_MATCH} correct**")
        for i, it in enumerate(q["items"]):
            l = it["line"]
            ok = ss.get(f"m{ss.qn}_{i}") == l["gloss"]
            same = " / ".join(w for w in l["words"] if w != it["word"])
            msg = f"{'✅' if ok else '❌'} **{it['word']}** — {detail(l)}"
            if same:
                msg += f"  \nSame meaning: {same}"
            (st.success if ok else st.error)(msg)
        st.button("Next →", type="primary", use_container_width=True, on_click=new_q, args=(pool, qkey))
