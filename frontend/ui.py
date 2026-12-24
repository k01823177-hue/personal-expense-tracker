"""Shared look: colours, CSS and number formatting."""

from datetime import date

from frontend.api_client import get_setting

CSS = """
<style>
/* Soft colour behind the page gives the glass something to blur */
.stApp { background:
    radial-gradient(circle 13rem at 9% 24%, rgba(38,190,152,.62), rgba(38,190,152,.22) 60%, transparent 100%),
    radial-gradient(circle 17rem at 88% 20%, rgba(92,112,255,.55), rgba(92,112,255,.18) 60%, transparent 100%),
    radial-gradient(circle 12rem at 76% 72%, rgba(196,92,190,.42), rgba(196,92,190,.14) 60%, transparent 100%),
    radial-gradient(circle 19rem at 20% 92%, rgba(40,130,200,.40), rgba(40,130,200,.12) 60%, transparent 100%),
    #080D13;
    background-attachment: fixed; }
header[data-testid="stHeader"] { background: rgba(9,14,20,.45);
    backdrop-filter: blur(22px) saturate(170%); -webkit-backdrop-filter: blur(22px) saturate(170%);
    border-bottom: 1px solid rgba(255,255,255,.08); }
.block-container { max-width: 60rem; padding-top: 5rem; }
h1 { font-size: 1.85rem !important; font-weight: 600 !important; letter-spacing: -0.01em; }
h3 { font-size: 1.05rem !important; font-weight: 600 !important; margin-top: 1.25rem; }

/* The glass surface, shared by every panel */
.sheet, .hero, [data-testid="stForm"], [class*="st-key-glass"], [data-testid="stExpander"] details,
div[role="dialog"], [data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(255,255,255,.11), rgba(255,255,255,.035) 45%, rgba(255,255,255,.06)) !important;
    backdrop-filter: blur(26px) saturate(180%); -webkit-backdrop-filter: blur(26px) saturate(180%);
    border: 1px solid rgba(255,255,255,.13) !important; border-radius: 22px !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,.22), inset 0 -1px 0 rgba(255,255,255,.05),
                0 18px 40px rgba(0,0,0,.35); }
.sheet { padding: .35rem 1.4rem; }
.hero { padding: 1.5rem 1.75rem 1.4rem; }
[class*="st-key-glass"] { padding: 1.25rem 1.4rem; }
[data-testid="stMetric"] { padding: 1rem 1.25rem; }
[data-testid="stBaseButton-secondary"] { background: rgba(255,255,255,.07);
    border: 1px solid rgba(255,255,255,.14); border-radius: 999px;
    box-shadow: inset 0 1px 0 rgba(255,255,255,.18); }
[data-testid="stBaseButton-secondary"]:hover { background: rgba(255,255,255,.14); }
[data-testid^="stBaseButton-primary"] { border-radius: 999px; background: #1F9378 !important;
    border: 1px solid rgba(255,255,255,.28) !important; color: #fff;
    box-shadow: inset 0 1px 0 rgba(255,255,255,.30), 0 8px 22px rgba(27,127,104,.35); }

.total { font-size: clamp(2.5rem, 8vw, 4rem); font-weight: 600; line-height: 1.1;
         letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }
.sub, .muted { color: #9FB0BA; }
.split { display: flex; height: 18px; margin: 1.25rem 0 .75rem; border-radius: 99px;
         overflow: hidden; background: rgba(255,255,255,.08); }
.paid { background: #2FB391; }
.planned { background: repeating-linear-gradient(135deg, #E0A23C 0 3px, #6E5326 3px 7px); }
.key { display: flex; gap: 2rem; flex-wrap: wrap; font-variant-numeric: tabular-nums; }
.key i { display: inline-block; width: 12px; height: 12px; margin-right: .4rem; border-radius: 3px; }
.row { display: grid; grid-template-columns: 7rem 1fr 7rem 7rem; gap: 1rem; align-items: center;
       padding: .75rem 0; border-bottom: 1px solid rgba(255,255,255,.09); font-variant-numeric: tabular-nums; }
.row:last-child { border-bottom: 0; }
.row.head { color: #9FB0BA; font-size: .875rem; }
.num { text-align: right; }
.bar { display: flex; height: 10px; border-radius: 99px; overflow: hidden; }
.recent { grid-template-columns: 6rem 1fr 5rem 7rem; }
.foot { color: #9FB0BA; font-size: .8rem; margin-top: 3rem; padding-top: .75rem;
        border-top: 1px solid rgba(255,255,255,.1); }
/* Keep the calculator keys in four columns, also on a phone */
.st-key-glass_calc [data-testid="stHorizontalBlock"] { flex-wrap: nowrap; }
.st-key-glass_calc [data-testid="stColumn"] { min-width: 0 !important; }
.st-key-glass_calc input { font-size: 1.6rem; text-align: right; }
.st-key-glass_calc input::placeholder { font-size: 1rem; }
@media (max-width: 600px) {
  .row { grid-template-columns: 1fr 1fr 1fr; }
  .row .bar { display: none; }
  .row.head span:nth-child(2) { display: none; }
  .recent { grid-template-columns: 1fr auto; }
}
</style>
"""


def money(value) -> str:
    """Format amount with currency symbol from settings."""
    symbol, _ = get_setting("currency") or ("₹", None)
    symbol = symbol or "₹"
    whole, paise = f"{float(value):.2f}".split(".")
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return symbol + ",".join(groups + [tail]) + "." + paise


def nice_date(iso: str) -> str:
    fmt, _ = get_setting("date_format") or ("DD/MM/YYYY", None)
    fmt = fmt or "DD/MM/YYYY"
    py_fmt = fmt.replace("YYYY", "%Y").replace("MM", "%m").replace("DD", "%d")
    return date.fromisoformat(iso).strftime(py_fmt)


def month_name(key: str) -> str:
    return date.fromisoformat(key + "-01").strftime("%B %Y")
