"""AI Code Debugging Agent - Streamlit + Groq.
Run: streamlit run app.py
"""
import base64
import os
import random

import streamlit as st
from groq import Groq

APP_NAME = "AI Code Debugging Agent"
MODEL = "openai/gpt-oss-120b"
PINK, ORANGE, TEAL = "#ff7aa2", "#ffb566", "#4fd1c5"
PAGES = ["🏠 Home", "🔧 Debug Code", "🔍 Explain Code", "⚡ Optimize Code",
         "🎯 Bug Hunt", "💬 AI Assistant", "🕘 Debugging History", "ℹ️ About"]

st.set_page_config(page_title=APP_NAME, page_icon="🐞", layout="wide")
st.session_state.setdefault("history", [])
st.session_state.setdefault("chat", [])


# ---------- style ----------
def side_art(items):
    texts = "".join(
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'font-family="monospace" font-weight="700">{symbol}</text>'
        for symbol, x, y, size, color in items)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="640">'
           f"{texts}</svg>")
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


left = side_art([("{ }", 18, 90, 34, PINK), ("🐞", 40, 200, 34, PINK),
                 ("&lt;/&gt;", 12, 330, 28, TEAL), (";", 55, 440, 60, ORANGE),
                 ("[ ]", 20, 560, 30, TEAL)])
right = side_art([("( )", 30, 110, 32, TEAL), ("!=", 35, 240, 32, ORANGE),
                  ("🔍", 30, 350, 32, TEAL), ("//", 40, 460, 40, PINK),
                  ("🐞", 25, 580, 34, PINK)])

st.markdown(f"""
<style>
[data-testid="stMain"] {{
    background-image: url("{left}"), url("{right}");
    background-repeat: no-repeat;
    background-position: left 8px center, right 8px center;
}}
[data-testid="stMainBlockContainer"] {{
    max-width: 1100px; padding-left: 7.5rem; padding-right: 7.5rem;
}}
.hero h1 {{ font-size: 3.6rem; line-height: 1.1; }}
.hero p {{ font-size: 1.15rem; }}
.code {{ background: #100b2b; color: #fff; border: 2px solid {TEAL};
    border-radius: 22px; box-shadow: 12px 12px 0 {PINK}; padding: 24px;
    font-family: monospace; white-space: pre; overflow-x: auto; line-height: 2; }}
.bad {{ background: #5a1f45; text-decoration: line-through; }}
.good {{ background: #134a4a; }}
[class*="st-key-card"] {{ height: 100%; min-height: 230px; }}
[class*="st-key-card"] h3 {{ font-size: 1.3rem; white-space: nowrap; }}
@media (max-width: 900px) {{
    [data-testid="stMain"] {{ background-image: none; }}
    [data-testid="stMainBlockContainer"] {{ padding-left: 1rem; padding-right: 1rem; }}
    [class*="st-key-card"] h3 {{ white-space: normal; }}
}}
</style>
""", unsafe_allow_html=True)


# ---------- helpers ----------
def get_key():
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        key = ""
    return key or os.getenv("GROQ_API_KEY", "") or st.session_state.get("api_key", "")


def ask_ai(messages):
    key = get_key()
    if not key:
        st.error("Add your Groq API key in the sidebar first.")
        return None
    system = (f"You are {APP_NAME}, a friendly programming mentor. "
              f"Reply in {st.session_state.language}. Use code blocks for code.")
    try:
        with st.spinner("Thinking..."):
            reply = Groq(api_key=key).chat.completions.create(
                model=MODEL,
                messages=[{"role": "system", "content": system}] + messages)
        return reply.choices[0].message.content
    except Exception as error:
        st.error(f"Groq request failed: {error}")
        return None


def go(page):
    st.session_state.page = page


# ---------- sidebar ----------
with st.sidebar:
    st.title(f"🐞 {APP_NAME}")
    page = st.radio("Menu", PAGES, key="page")
    st.selectbox("AI reply language", ["English", "Tamil", "Tanglish"], key="language")
    st.text_input("Groq API key", type="password", key="api_key",
                  help="Not needed if GROQ_API_KEY is already set.")
    st.caption("Don't paste passwords, API keys or personal data into your code.")


