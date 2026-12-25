"""Calculator: work out a total, then use it as an expense amount."""

import streamlit as st

from frontend.calc import calculate
from frontend.ui import money

KEYS = [
    ["(", ")", "⌫", "÷"],
    ["7", "8", "9", "×"],
    ["4", "5", "6", "−"],
    ["1", "2", "3", "+"],
    ["C", "0", ".", "="],
]


def press(key: str):
    text = st.session_state.get("sum", "")
    st.session_state.pop("sum_error", None)
    if key == "C":
        text = ""
    elif key == "⌫":
        text = text[:-1]
    elif key == "=":
        try:
            text = f"{calculate(text):.2f}".rstrip("0").rstrip(".")
        except ValueError as problem:
            st.session_state["sum_error"] = str(problem)
    else:
        text += key
    st.session_state["sum"] = text


def render():
    st.markdown(
        '<h1>Calculator <span class="accent">Tool</span></h1>',
        unsafe_allow_html=True,
    )
    _, middle, _ = st.columns([1, 2, 1])
    with middle, st.container(key="glass_calc"):
        st.markdown('<div class="section-label">Enter a sum</div>', unsafe_allow_html=True)
        st.text_input("Sum", key="sum", placeholder="For example: 120+45*2")

        # Handle key press from HTML button click via query params
        params = st.query_params
        if "key" in params:
            key = params["key"]
            st.query_params.clear()
            press(key)

        # Render calculator keypad as HTML buttons for full styling control
        st.markdown('<div class="calc-keypad">', unsafe_allow_html=True)
        for row in KEYS:
            cols_html = ""
            for key in row:
                btn_class = "calc-btn-primary" if key == "=" else "calc-btn-secondary"
                onclick = "window.location.href = window.location.pathname + '?key=' + encodeURIComponent('" + key + "')"
                cols_html += '<button class="calc-btn ' + btn_class + '" onclick="' + onclick + '">' + key + '</button>'
            st.markdown('<div class="calc-row">' + cols_html + '</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Inline CSS for calculator buttons — full control over styling
        st.markdown("""
        <style>
        .calc-keypad {
            display: grid !important;
            grid-template-columns: repeat(4, 1fr) !important;
            gap: 0.5rem !important;
            width: 100% !important;
        }
        .calc-btn {
            width: 100% !important;
            padding: 0.6rem 0.7rem !important;
            font-size: 0.875rem !important;
            border-radius: 8px !important;
            border: none !important;
            cursor: pointer !important;
            background: rgba(255, 255, 255, 0.06) !important;
            color: #E2E8F0 !important;
            border: 1px solid rgba(255, 255, 255, 0.12) !important;
            box-sizing: border-box !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            text-align: center !important;
        }
        .calc-btn-secondary:hover {
            background: rgba(255, 255, 255, 0.12) !important;
        }
        .calc-btn-primary {
            background: linear-gradient(135deg, #22D3EE 0%, #10B981 100%) !important;
            color: #fff !important;
        }
        .calc-row {
            display: flex !important;
            gap: 0.5rem !important;
            width: 100% !important;
        }
        </style>
        """, unsafe_allow_html=True)

        if "sum_error" in st.session_state:
            st.error(st.session_state["sum_error"])
        if not st.session_state.get("sum"):
            return
        try:
            result = calculate(st.session_state["sum"])
        except ValueError:
            return
        st.markdown(
            f'<div style="margin-top:1.5rem;">'
            f'<span class="muted" style="font-size:0.875rem;">Answer</span><br>'
            f'<span class="total" style="font-size:2rem;">{money(result) if result >= 0 else result}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
        if result > 0 and st.button("Use as expense amount", use_container_width=True):
            st.session_state["prefill_amount"] = float(result)
            st.switch_page(st.session_state["add_page"])

