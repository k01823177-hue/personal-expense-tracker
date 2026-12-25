"""Shared look: colours, CSS glass theme, money formatting."""

from datetime import date

from frontend.api_client import get_setting


CSS = """
<style>
/* ============================================================================
   DESIGN SYSTEM — Personal Expense Tracker
   Sophisticated dark glass with refined hierarchy, typography, and motion
   ============================================================================ */

/* Page background: deep base with subtle atmospheric glows */
.stApp {
    background:
        radial-gradient(circle 14rem at 10% 20%, rgba(34, 211, 238, 0.16), rgba(34, 211, 238, 0.06) 55%, transparent 100%),
        radial-gradient(circle 16rem at 90% 15%, rgba(16, 185, 129, 0.14), rgba(16, 185, 129, 0.05) 55%, transparent 100%),
        radial-gradient(circle 12rem at 50% 85%, rgba(234, 179, 8, 0.10), rgba(234, 179, 8, 0.04) 55%, transparent 100%),
        #0B1016;
    background-attachment: fixed;
    color: #E2E8F0;
}

/* Header: translucent, blurred, thin separator */
header[data-testid="stHeader"] {
    background: rgba(11, 16, 22, 0.55) !important;
    backdrop-filter: blur(24px) saturate(180%) !important;
    -webkit-backdrop-filter: blur(24px) saturate(180%) !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06) !important;
}

/* Main container: generous width, comfortable padding */
.block-container {
    max-width: 88rem;
    padding-top: 4.5rem;
    padding-left: 2rem;
    padding-right: 2rem;
}

/* Typography */
h1 {
    font-size: 2rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em;
    color: #F8FAFC !important;
    margin-bottom: 0.25rem !important;
}
h1 .accent {
    color: #22D3EE;
    background: linear-gradient(135deg, #22D3EE, #10B981);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
h2 {
    font-size: 1.35rem !important;
    font-weight: 600 !important;
    letter-spacing: -0.01em;
    color: #F1F5F9 !important;
    margin-top: 1.75rem !important;
    margin-bottom: 1rem !important;
}
h3 {
    font-size: 1.05rem !important;
    font-weight: 600 !important;
    letter-spacing: 0;
    color: #CBD5E1 !important;
    margin-top: 1.25rem !important;
    margin-bottom: 0.75rem !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    font-size: 0.8rem !important;
}

/* Section label helper */
.section-label {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #64748B;
    margin-bottom: 0.75rem;
    display: block;
}

/* ===== GLASS CARDS ===== */

.glass {
    background: linear-gradient(145deg,
        rgba(255, 255, 255, 0.07),
        rgba(255, 255, 255, 0.025) 50%,
        rgba(255, 255, 255, 0.05)) !important;
    backdrop-filter: blur(28px) saturate(200%) !important;
    -webkit-backdrop-filter: blur(28px) saturate(200%) !important;
    border: 1px solid rgba(255, 255, 255, 0.10) !important;
    border-radius: 20px !important;
    box-shadow:
        0 20px 25px -5px rgba(0, 0, 0, 0.30),
        0 10px 10px -5px rgba(0, 0, 0, 0.20),
        inset 0 1px 0 rgba(255, 255, 255, 0.15) !important;
    transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
}
.glass:hover {
    border-color: rgba(255, 255, 255, 0.18) !important;
    box-shadow:
        0 25px 30px -5px rgba(0, 0, 0, 0.35),
        0 10px 15px -5px rgba(0, 0, 0, 0.22),
        inset 0 1px 0 rgba(255, 255, 255, 0.20) !important;
}

.sheet, .hero, [data-testid="stForm"], [class*="st-key-glass"],
[data-testid="stExpander"] details, div[role="dialog"], [data-testid="stMetric"] {
    background: linear-gradient(145deg,
        rgba(255, 255, 255, 0.06),
        rgba(255, 255, 255, 0.02) 50%,
        rgba(255, 255, 255, 0.04)) !important;
    backdrop-filter: blur(28px) saturate(200%) !important;
    -webkit-backdrop-filter: blur(28px) saturate(200%) !important;
    border: 1px solid rgba(255, 255, 255, 0.09) !important;
    border-radius: 20px !important;
    box-shadow:
        0 20px 25px -5px rgba(0, 0, 0, 0.30),
        0 8px 10px -5px rgba(0, 0, 0, 0.20),
        inset 0 1px 0 rgba(255, 255, 255, 0.12) !important;
}
.sheet { padding: 1.25rem 1.75rem; }
.hero { padding: 2rem 2.25rem 1.75rem; }
[class*="st-key-glass"] { padding: 1.5rem 1.75rem; }
[data-testid="stMetric"] { padding: 1.25rem 1.5rem; }

/* ===== METRIC CARDS ===== */

[data-testid="stMetric"] > div {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}
.metric-label {
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #94A3B8;
    margin-bottom: 0.5rem;
    display: block;
}
.metric-value {
    font-size: 2rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #F8FAFC;
    font-variant-numeric: tabular-nums;
    line-height: 1.1;
}
.metric-change {
    font-size: 0.8rem;
    font-weight: 500;
    margin-top: 0.35rem;
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
}
.metric-change.up { color: #10B981; }
.metric-change.down { color: #EF4444; }

/* ===== BUTTONS ===== */

[data-testid="stBaseButton-secondary"],
.stButton > button[kind="secondary"] {
    background: rgba(255, 255, 255, 0.06) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 10px !important;
    color: #E2E8F0 !important;
    font-weight: 500 !important;
    font-size: 0.875rem !important;
    padding: 0.6rem 1.1rem !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.12) !important;
    transition: all 0.2s ease !important;
}
[data-testid="stBaseButton-secondary"]:hover,
.stButton > button[kind="secondary"]:hover {
    background: rgba(255, 255, 255, 0.12) !important;
    border-color: rgba(255, 255, 255, 0.22) !important;
    color: #F8FAFC !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25) !important;
}

[data-testid^="stButton-primary"],
[data-testid^="stBaseButton-primary"],
.stButton > button[kind="primary"] {
    border-radius: 10px !important;
    background: linear-gradient(135deg, #22D3EE 0%, #10B981 100%) !important;
    border: none !important;
    color: #fff !important;
    font-weight: 600 !important;
    font-size: 0.875rem !important;
    padding: 0.65rem 1.25rem !important;
    box-shadow:
        0 10px 15px -3px rgba(16, 185, 129, 0.35),
        inset 0 1px 0 rgba(255, 255, 255, 0.25) !important;
    transition: all 0.25s ease !important;
}
[data-testid^="stButton-primary"]:hover,
[data-testid^="stBaseButton-primary"]:hover,
.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #06B6D4 0%, #059669 100%) !important;
    transform: translateY(-2px);
    box-shadow:
        0 20px 25px -5px rgba(16, 185, 129, 0.45),
        inset 0 1px 0 rgba(255, 255, 255, 0.30) !important;
}

/* Ghost button — subtle, for secondary actions */
.ghost-btn {
    background: rgba(255, 255, 255, 0.04) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 8px !important;
    color: #94A3B8 !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
    padding: 0.5rem 0.9rem !important;
    transition: all 0.2s ease !important;
    cursor: pointer;
}
.ghost-btn:hover {
    background: rgba(255, 255, 255, 0.08) !important;
    border-color: rgba(255, 255, 255, 0.16) !important;
    color: #E2E8F0 !important;
}

/* ===== FORM ELEMENTS ===== */

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
.stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div {
    background: rgba(255, 255, 255, 0.05) !important;
    border: 1px solid rgba(255, 255, 255, 0.10) !important;
    border-radius: 10px !important;
    color: #F8FAFC !important;
    transition: all 0.2s ease !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus,
[data-testid="stDateInput"] input:focus,
.stSelectbox div[data-baseweb="select"]:focus-within {
    border-color: #22D3EE !important;
    box-shadow: 0 0 0 3px rgba(34, 211, 238, 0.15) !important;
    outline: none !important;
}

/* Radio buttons */
[data-testid="stRadio"] > div {
    gap: 0.75rem;
}
[data-testid="stRadio"] label {
    color: #CBD5E1 !important;
    font-size: 0.875rem !important;
    padding: 0.45rem 0.9rem !important;
    border-radius: 8px !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    background: rgba(255, 255, 255, 0.03) !important;
    transition: all 0.2s ease !important;
}
[data-testid="stRadio"] label:hover {
    border-color: rgba(255, 255, 255, 0.16) !important;
    background: rgba(255, 255, 255, 0.06) !important;
    color: #E2E8F0 !important;
}

/* Checkbox */
.stCheckbox > label {
    color: #CBD5E1 !important;
    font-size: 0.875rem !important;
}

/* Divider */
hr, [data-testid="stDivider"] {
    border: none;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    margin: 1.5rem 0;
}

/* ===== MONEY & DATES ===== */

.total {
    font-size: clamp(2.25rem, 7vw, 3.5rem);
    font-weight: 700;
    line-height: 1.05;
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
    color: #F8FAFC;
}
.sub, .muted { color: #94A3B8; }

/* Status badges */
.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.25rem 0.7rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.02em;
    text-transform: uppercase;
}
.status-paid {
    background: rgba(16, 185, 129, 0.12);
    color: #6EE7B7;
    border: 1px solid rgba(16, 185, 129, 0.25);
}
.status-planned {
    background: rgba(234, 179, 8, 0.12);
    color: #FCD34D;
    border: 1px solid rgba(234, 179, 8, 0.25);
}

/* Split bar — paid vs planned */
.split {
    display: flex;
    height: 10px;
    margin: 1rem 0 0.5rem;
    border-radius: 99px;
    overflow: hidden;
    background: rgba(255, 255, 255, 0.06);
}
.paid { background: #10B981; }
.planned { background: repeating-linear-gradient(135deg, #F59E0B 0 3px, #92400E 3px 7px); }

/* ===== TABLES & LISTS ===== */

.recent-row {
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 0.75rem 1rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    transition: background 0.2s ease;
}
.recent-row:last-child { border-bottom: none; }
.recent-row:hover {
    background: rgba(255, 255, 255, 0.03);
    border-radius: 10px;
}
.recent-date {
    font-size: 0.8rem;
    color: #64748B;
    font-variant-numeric: tabular-nums;
    min-width: 7rem;
}
.recent-title {
    flex: 1;
    color: #E2E8F0;
    font-weight: 500;
}
.recent-category {
    font-size: 0.8rem;
    color: #94A3B8;
    min-width: 6rem;
}
.recent-status {
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    min-width: 5rem;
}
.recent-amount {
    font-variant-numeric: tabular-nums;
    font-weight: 600;
    color: #F8FAFC;
    min-width: 5rem;
    text-align: right;
}

/* ===== ALERTS & TOASTS ===== */

[data-testid="stAlert"] {
    background: rgba(255, 255, 255, 0.05) !important;
    border: 1px solid rgba(255, 255, 255, 0.10) !important;
    border-radius: 12px !important;
    color: #E2E8F0 !important;
    backdrop-filter: blur(16px) !important;
}
[data-testid="stAlert"][kind="error"] {
    border-left: 3px solid #EF4444 !important;
}
[data-testid="stAlert"][kind="success"] {
    border-left: 3px solid #10B981 !important;
}
[data-testid="stAlert"][kind="warning"] {
    border-left: 3px solid #F59E0B !important;
}
[data-testid="stAlert"][kind="info"] {
    border-left: 3px solid #22D3EE !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: rgba(255, 255, 255, 0.04) !important;
    border: 2px dashed rgba(255, 255, 255, 0.12) !important;
    border-radius: 14px !important;
    padding: 1.5rem !important;
    transition: all 0.2s ease !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: rgba(34, 211, 238, 0.4) !important;
    background: rgba(255, 255, 255, 0.07) !important;
}

/* Download button */
[data-testid="stDownloadButton"] button {
    background: rgba(255, 255, 255, 0.06) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 10px !important;
    color: #E2E8F0 !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
}
[data-testid="stDownloadButton"] button:hover {
    border-color: #22D3EE !important;
    color: #22D3EE !important;
}

/* ===== CALCULATOR KEYPAD ===== */

[data-testid="stKey-glass_calc"] {
    overflow: hidden !important;
    border-radius: 20px !important;
}

[data-testid="stKey-glass_calc"] [data-testid="stButton"] button {
    box-sizing: border-box !important;
    width: 100% !important;
    max-width: 100% !important;
    overflow: hidden !important;
    text-overflow: ellipsis !important;
    white-space: nowrap !important;
    padding: 0.6rem 0.7rem !important;
    font-size: 0.875rem !important;
    border-radius: 8px !important;
    margin: 0 !important;
}

/* Primary (=) button: same padding as secondary to prevent overflow */
[data-testid="stKey-glass_calc"] [data-testid^="stButton-primary"] button,
[data-testid="stKey-glass_calc"] .stButton > button[kind="primary"] {
    padding: 0.6rem 0.7rem !important;
    border-radius: 8px !important;
}

/* ===== PROJECT MENU / TOP NAVIGATION ===== */

/* Navigation container wrapper */
div[data-testid="stSidebarNav"] {
    background: rgba(255, 255, 255, 0.04) !important;
    backdrop-filter: blur(20px) saturate(160%) !important;
    -webkit-backdrop-filter: blur(20px) saturate(160%) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 14px !important;
    padding: 0.75rem !important;
    margin: 0.5rem 1rem 1.5rem 1rem !important;
}

/* Navigation links */
a[data-testid="stSidebarNavLink"] {
    background: transparent !important;
    border: none !important;
    border-radius: 8px !important;
    color: #94A3B8 !important;
    font-weight: 500 !important;
    font-size: 0.875rem !important;
    padding: 0.6rem 1rem !important;
    transition: all 0.2s ease !important;
    margin: 0 0.25rem !important;
    display: block !important;
    text-align: left !important;
}

a[data-testid="stSidebarNavLink"]:hover {
    background: rgba(255, 255, 255, 0.06) !important;
    color: #E2E8F0 !important;
}

/* Active navigation link */
a[data-testid="stSidebarNavLink"][aria-current="page"],
a[data-testid="stSidebarNavLink"].active,
.st-emotion-cache-1b8efss {
    background: linear-gradient(135deg, #22D3EE 0%, #10B981 100%) !important;
    color: #fff !important;
    box-shadow: 0 4px 12px -2px rgba(16, 185, 129, 0.35) !important;
}

/* ===== RESPONSIVE ===== */

@media (max-width: 768px) {
    .block-container {
        padding-top: 3rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
    h1 {
        font-size: 1.5rem !important;
    }
    .sheet, .hero, .glass {
        padding: 1rem !important;
    }
    [data-testid="stMetric"] { padding: 1rem !important; }
    .metric-value { font-size: 1.5rem; }
}

/* Hide Streamlit branding */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
.stDeployButton { visibility: hidden; }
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
