"""Shared look: colours, CSS and number formatting."""

from datetime import date

from frontend.api_client import get_setting


CSS = """
<style>
/* Soft colour behind the page gives the glass something to blur */
.stApp {
    background:
        radial-gradient(circle 13rem at 9% 24%, rgba(38,190,152,.62), rgba(38,190,152,.22) 60%, transparent 100%),
        radial-gradient(circle 17rem at 88% 20%, rgba(92,112,255,.55), rgba(92,112,255,.18) 60%, transparent 100%),
        radial-gradient(circle 12rem at 76% 72%, rgba(196,92,190,.42), rgba(196,92,190,.14) 60%, transparent 100%),
        radial-gradient(circle 19rem at 20% 92%, rgba(40,130,200,.40), rgba(40,130,200,.12) 60%, transparent 100%),
        #080D13;
    background-attachment: fixed;
}
header[data-testid="stHeader"] {
    background: rgba(9,14,20,.45);
    backdrop-filter: blur(22px) saturate(170%);
    -webkit-backdrop-filter: blur(22px) saturate(170%);
    border-bottom: 1px solid rgba(255,255,255,.08);
}
.block-container {
    max-width: 80rem;
    padding-top: 5rem;
}
h1 {
    font-size: 1.85rem !important;
    font-weight: 600 !important;
    letter-spacing: -0.01em;
}
h3 {
    font-size: 1.05rem !important;
    font-weight: 600 !important;
    margin-top: 1.25rem;
}

/* The glass surface, shared by every panel */
.sheet, .hero, [data-testid="stForm"], [class*="st-key-glass"], [data-testid="stExpander"] details,
div[role="dialog"], [data-testid="stMetric"] {
    background: linear-gradient(145deg, rgba(255,255,255,.11), rgba(255,255,255,.035) 45%, rgba(255,255,255,.06)) !important;
    backdrop-filter: blur(26px) saturate(180%);
    -webkit-backdrop-filter: blur(26px) saturate(180%);
    border: 1px solid rgba(255,255,255,.13) !important;
    border-radius: 22px !important;
    box-shadow:
        inset 0 1px 0 rgba(255,255,255,.22),
        inset 0 -1px 0 rgba(255,255,255,.05),
        0 18px 40px rgba(0,0,0,.35);
}
.sheet { padding: .35rem 1.4rem; }
.hero { padding: 1.5rem 1.75rem 1.4rem; }
[class*="st-key-glass"] { padding: 1.25rem 1.4rem; }
[data-testid="stMetric"] { padding: 1rem 1.25rem; }
[data-testid="stBaseButton-secondary"] {
    background: rgba(255,255,255,.07);
    border: 1px solid rgba(255,255,255,.14);
    border-radius: 999px;
    box-shadow: inset 0 1px 0 rgba(255,255,255,.18);
}
[data-testid="stBaseButton-secondary"]:hover {
    background: rgba(255,255,255,.14);
}
[data-testid^="stButton-primary"],
[data-testid^="stBaseButton-primary"] {
    border-radius: 999px;
    background: #1F9378 !important;
    border: 1px solid rgba(255,255,255,.28) !important;
    color: #fff;
    box-shadow:
        inset 0 1px 0 rgba(255,255,255,.30),
        0 8px 22px rgba(27,127,104,.35);
}
[data-testid^="stButton-primary"]:hover,
[data-testid^="stBaseButton-primary"]:hover {
    background: #0E7A5F !important;
    box-shadow:
        inset 0 1px 0 rgba(255,255,255,.30),
        0 12px 30px rgba(27,127,104,.45);
}

/* Money display */
.total {
    font-size: clamp(2.5rem, 8vw, 4rem);
    font-weight: 600;
    line-height: 1.1;
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
}
.sub, .muted { color: #9FB0BA; }
.split {
    display: flex;
    height: 18px;
    margin: 1.25rem 0 .75rem;
    border-radius: 99px;
    overflow: hidden;
    background: rgba(255,255,255,.08);
}
.paid { background: #2FB391; }
.planned { background: repeating-linear-gradient(135deg, #E0A23C 0 3px, #6E5326 3px 7px); }

/* Responsive design */
@media (max-width: 768px) {
    .block-container {
        padding-top: 3rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
    h1 {
        font-size: 1.5rem !important;
    }
}
</style>
"""


def money(value) -> str:
    """Format amount with currency symbol from settings."""
    try:
        symbol, _ = get_setting("currency") or ("₹", None)
    except Exception:
        symbol = "₹"
    symbol = symbol or "₹"
    try:
        whole, paise = f"{float(value):.2f}".split(".")
    except (ValueError, TypeError):
        return f"{symbol}0.00"
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return symbol + ",".join(groups + [tail]) + "." + paise


def nice_date(iso: str) -> str:
    """Format date according to user settings."""
    try:
        fmt, _ = get_setting("date_format") or ("DD/MM/YYYY", None)
    except Exception:
        fmt = "DD/MM/YYYY"
    fmt = fmt or "DD/MM/YYYY"
    py_fmt = fmt.replace("YYYY", "%Y").replace("MM", "%m").replace("DD", "%d")
    try:
        return date.fromisoformat(iso).strftime(py_fmt)
    except (ValueError, TypeError):
        return iso


def month_name(month_str: str) -> str:
    """Format YYYY-MM into a short month name like 'Dec 2026'."""
    try:
        return date.fromisoformat(month_str + "-01").strftime("%b %Y")
    except (ValueError, TypeError):
        return month_str


def money_raw(value) -> float:
    """Return raw float value for calculations."""
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0
