from report import render
import json, uuid
from html import escape as esc
import streamlit as st
from langgraph.types import Command
from engine import SNAP, WEB, OPEN, FIELDS, LABEL, DB, build

st.set_page_config(
    page_title="MarketLens • Research desk",
    layout="wide",
    initial_sidebar_state="collapsed",
)
st.markdown(
    """<style>
[data-testid=stHeader]{display:none}
.block-container{max-width:1180px;padding:2rem 3rem 6rem}
.hero{background:radial-gradient(circle at 91% 130%,#e95720 0 10%,transparent 10.2% 14%,#ff865552 14.2% 14.4%,transparent 14.6% 18%,#ff865546 18.2% 18.4%,transparent 18.6%),linear-gradient(110deg,#23162e,#542242 80%,#942f39);border-radius:18px;color:white;padding:29px 34px;margin:3px 0 6px}
.hero b,.tag{font-size:12px;letter-spacing:2px;text-transform:uppercase;font-weight:700;color:#ffa37b}
.hero div{font-size:38px;line-height:1.35;font-weight:680;letter-spacing:-1.5px;margin:7px 0}
.tag{color:#9f350d}.rail{display:flex;justify-content:space-between;font-size:14px;letter-spacing:1px;font-weight:600}
.bar{height:7px;border-radius:8px;background:#e4dddc;margin:6px 0 13px;overflow:hidden}
.bar div{height:100%;background:#c54819}.rule{background:#f4eae4;border-left:4px solid #c54819;padding:14px 19px;border-radius:5px}
h3{letter-spacing:-.65px}
</style>""",
    unsafe_allow_html=True,
)
ss = st.session_state


def html(t):
    st.markdown(t, unsafe_allow_html=True)


def run(x):
    try:
        with st.spinner("Running research graph…"):
            ss.graph.invoke(x, ss.cfg)
        st.rerun()
    except Exception as exc:
        st.error(
            "Research stopped. Check the search connection and local Ollama model, then retry. "
            + type(exc).__name__
        )
        if isinstance(exc, ValueError):
            st.text(str(exc)[:160])


def reset():
    for k in ("cfg", "graph"):
        ss.pop(k, None)


def bar(v):
    html(f'<div class="bar"><div style="width:{v}%"></div></div>')


state = ss.graph.get_state(ss.cfg) if "graph" in ss else None
s = state.values if state else {}
phase = 3 if s.get("approved") else 2 if "report" in s else 1 if "ranked" in s else 0
html(
    '<div class="rail"><span>◉ &nbsp; MARKETLENS &nbsp; / &nbsp; AI</span><span>COMPETITIVE INTELLIGENCE &nbsp; • &nbsp; 03A</span></div>'
)
titles = [
    "Research desk",
    "Review shortlist",
    "Competitor briefing",
    "Approved briefing",
]
sub = [
    "Compare three competitors and trace the evidence behind each finding.",
    "Review the candidates before gathering product and release evidence.",
    "Inspect the sources and review the recommendations before export.",
    "Download a local copy or start a new comparison.",
]
html(
    f'<div class="hero"><b>0{phase + 1} &nbsp; / &nbsp; 04 &nbsp; · &nbsp; {esc(s.get("company", "Research workspace"))}</b><div>{titles[phase]}</div>{sub[phase]}</div>'
)
if phase == 0:
    a, b = st.columns([1.55, 1], gap="large")
    with a:
        st.subheader("New comparison")
        mode = st.radio("Source mode", [SNAP, WEB, OPEN], horizontal=True, index=1)
        x, y = st.columns(2)
        company = x.text_input(
            "Company", "Canonical", disabled=mode != OPEN, max_chars=70, key=mode + "co"
        )
        market = y.text_input(
            "Market segment",
            "Enterprise Linux",
            disabled=mode != OPEN,
            max_chars=90,
            key=mode + "mk",
        )
        st.caption(
            {
                WEB: "Checks eight public vendor pages against saved evidence. No API keys required.",
                SNAP: "Replays the evidence captured on 28 December 2026. Fully offline.",
                OPEN: "Uses public search and local Ollama. Company and market go to search providers. Use public names only.",
            }[mode]
        )
        if st.button(
            "Discover competitors →",
            type="primary",
            disabled=not (company.strip() and market.strip()),
        ):
            ss.graph = build()
            ss.cfg = {"configurable": {"thread_id": uuid.uuid4().hex}}
            run(dict(company=company.strip(), market=market.strip(), mode=mode))
    with b, st.container(border=True):
        html('<div class="tag">Briefing contents</div>')
        st.subheader("Three vendor profiles")
        st.write(
            "Pricing and support terms  ·  Product capabilities  ·  Market positioning  ·  Dated news"
        )
        st.divider()
        st.write("Two review points")
        st.caption("Approve the shortlist, then decide whether to export the report.")
