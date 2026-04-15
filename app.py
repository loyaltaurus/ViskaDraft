import streamlit as st
import openai
import re
import difflib
import streamlit.components.v1 as components
import os
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="ViskaDraft", page_icon="📄", layout="wide")

# Custom CSS for better readability and styling (Dark & Light mode support)
st.markdown("""
<style>
/* ===== DARK MODE (STREAMLIT THEME) ===== */
body[data-theme="dark"], html[data-theme="dark"], body.dark, html.dark, .theme-dark {
    body {
        background-color: #0e1117 !important;
        color: #e6edf3 !important;
    }
    textarea,
    input,
    select,
    .stTextInput input,
    .stTextArea textarea,
    .css-1v0mbdj,
    .css-1ff0t7h {
        background-color: #1c2128 !important;
        color: #e6edf3 !important;
        border: 2px solid #388bfd !important;
    }
    textarea {
        font-family: 'Courier New', monospace !important;
        font-size: 14px !important;
        border-radius: 6px !important;
        padding: 12px !important;
        line-height: 1.5 !important;
    }
    textarea::placeholder,
    input::placeholder {
        color: #8b949e !important;
        opacity: 0.7 !important;
    }
    section[data-testid="stSidebar"],
    div[data-testid="stSidebar"] {
        background-color: #0d1117 !important;
    }
    .stTextArea label,
    .stSelectbox label,
    .stTextInput label {
        color: #e6edf3 !important;
    }
    table {
        background-color: #161b22 !important;
        color: #e6edf3 !important;
    }
    h1, h2, h3 {
        color: #f0f6fc !important;
    }
}

/* ===== LIGHT MODE (STREAMLIT THEME) ===== */
body[data-theme="light"], html[data-theme="light"], body.light, html.light, .theme-light {
    body,
    #MainMenu,
    .css-1offfwp,
    .css-1lcbmhc {
        background-color: #ffffff !important;
        color: #24292f !important;
    }
    textarea,
    input,
    select,
    .stTextInput input,
    .stTextArea textarea,
    .css-1v0mbdj,
    .css-1ff0t7h,
    .css-1p6uw7u,
    .css-1outpf7 {
        background-color: #ffffff !important;
        color: #24292f !important;
        border: 2px solid #0969da !important;
    }
    textarea {
        font-family: 'Courier New', monospace !important;
        font-size: 14px !important;
        border-radius: 6px !important;
        padding: 12px !important;
        line-height: 1.5 !important;
    }
    textarea::placeholder,
    input::placeholder {
        color: #57606a !important;
        opacity: 0.8 !important;
    }
    section[data-testid="stSidebar"],
    div[data-testid="stSidebar"],
    .css-1d391kg,
    .css-1d391kg > div {
        background-color: #f6f8fa !important;
        color: #24292f !important;
    }
    .stSidebar .stMarkdown,
    .stTextArea label,
    .stSelectbox label,
    .stTextInput label,
    .css-10trblm,
    .css-1d391kg {
        color: #24292f !important;
    }
    section[data-testid="stSidebar"],
    div[data-testid="stSidebar"],
    section[data-testid="stSidebar"] *,
    div[data-testid="stSidebar"] * {
        background-color: #f6f8fa !important;
        color: #24292f !important;
    }
    .stTextArea *,
    .stTextInput *,
    .stSelectbox * {
        background-color: #ffffff !important;
        color: #24292f !important;
    }
    table {
        background-color: #f6f8fa !important;
        color: #24292f !important;
    }
    h1, h2, h3 {
        color: #24292f !important;
    }
}

/* ===== SHARED STYLES (BOTH MODES) ===== */
.stSidebar .stMarkdown {
    font-size: 14px;
}

.stInfo, .stWarning {
    padding: 16px;
    border-radius: 6px;
    margin: 12px 0;
    line-height: 1.6;
    border-left: 4px solid #388bfd;
}

.stTextArea label, .stSelectbox label, .stTextInput label {
    font-weight: 600 !important;
    margin-bottom: 12px !important;
    font-size: 15px !important;
}

button {
    font-weight: 600 !important;
    padding: 10px 24px !important;
    border-radius: 6px !important;
    border: none !important;
}

button[data-testid="baseButton-secondary"] {
    background-color: #388bfd !important;
    color: #ffffff !important;
}

button[data-testid="baseButton-secondary"]:hover {
    background-color: #1f6feb !important;
}

[data-testid="column"] {
    padding: 0 12px;
}
</style>
""", unsafe_allow_html=True)

