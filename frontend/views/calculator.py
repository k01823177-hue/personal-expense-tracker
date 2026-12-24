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
    st.title("Calculator")
    _, middle, _ = st.columns([1, 2, 1])
    with middle, st.container(key="glass_calc"):
        st.text_input("Sum", key="sum", placeholder="For example: 120+45*2")
        for row in KEYS:
            for column, key in zip(st.columns(4), row):
                column.button(
                    key,
                    key=f"key_{key}",
                    on_click=press,
                    args=(key,),
                    type="primary" if key == "=" else "secondary",
                    use_container_width=True,
                )

        if "sum_error" in st.session_state:
            st.error(st.session_state["sum_error"])
            return
        if not st.session_state.get("sum"):
            return
        try:
            result = calculate(st.session_state["sum"])
        except ValueError:
            return
        st.markdown(f"Answer: **{money(result) if result >= 0 else result}**")
        if result > 0 and st.button("Use as expense amount", use_container_width=True):
            st.session_state["prefill_amount"] = float(result)
            st.switch_page(st.session_state["add_page"])