else:
    a, b = st.columns([5, 1])
    a.caption(
        s["market"]
        + "   /   "
        + s["mode"]
        + "   /   "
        + (
            "28 Dec 2026"
            if s["mode"] == SNAP
            else __import__("datetime").date.today().isoformat()
        )
    )
    b.button("Start over", on_click=reset)
    if phase == 1:
        top = list(s["ranked"])[:3]
        for col, n in zip(st.columns(3), top):
            with col, st.container(border=True):
                html(
                    '<div class="tag">'
                    + esc(DB.get(n, {}).get("product", "Candidate"))
                    + "</div>"
                )
                st.subheader(n)
                if s["mode"] != OPEN:
                    st.write(DB[n]["position"][2])
                    bar(s["ranked"][n])
                    st.caption(f"Fit score  ·  {s['ranked'][n]} / 100")
        if s["mode"] != OPEN:
            st.caption(
                "Saved evidence score   /   Server OS 40   +   Commercial offer 35   +   Live patching 25. Ties use catalog order. No market share inferred."
            )
            st.write("Also screened   ·   AlmaLinux 40   /   Rocky Linux 40")
        else:
            with st.expander("Discovery sources"):
                for l in s["logs"]:
                    st.text(l)
        if st.button("Approve and research →", type="primary"):
            run(Command(resume=top))
    else:
        profiles = s["profiles"]
        t1, t2, t3 = st.tabs(["Comparison", "Evidence", "Run log"])
        with t1:
            if s["base"]:
                html(
                    '<div class="rule"><b>Ubuntu Pro benchmark</b> &nbsp; '
                    + esc(s["base"]["text"])
                    + " Match VM rights and support hours before comparing costs.</div>"
                )
            for col, (n, p) in zip(st.columns(3), profiles.items()):
                with col, st.container(border=True):
                    st.subheader(n)
                    st.caption(f"{p['coverage']} of 4 fields sourced")
                    bar(p["coverage"] * 25)
                    for k in ["price", "features", "position", "news"]:
                        html(
                            '<div class="tag">'
                            + LABEL[k]
                            + "</div>"
                            + esc(p[k]["text"])
                        )
                    st.divider()
                    st.write("**Suggested next step**")
                    st.write(p["action"] if s["mode"] != OPEN else esc(p["action"]))
        with t2:
            n = st.selectbox("Inspect vendor", list(profiles))
            for k in FIELDS:
                f = profiles[n][k]
                st.write("**" + LABEL[k] + "**")
                st.text(f["text"])
                if f["url"]:
                    st.link_button("View source ↗", f["url"])
                    st.caption(f["excerpt"])
            if s["base"]:
                st.link_button("Ubuntu Pro pricing ↗", s["base"]["url"])
        with t3:
            for l in s["logs"]:
                st.text(l)
            st.write(
                "Evidence coverage measures source availability. Check the page context before relying on a claim."
            )
        if phase == 2:
            if st.button("Approve local export", type="primary"):
                run(Command(resume=True))
        else:
            x, y, z = st.columns(3)
            x.download_button(
                "Download briefing",
                s["report"],
                "Briefing.md",
                "text/markdown",
                type="primary",
            )
            y.download_button(
                "Download evidence",
                json.dumps(profiles, ensure_ascii=False, indent=2),
                "Briefing.json",
                "application/json",
            )
            z.download_button("Printable HTML", render(s), "Briefing.html", "text/html")
