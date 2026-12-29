"""The web page of the app, made with Streamlit. Start it with: streamlit run app.py"""

import re
import threading

import streamlit as st
from streamlit.runtime.scriptrunner import add_script_run_ctx, get_script_run_ctx

from pdf_export import make_pdf
from research_agent import (
    DEPTHS,
    AllModelsBusyError,
    InvalidKeyError,
    run_research,
)

EXAMPLES = [
    "AI in healthcare",
    "Solar energy in South Asia",
    "Is remote work here to stay?",
]

DEPTH_HELP = {
    "Quick": "About 500 words",
    "Standard": "About 1,000 words",
    "Deep": "About 1,600 words",
}

st.set_page_config(page_title="AI Research Agent", page_icon=":material/menu_book:")

# A little CSS for things the theme file (.streamlit/config.toml) cannot do.
st.html(
    """
    <style>
      .block-container { max-width: 760px; padding-top: 4rem; }
      h1 { letter-spacing: -0.02em; text-wrap: balance; }
      .stMarkdown p, .stMarkdown li { line-height: 1.7; }
      .stButton button, .stFormSubmitButton button, .stDownloadButton button {
        min-height: 2.75rem;
      }
    </style>
    """
)


def get_api_key():
    """Read the Gemini key from Streamlit secrets."""
    try:
        return st.secrets["GEMINI_API_KEY"].strip()
    except (KeyError, FileNotFoundError):
        return ""


def use_example(text):
    st.session_state.topic = text


def show_past_report(index):
    st.session_state.current = index


def file_name(topic):
    """Turn a topic into a safe file name."""
    name = re.sub(r"[^\w]+", "-", topic.lower()).strip("-")
    return f"{name[:50] or 'report'}.pdf"


@st.cache_data(show_spinner=False, max_entries=50)
def report_pdf(text):
    """Make the PDF once and remember it, so the page stays fast."""
    return make_pdf(text)


def make_step_writer(status):
    """CrewAI can run the search tool in another thread.
    This connects that thread to the page, so live updates show up."""
    page = get_script_run_ctx()

    def write_step(text):
        add_script_run_ctx(threading.current_thread(), page)
        status.update(label=text)
        status.text(text)

    return write_step


# Memory for this visitor. It is empty again when they reload the page.
st.session_state.setdefault("reports", [])
st.session_state.setdefault("current", None)

api_key = get_api_key()

# ---------- Sidebar: past reports ----------
with st.sidebar:
    st.subheader("Your reports")
    if not st.session_state.reports:
        st.caption("Finished reports appear here until you close or reload the page.")
    for number, past in reversed(list(enumerate(st.session_state.reports))):
        st.button(
            past["topic"][:60],
            key=f"past_{number}",
            on_click=show_past_report,
            args=(number,),
            width="stretch",
        )

# ---------- Top of the page ----------
st.title("What do you want to research?")
st.write("Give a topic. The agent searches the web and writes a report with sources.")

if not api_key:
    st.warning(
        "The Gemini API key is missing. Add GEMINI_API_KEY to your Streamlit secrets. "
        "The README explains how.",
        icon=":material/key:",
    )

# ---------- Form ----------
with st.form("research_form"):
    topic = st.text_area(
        "Topic",
        key="topic",
        placeholder="For example: the future of electric cars in Pakistan",
        max_chars=300,
        height=100,
    )
    depth = st.radio(
        "Report length",
        list(DEPTHS),
        index=1,
        captions=[DEPTH_HELP[name] for name in DEPTHS],
        horizontal=True,
    )
    submitted = st.form_submit_button(
        "Write report", type="primary", width="stretch", disabled=not api_key
    )

if not st.session_state.reports:
    st.caption("Or start with an example")
    for column, example in zip(st.columns(len(EXAMPLES)), EXAMPLES):
        column.button(example, on_click=use_example, args=(example,), width="stretch")

# ---------- Run the agent ----------
if submitted:
    topic = topic.strip()
    if len(topic) < 3:
        st.warning("Type a topic first.", icon=":material/edit:")
        st.stop()

    status = st.status("Starting", expanded=True)
    try:
        result = run_research(topic, depth, api_key, make_step_writer(status))
    except InvalidKeyError:
        status.update(label="Stopped", state="error")
        st.error("Google did not accept the API key. Check GEMINI_API_KEY in your secrets.")
        st.stop()
    except AllModelsBusyError:
        status.update(label="Stopped", state="error")
        st.error(
            "All free Gemini models are at their limit right now. "
            "Wait a minute and try again. Daily limits reset at midnight Pacific time."
        )
        st.stop()
    except Exception as error:
        print(f"Research failed: {error!r}")  # You can read this in the app logs.
        status.update(label="Stopped", state="error")
        st.error("The report could not be finished. Try again, or change the topic a little.")
        st.stop()

    st.session_state.reports.append({"topic": topic, **result})
    st.session_state.current = len(st.session_state.reports) - 1
    st.rerun()

# ---------- Show the report ----------
if st.session_state.current is not None:
    report = st.session_state.reports[st.session_state.current]
    st.divider()

    report_tab, sources_tab = st.tabs(["Report", f"Pages found ({len(report['sources'])})"])
    with report_tab:
        # "\$" stops Streamlit from reading dollar prices as math formulas.
        st.markdown(report["report"].replace("$", "\\$"))
    with sources_tab:
        st.caption("Every page the agent found in its searches.")
        for url, title in report["sources"].items():
            st.link_button(title[:90], url, width="stretch")

    st.download_button(
        "Download PDF",
        report_pdf(report["report"]),
        file_name=file_name(report["topic"]),
        mime="application/pdf",
        icon=":material/download:",
        on_click="ignore",
    )
    st.caption(f"Written by {report['model']}. AI can make mistakes, so check important facts.")