def anonymize_text(text):
    """Redact emails and IP addresses for security."""
    # More precise email regex
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', text)
    # More precise IP regex - exactly 4 octets, each 0-255
    text = re.sub(r'\b(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b', '[IP]', text)
    return text

def log_feedback(feedback_type, feedback_text, debug_info=None):
    """Log user feedback for V1.2 improvements"""
    try:
        log_file = "feedback_log.json"
        
        # Load existing feedback
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                feedback_data = json.load(f)
        else:
            feedback_data = []
        
        # Create feedback entry
        entry = {
            "timestamp": datetime.now().isoformat(),
            "type": feedback_type,
            "feedback": feedback_text,
            "debug_info": debug_info,
            "session_id": str(hash(str(st.session_state.get("usage_count", 0))))
        }
        
        feedback_data.append(entry)
        
        # Save feedback
        with open(log_file, 'w') as f:
            json.dump(feedback_data, f, indent=2)
        
        return True
    except Exception as e:
        st.error(f"Failed to log feedback: {e}")
        return False

def render_diff_ui(original, updated, show_changes_only):
    """Render side-by-side diff with optional changes-only filtering."""
    original_lines = original.splitlines()
    updated_lines = updated.splitlines()
    d = difflib.HtmlDiff()
    if show_changes_only:
        html = d.make_table(original_lines, updated_lines, context=True, numlines=3)
    else:
        html = d.make_table(original_lines, updated_lines)
    
    # Improve styling for diff view
    styled_html = f"""
    <style>
    table {{
        width: 100%;
        border-collapse: collapse;
        background-color: #161b22;
        color: #e6edf3;
        font-family: 'Courier New', monospace;
        font-size: 13px;
    }}
    th {{
        background-color: #21262d;
        color: #e6edf3 !important;
        padding: 8px;
        text-align: left;
        border: 1px solid #30363d;
    }}
    td {{
        padding: 6px 8px;
        border: 1px solid #30363d;
    }}
    .diff_header {{ background-color: #21262d; }}
    .diff_next {{ background-color: #0d1117; }}
    .diff_add {{ background-color: #1f6feb; color: #ffffff; }}
    .diff_sub {{ background-color: #da3633; color: #ffffff; }}
    .diff_chg {{ background-color: #3d444d; }}

    @media (prefers-color-scheme: light), body[data-theme="light"], html[data-theme="light"], body.light, html.light {{
        table {{
            background-color: #f6f8fa;
            color: #24292f;
        }}
        th {{
            background-color: #dfe2e8;
            color: #24292f !important;
            border: 1px solid #c2cbd4;
        }}
        td {{
            border: 1px solid #c2cbd4;
        }}
        .diff_header {{ background-color: #e1e4e8; }}
        .diff_next {{ background-color: #ffffff; }}
        .diff_add {{ background-color: #d1e7ff; color: #0f3c7d; }}
        .diff_sub {{ background-color: #ffdce0; color: #86181d; }}
        .diff_chg {{ background-color: #f0f3f6; color: #24292f; }}
    }}
    </style>
    {html}
    """
    components.html(styled_html, height=600, scrolling=True)

st.title("ViskaDraft - AI-Powered SOP Updater")
st.error("⚠️ DO NOT paste passwords or PII. Data is processed externally.")

if "original" not in st.session_state:
    st.session_state.original = ""
if "change" not in st.session_state:
    st.session_state.change = ""

def clean_original():
    st.session_state.original = anonymize_text(st.session_state.original)

def clean_change():
    st.session_state.change = anonymize_text(st.session_state.change)

