import os
import io
import textwrap
import requests
import streamlit as st

# Optional .docx support
try:
    from docx import Document
    DOCX_AVAILABLE = True
except Exception:
    DOCX_AVAILABLE = False

APP_TITLE = "📖 Local AI Grammar Fixer (Private)"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")  # change if needed

# ------- Prompt Builder -------
BASE_SYSTEM = """You are a careful grammar and spelling editor.
Your rules:
- Fix only grammar, spelling, punctuation, or small clarity mistakes.
- Do NOT change sentence structure unless required to fix an actual error.
- Do NOT rewrite, over-explain, or add imagery.
- Preserve the writer’s tone, slang, rhythm, and style exactly.
- Keep length the same.
- Do not censor, summarize, or alter meaning.
- Avoid usage of em dash (—).
"""


def build_prompt(user_text: str, style_hint: str = "", intensity: str = "grammar_only", diary_mode: bool = False):
    """
    intensity:
      - grammar_only: fix errors; keep style identical
      - light_polish: fix errors; allow tiny tweaks for flow
      - firm_polish: fix errors; allow clearer sentence structure while keeping tone
    """
    rules = []
    if intensity == "grammar_only":
        rules.append("Make strictly minimal edits. Do NOT rephrase or expand sentences. If a sentence is correct, leave it unchanged.")
    elif intensity == "light_polish":
        rules.append("Allow small rephrasings for flow, but keep voice and tone identical.")
    else:  # firm_polish
        rules.append("Improve clarity and sentence structure while preserving the same tone and meaning.")

    if style_hint.strip():
        rules.append(f"Apply these user preferences: {style_hint.strip()}")

    if diary_mode:
        rules.append(
            "This is a personal diary entry. Preserve the informal, emotional, and stream-of-consciousness style. "
            "Keep slang, emojis, casual expressions, and the raw flow intact. "
            "Do not make it sound like a formal essay."
        )

    system = BASE_SYSTEM + "\n" + "\n".join(rules)
    return f"{system}\n\n---\nText to correct:\n{user_text}\n---"

# ------- Ollama Client -------
def check_ollama_connection():
    """Check if Ollama is running and accessible"""
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        return r.status_code == 200
    except:
        return False

def ollama_generate(model: str, prompt: str, stream: bool = False, options: dict = None) -> str:
    payload = {"model": model, "prompt": prompt, "stream": stream}
    if options:
        payload["options"] = options
    r = requests.post(f"{OLLAMA_URL}/api/generate", json=payload, timeout=600)
    r.raise_for_status()
    data = r.json()
    return data.get("response", "").strip()

# ------- Chunking for long text -------
def chunk_text(text: str, chunk_chars: int = 2800, overlap: int = 200):
    """
    Splits long text into overlapping chunks so small models handle it well.
    """
    text = text.replace("\r\n", "\n")
    pieces = []
    start = 0
    n = len(text)
    while start < n:
        end = min(n, start + chunk_chars)
        pieces.append(text[start:end])
        if end == n:
            break
        start = end - overlap
        if start < 0:
            start = 0
    return pieces

def process_in_chunks(model: str, full_text: str, style_hint: str, intensity: str, diary_mode: bool = False):
    chunks = chunk_text(full_text)
    outputs = []
    for idx, ch in enumerate(chunks, 1):
        prompt = build_prompt(ch, style_hint=style_hint, intensity=intensity, diary_mode=diary_mode)
        corrected = ollama_generate(model, prompt, stream=False)
        outputs.append(corrected)
    # Simple join with a newline divider to reduce double-spacing issues
    return "\n".join(outputs).strip()

# ------- File helpers -------
def read_uploaded_text(uploaded_file) -> str:
    name = uploaded_file.name.lower()
    data = uploaded_file.read()
    if name.endswith(".txt") or name.endswith(".md"):
        return data.decode("utf-8", errors="ignore")
    if name.endswith(".docx"):
        if not DOCX_AVAILABLE:
            st.error("`.docx` support needs `python-docx`. Run: `pip install python-docx`")
            return ""
        bio = io.BytesIO(data)
        doc = Document(bio)
        return "\n".join(p.text for p in doc.paragraphs)
    st.error("Unsupported file type. Please upload .txt, .md, or .docx")
    return ""