# ---------- pages ----------
def home():
    text, demo = st.columns([1, 1], gap="large")
    with text:
        st.markdown('<div class="hero"><h1>Squash bugs.<br>Learn why.</h1>'
                    "<p>Fix your code, chat with a mentor and train your eye "
                    "for bugs.</p></div>", unsafe_allow_html=True)
        st.button("🐞 Start debugging", type="primary", on_click=go, args=(PAGES[1],))
        st.button("🎯 Play Bug Hunt", on_click=go, args=(PAGES[4],))
    with demo:
        st.markdown('<div class="code">for (let i = 0;\n'
                    '<span class="bad">     i &lt;= nums.length;</span>\n'
                    '<span class="good">     i &lt; nums.length;</span>\n'
                    "     i++) {\n  console.log(nums[i]);\n}</div>",
                    unsafe_allow_html=True)
    st.write("")
    cards = [("🔧 Fix it", "Find errors and see the corrected code.", PAGES[1]),
             ("🔍 Understand it", "Walk through your code line by line.", PAGES[2]),
             ("⚡ Improve it", "Make it cleaner and faster.", PAGES[3])]
    for i, (col, (title, info, target)) in enumerate(zip(st.columns(3), cards)):
        with col, st.container(border=True, key=f"card{i}"):
            st.subheader(title)
            st.write(info)
            st.button(target[2:].strip(), key=f"open{i}", on_click=go,
                      args=(target,), use_container_width=True)


def code_tool(title, button, task):
    st.header(title)
    code = st.text_area("Paste your code", height=260, key=f"code_{button}")
    error = st.text_input("Error message (optional)", key=f"err_{button}")
    if st.button(button, type="primary"):
        if not code.strip():
            st.warning("Paste some code first.")
            return
        prompt = f"{task}\n\nCode:\n```\n{code}\n```\nError: {error or 'none given'}"
        answer = ask_ai([{"role": "user", "content": prompt}])
        if answer:
            st.markdown(answer)
            st.session_state.history.append((title, code, answer))


def bug_hunt():
    st.header("🎯 Bug Hunt")
    bugs = [
        ("for i in range(5)\n    print(i)", "Missing colon",
         ["Missing colon", "Wrong indentation", "Undefined variable"]),
        ("nums = [1, 2, 3]\nprint(nums[3])", "Index out of range",
         ["Type error", "Index out of range", "Missing bracket"]),
        ('age = "20"\nprint(age + 1)', "Adding text to a number",
         ["Name error", "Adding text to a number", "Missing colon"]),
    ]
    st.session_state.setdefault("bug", 0)
    code, right_answer, options = bugs[st.session_state.bug]
    st.code(code, language="python")
    choice = st.radio("What is the bug?", options, index=None,
                      key=f"hunt{st.session_state.bug}")
    if choice == right_answer:
        st.success("Correct!")
    elif choice:
        st.error("Not this one. Try again.")
    st.button("Next bug", on_click=lambda: st.session_state.update(
        bug=(st.session_state.bug + random.choice([1, 2])) % len(bugs)))


def assistant():
    st.header("💬 AI Assistant")
    for message in st.session_state.chat:
        st.chat_message(message["role"]).markdown(message["content"])
    question = st.chat_input("Ask a programming question")
    if question:
        st.chat_message("user").markdown(question)
        messages = st.session_state.chat + [{"role": "user", "content": question}]
        answer = ask_ai(messages)
        if answer:
            st.chat_message("assistant").markdown(answer)
            st.session_state.chat = messages + [{"role": "assistant", "content": answer}]


def history():
    st.header("🕘 Debugging History")
    if not st.session_state.history:
        st.info("Nothing yet. Debug, explain or optimize some code first.")
        return
    for number, (title, code, answer) in reversed(
            list(enumerate(st.session_state.history, 1))):
        with st.expander(f"{number}. {title}"):
            st.code(code)
            st.markdown(answer)
    st.button("Clear history", on_click=lambda: st.session_state.history.clear())


def about():
    st.header("ℹ️ About")
    st.write(f"{APP_NAME} is a programming chatbot built with Python, Streamlit "
             "and the Groq API. It debugs, explains and optimizes code.")


if page == PAGES[0]:
    home()
elif page == PAGES[1]:
    code_tool("🔧 Debug Code", "Debug",
              "Find the bugs, explain why each happens, and give the corrected code.")
elif page == PAGES[2]:
    code_tool("🔍 Explain Code", "Explain", "Explain this code line by line.")
elif page == PAGES[3]:
    code_tool("⚡ Optimize Code", "Optimize",
              "Make this code cleaner and faster, and explain the changes.")
elif page == PAGES[4]:
    bug_hunt()
elif page == PAGES[5]:
    assistant()
elif page == PAGES[6]:
    history()
else:
    about()