with st.sidebar:
    st.header("Settings")
    
    provider = st.selectbox(
        "LLM Provider",
        ["Groq (Free ⚡)", "DashScope (China)"],
        index=0
    )
    
    if provider == "Groq (Free ⚡)":
        st.markdown("**Model** (✅ llama-3.1-8b-instant tested & working)")
        model = st.selectbox("Choose model", ["llama-3.1-8b-instant"], index=0, label_visibility="collapsed")
        api_key = st.text_input("Groq API Key", type="password", value=os.getenv("GROQ_API_KEY", ""))
        api_base = "https://api.groq.com/openai/v1"
        st.info(
            "🚀 **Free Setup (2 min):**\n\n"
            "1️⃣ Sign up: [console.groq.com](https://console.groq.com)\n\n"
            "2️⃣ Copy API key from dashboard\n\n"
            "3️⃣ Paste above → Done!\n\n"
            "⚡ Super fast inference"
        )
    else:  # DashScope
        model = st.selectbox("Model", ["qwen2.5-coder-7b-instruct", "qwen2.5-coder-32b-instruct"], index=0)
        api_key = st.text_input("DashScope API Key", type="password", value=os.getenv("DASHSCOPE_API_KEY", ""))
        api_base = st.text_input("DashScope URL", value=os.getenv("DASHSCOPE_API_BASE_URL", "https://dashscope.aliyuncs.com/api/v1/modelscope"))
        st.warning(
            "🔒 **China-Only Requirement:**\n"
            "Get key from [dashscope.console.aliyun.com](https://dashscope.console.aliyun.com/)"
        )
    
    st.metric("SOPs Updated Today", st.session_state.get("usage_count", 0))

col1, col2 = st.columns(2)

with col1:
    st.subheader("📋 Original SOP")
    original = st.text_area("Paste the original SOP here", height=300, key="original", placeholder="Paste your SOP document here...")
    st.button("🧹 Clean Text (Remove PII)", key="clean_original", on_click=clean_original, use_container_width=True)

with col2:
    st.subheader("✏️ Change Request")
    change = st.text_area("Describe the changes", height=300, key="change", placeholder="Describe what changes or improvements you want...")
    st.button("🧹 Clean Text (Remove PII)", key="clean_change", on_click=clean_change, use_container_width=True)

st.divider()

# Generate button with prominent styling
col_gen, _ = st.columns([1, 3])
with col_gen:
    generate_btn = st.button("⚡ Generate Draft", use_container_width=True, type="primary")

if generate_btn:
    if not api_key:
        st.error("Please provide API key")
    elif not original or not change:
        st.error("Please provide both original SOP and change request")
    elif len(original) > 15000 or len(change) > 15000:
        st.error("Input too long (max 15,000 characters per field)")
    else:
        prompt = f"""You are a Senior Technical Writer. Your goal is to update the provided SOP based on the User's Change Request.

STRICT RULES:
1. PRESERVE all original formatting, numbering, and headers.
2. ONLY modify the sections relevant to the request.
3. Maintain the professional tone established in the original text.
4. Return the response in two parts: 'CHANGE LOG:' followed by 'UPDATED SOP:'.

Original SOP:
{original}

Change Request:
{change}

Output:
CHANGE LOG:
- [List changes made here]

UPDATED SOP:
[Modified SOP text here]
"""
        try:
            client = openai.OpenAI(api_key=api_key, base_url=api_base.rstrip("/"))
            
            # Store provider info for feedback
            st.session_state.last_provider = provider
            st.session_state.last_model = model
            
            # Use appropriate API based on provider
            if provider == "Groq (Free ⚡)":
                # Groq uses standard chat.completions API
                response = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.05,
                    timeout=15
                )
                result = response.choices[0].message.content
            else:
                # DashScope uses responses API
                response = client.responses.create(
                    model=model,
                    input=prompt,
                    temperature=0.05,
                    timeout=15
                )
                result = getattr(response, "output_text", None) or ""
            
            if "[CHANGE LOG]" in result and "[UPDATED SOP]" in result:
                change_log = result.split("[CHANGE LOG]")[1].split("[UPDATED SOP]")[0].strip()
                updated_sop = result.split("[UPDATED SOP]")[1].strip()
            else:
                change_log = "No change log provided"
                updated_sop = result
            st.session_state.change_log = change_log
            st.session_state.updated_sop = updated_sop
            st.session_state.original_for_diff = original
            st.session_state["usage_count"] = st.session_state.get("usage_count", 0) + 1
            
            # Debug: Check if changes were made
            if original == updated_sop:
                st.warning("⚠️ Note: LLM returned text identical to original. Verify the API and prompt are working.")
            else:
                st.success("✅ Draft generated successfully!")
            
            # Store raw response for debugging
            st.session_state.raw_response = result
            st.session_state.parsed_log = change_log
            st.session_state.parsed_sop = updated_sop
        except Exception as e:
            st.error(f"API Error: {e}")

