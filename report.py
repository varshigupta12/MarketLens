from html import escape
from engine import FIELDS, LABEL


def render(s):
    """Self-contained, printable copy. Escape all search and model text."""

    def block(row):
        link = escape(row["url"])
        source = f'<a href="{link}">Source ↗</a>' if link.startswith("https://") else ""
        return escape(row["text"]) + " " + source

    title = escape(s["company"] + " / " + s["market"])
    out = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{title}</title><style>
    body{{max-width:950px;margin:auto;padding:4vw;font:17px/1.5 system-ui;color:#302337;background:#fffcf9}}
    header{{background:#351c34;color:white;padding:2em;border-radius:15px}} h1{{line-height:1.15}}
    small,dt{{font-weight:bold;letter-spacing:.08em;text-transform:uppercase;color:#a73a10;font-size:13px}}
    header small{{color:#ffac79}}dd{{margin:0 0 1em}}a{{color:#993515;font-size:14px}}
    section{{border-top:2px solid #ecdbcf;margin-top:2em;break-inside:avoid}}
    aside{{padding:1em;background:#f5eae1;border-left:4px solid #cb470d}}h2{{margin-bottom:4px}}
    @media print{{body{{font-size:11pt;padding:0}}header{{color:black;padding:0}}}}
    </style><header><small>MarketLens AI &nbsp; / &nbsp; Competitive intelligence</small>
    <h1>{title}</h1>{escape(s["report"].splitlines()[2])}</header>"""
    if s["base"]:
        out += (
            "<h2>Compare support on the same workload</h2><p>"
            + block(s["base"])
            + "</p><aside>Ask all three vendors to quote the same server, VM count, patching rights and support hours. A download price cannot establish the cost of production support.</aside>"
        )
    for n, p in s["profiles"].items():
        out += f"<section><h2>{escape(n)}</h2><small>{p['coverage']} of 4 fields sourced</small><dl>"
        for k in FIELDS:
            out += "<dt>" + LABEL[k] + "</dt><dd>" + block(p[k]) + "</dd>"
        out += (
            "</dl><aside><strong>Next step</strong> &nbsp; "
            + escape(p["action"])
            + "</aside></section>"
        )
    return (
        out
        + "<p>Coverage counts sourced fields. Verify terms and dates directly before procurement.</p></html>"
    )