def make_docx_bytes(text: str) -> bytes:
    if not DOCX_AVAILABLE:
        return b""
    doc = Document()
    for para in text.split("\n"):
        doc.add_paragraph(para)
    out = io.BytesIO()
    doc.save(out)
    out.seek(0)
    return out.read()

# ------- UI -------
st.set_page_config(page_title="Local AI Grammar Fixer", page_icon="📖", layout="centered")
st.title(APP_TITLE)
st.caption("Runs locally with Ollama. Your text stays on your computer.")

# Check Ollama connection
if not check_ollama_connection():
    st.error("⚠️ Ollama is not running! Please start Ollama first.")
    st.info("Run `ollama serve` in your terminal, then refresh this page.")
    st.stop()

with st.expander("🛠️ Quick setup / notes", expanded=False):
    st.markdown(textwrap.dedent("""
    - Install **Ollama** from https://ollama.com and pull a model (first time only):
      ```
      ollama pull llama3:8b
      ```
      On lower-spec machines:
      ```
      ollama pull phi3:mini
      ```
    - Then run this app:
      ```
      streamlit run fixer.py
      ```
    - Private by default: the model runs on `localhost`, no cloud calls.
    """))

# Model selection
model = st.selectbox(
    "🧠 Choose local model",
    ["llama3:8b", "phi3:mini", "qwen2:7b"],
    help="Pick a model you have pulled with Ollama."
)

# Editing intensity
intensity = st.select_slider(
    "🎚️ Editing strength",
    options=["grammar_only", "light_polish", "firm_polish"],
    value="grammar_only",
    help="How far the edits can go beyond pure error fixing."
)

# Optional style hint
style_hint = st.text_input(
    "🎛️ (Optional) Suggestions (e.g., 'slightly formal', 'keep casual', 'UK spelling', 'keep emojis')",
    placeholder="e.g., keep it casual, keep my slang, UK spelling"
)

# Diary mode toggle
diary_mode = st.checkbox(
    "📔 Diary mode (preserve informal, emotional tone, slang, emojis, and flow)",
    value=False
)

tab_paste, tab_upload = st.tabs(["✍️ Paste text", "📂 Upload file"])

# Initialize input_text
input_text = ""

with tab_paste:
    input_text = st.text_area("Your text:", height=300, placeholder="Paste your essay/diary/paragraph here...")

with tab_upload:
    uploaded = st.file_uploader("Upload .txt, .md, or .docx", type=["txt", "md", "docx"])
    if uploaded:
        input_text = read_uploaded_text(uploaded)

col1, col2 = st.columns([1, 1])
with col1:
    do_fix = st.button("✨ Fix Grammar")
with col2:
    clear = st.button("🧹 Clear")

if clear:
    st.rerun()

if do_fix:
    if not input_text or not input_text.strip():
        st.warning("Please paste or upload some text first.")
    else:
        try:
            with st.spinner("Thinking locally…"):
                corrected = process_in_chunks(model, input_text, style_hint, intensity, diary_mode)

            st.subheader("✅ Corrected text")
            st.text_area("",
                         corrected,
                         height=300)

            # Downloads
            st.download_button(
                "💾 Download as .txt",
                data=corrected.encode("utf-8"),
                file_name="corrected.txt",
                mime="text/plain"
            )
            if DOCX_AVAILABLE:
                st.download_button(
                    "💾 Download as .docx",
                    data=make_docx_bytes(corrected),
                    file_name="corrected.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )

            with st.expander("🔒 Privacy"):
                st.markdown(
                    "- All processing is local via Ollama (`localhost`).\n"
                    "- No internet calls are made by this app.\n"
                    "- For extra safety, keep your repo **private** and avoid committing personal texts."
                )

        except requests.exceptions.ConnectionError:
            st.error(
                "Couldn't reach Ollama at `http://localhost:11434`.\n\n"
                "Make sure Ollama is running and you've pulled the model:\n"
                "`ollama pull llama3:8b` (or another model), then try again."
            )
        except Exception as e:
            st.exception(e)