if "updated_sop" in st.session_state:
    st.header("Results")
    
    # Debug Expander
    with st.expander("🔍 Debug Info (API Response & Parsing)"):
        st.markdown("**Raw API Response:**")
        st.code(st.session_state.get("raw_response", "N/A")[:1000], language="text")
        
        st.markdown("**Parsed Output:**")
        col_debug1, col_debug2 = st.columns(2)
        with col_debug1:
            st.markdown("**Change Log Parsing:**")
            st.code(st.session_state.get("parsed_log", "N/A")[:500], language="text")
        with col_debug2:
            st.markdown("**SOP Length Changes:**")
            orig_len = len(st.session_state.original_for_diff)
            updated_len = len(st.session_state.updated_sop)
            st.metric("Original SOP Length", f"{orig_len} chars")
            st.metric("Updated SOP Length", f"{updated_len} chars")
            st.metric("Change", f"{updated_len - orig_len:+d} chars")
    
    st.subheader("Change Log")
    st.text_area("AI Summary of Changes", st.session_state.change_log, height=100, disabled=True)
    
    st.subheader("Diff View")
    show_changes_only = st.checkbox("Show Changes Only", key="changes_only")
    
    render_diff_ui(st.session_state.original_for_diff, st.session_state.updated_sop, show_changes_only)
    
    # Feedback Collection for V1.2 Improvements
    st.divider()
    with st.expander("💬 Help Improve ViskaDraft (V1.2 Feedback)"):
        st.markdown("**Your feedback helps us make ViskaDraft better!**")
        st.markdown("*This data is stored locally and used only for product improvement.*")
        
        feedback_type = st.selectbox(
            "Feedback Type",
            ["General Feedback", "AI Made Incorrect Changes", "UI/UX Issue", "Performance Issue", "Feature Request"],
            key="feedback_type"
        )
        
        feedback_text = st.text_area(
            "Tell us what happened or what you'd like to see improved:",
            height=100,
            placeholder="Example: 'The AI added an extra bullet point that wasn't requested' or 'The diff view is hard to read'",
            key="feedback_text"
        )
        
        include_debug = st.checkbox("Include debug information (helps us fix issues faster)", value=True, key="include_debug")
        
        if st.button("📝 Submit Feedback", key="submit_feedback"):
            if feedback_text.strip():
                debug_info = None
                if include_debug:
                    debug_info = {
                        "raw_response": st.session_state.get("raw_response", "")[:1000],
                        "change_log": st.session_state.get("change_log", ""),
                        "original_length": len(st.session_state.get("original_for_diff", "")),
                        "updated_length": len(st.session_state.get("updated_sop", "")),
                        "provider": st.session_state.get("last_provider", "unknown"),
                        "model": st.session_state.get("last_model", "unknown")
                    }
                
                if log_feedback(feedback_type, feedback_text, debug_info):
                    st.success("✅ Thank you! Your feedback has been logged for V1.2 improvements.")
                    # Clear the feedback form
                    st.session_state.feedback_text = ""
                    st.rerun()
                else:
                    st.error("❌ Failed to save feedback. Please try again.")
            else:
                st.warning("Please enter your feedback before submitting.")
    
    col_copy, col_reset = st.columns(2)
    with col_copy:
        if st.button("Copy Updated SOP to Clipboard"):
            st.text_area("Copy this text", st.session_state.updated_sop, height=200)
    with col_reset:
        if st.button("Reset"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()