"""
Purpose: Main Entry Point for the TalentScout Hiring Assistant Streamlit App.
"""

import streamlit as st
import time
from datetime import datetime

from chatbot import TalentScoutChatbot
from config import APP_TITLE, COLORS, STAGE_LABELS
from candidate_store import save_candidate

# 1. PAGE CONFIG
st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. CUSTOM CSS (Derived from Stitch MCP design)
st.markdown(f"""
    <style>
    /* Main App Background */
    .stApp {{
        background-color: {COLORS['background']};
        color: {COLORS['text']};
        font-family: 'Inter', sans-serif;
    }}
    
    /* Chat bubble wrapper — full width so flex alignment works */
    .chat-row {{
        display: flex;
        width: 100%;
        margin-bottom: 14px;
        align-items: flex-end;
        gap: 8px;
    }}
    .chat-row.user-row {{ justify-content: flex-end; }}
    .chat-row.assistant-row {{ justify-content: flex-start; }}

    /* The bubble itself */
    .chat-bubble {{
        padding: 12px 16px;
        border-radius: 18px;
        max-width: 75%;
        font-size: 14px;
        line-height: 1.6;
        word-wrap: break-word;
    }}
    .user-bubble {{
        background-color: #3b82f6;
        color: white;
        border-radius: 18px 18px 4px 18px;
    }}
    .assistant-bubble {{
        background-color: #ffffff;
        color: #1e293b;
        border-radius: 18px 18px 18px 4px;
        border-left: 3px solid #3b82f6;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
    }}
    /* Avatar label beside bubble */
    .chat-avatar {{
        font-size: 20px;
        flex-shrink: 0;
        margin-bottom: 2px;
    }}

    /* Sidebar Background and Icons */
    [data-testid="stSidebar"] {{
        background-color: {COLORS['secondary']};
        min-width: 280px !important;
        max-width: 280px !important;
    }}

    /* Hide the sidebar collapse/expand toggle button permanently */
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"],
    button[kind="headerNoPadding"],
    [data-testid="stSidebar"] > div:first-child > button {{
        display: none !important;
    }}

    /* Also hide the top-left arrow toggle that appears when sidebar is open */
    .st-emotion-cache-h5rpjc,
    section[data-testid="stSidebar"] > div > div:first-child > button {{
        display: none !important;
    }}

    .sidebar-header {{
        color: white;
        font-weight: 700;
        text-align: center;
        padding: 0.75rem 0;
        font-size: 1.1rem;
    }}
    
    .sidebar-subheader {{
        color: {COLORS['sidebar_text']};
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-top: 0.5rem;
        font-weight: 600;
    }}
    
    /* Hide Default Elements */
    #MainMenu {{visibility: hidden;}}
    header {{visibility: hidden;}}
    footer {{visibility: hidden;}}

    /* Hide ALL sidebar collapse/expand arrow buttons — belt-and-suspenders approach */
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"],
    [data-testid="stSidebar"] button[data-testid],
    section[data-testid="stSidebar"] + div > button,
    div[data-testid="stSidebarUserContent"] ~ div > button {{
        display: none !important;
        visibility: hidden !important;
        pointer-events: none !important;
    }}

    /* Progress Bar Color */
    .stProgress > div > div > div > div {{
        background-color: {COLORS['success']};
    }}

    /* Prevent last bubble from being hidden under the sticky input bar */
    .main .block-container {{
        padding-bottom: 100px !important;
    }}

    /* Chat input — single clean border, nothing else touched */
    [data-testid="stChatInput"] > div {{
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 12px !important;
        box-shadow: none !important;
    }}
    [data-testid="stChatInput"] > div:focus-within {{
        border: 1.5px solid #3b82f6 !important;
        box-shadow: 0 0 10px rgba(59, 130, 246, 0.25) !important;
    }}
    </style>
""", unsafe_allow_html=True)

# 3. SESSION STATE INITIALIZATION
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chatbot" not in st.session_state:
    st.session_state.chatbot = TalentScoutChatbot()
if "candidate_data" not in st.session_state:
    st.session_state.candidate_data = {}
if "current_stage" not in st.session_state:
    st.session_state.current_stage = "greeting"
if "progress" not in st.session_state:
    st.session_state.progress = 0
if "session_ended" not in st.session_state:
    st.session_state.session_ended = False
if "greeted" not in st.session_state:
    st.session_state.greeted = False


# 5. MAIN AREA HEADER
col1, col2 = st.columns([3, 1])
with col1:
    st.title("🎯 TalentScout Hiring Assistant")
    st.caption("Powered by AI | Initial Tech Assessment")

with col2:
    if st.session_state.session_ended:
        st.success("🟢 Screening Complete")
    else:
        st.info("🔵 Session Active")

st.divider()

# 6. GREETING (Runs on First Load)
# MOST RELIABLE guard: only inject greeting if the messages list is empty.
# The `greeted` boolean flag can get desynchronized across Streamlit reruns
# (e.g. if a rerun fails to commit all session_state keys). The messages list
# is the ground truth — if it's non-empty we've already greeted, full stop.
if not st.session_state.messages and not st.session_state.session_ended:
    initial_msg = st.session_state.chatbot.chat("Hello, I'm ready to begin the screening.")
    st.session_state.messages.append({"role": "assistant", "content": initial_msg})
    st.session_state.greeted = True
    # No st.rerun() here — the greeting will be rendered by the chat display loop below.

# 7. CHAT DISPLAY — inline HTML divs for full CSS control
def render_message(role: str, content: str):
    """Renders a chat bubble using raw HTML for reliable alignment/styling."""
    import html
    safe_content = content.replace("\n", "<br>")
    if role == "user":
        st.markdown(f'''
<div class="chat-row user-row">
  <div class="chat-bubble user-bubble">🧑 {safe_content}</div>
</div>
''', unsafe_allow_html=True)
    else:
        st.markdown(f'''
<div class="chat-row assistant-row">
  <div class="chat-bubble assistant-bubble">🤖 {safe_content}</div>
</div>
''', unsafe_allow_html=True)

chat_container = st.container()
with chat_container:
    for message in st.session_state.messages:
        render_message(message["role"], message["content"])

# 8. INPUT HANDLING
if not st.session_state.session_ended:
    user_input = st.chat_input("Type your response here...")
    
    if user_input:
        # Add User Message to History and immediately render it
        st.session_state.messages.append({"role": "user", "content": user_input})
        with chat_container:
            render_message("user", user_input)
        
        # Assistant Turn — spinner via native widget, then render bubble
        with st.spinner("Alex is typing..."):
            # Capture stage BEFORE chat() so we can detect transitions
            stage_before = st.session_state.chatbot.current_stage
            response_text = st.session_state.chatbot.chat(user_input)
            stage_after = st.session_state.chatbot.current_stage
            
            # If chat() just advanced us INTO technical_questions, generate immediately
            if stage_after == "technical_questions" and not st.session_state.chatbot.questions_generated:
                # Show the bridging response from collect_techstack first, then generate questions
                st.session_state.messages.append({"role": "assistant", "content": response_text})
                with chat_container:
                    render_message("assistant", response_text)
                
                with st.spinner("Alex is preparing your technical questions..."):
                    response_text = st.session_state.chatbot.generate_tech_questions()
        
        st.session_state.messages.append({"role": "assistant", "content": response_text})
        with chat_container:
            render_message("assistant", response_text)

        # Sync Session State
        st.session_state.candidate_data = st.session_state.chatbot.candidate_data
        st.session_state.current_stage = st.session_state.chatbot.current_stage
        st.session_state.progress = st.session_state.chatbot.get_progress()
        
        # Check if End — set session_ended and rerun cleanly.
        # The greeting block is now guarded by `not session_ended`, so the rerun
        # will NOT inject a second greeting message.
        if st.session_state.chatbot.is_ended:
            file_saved = save_candidate(st.session_state.candidate_data)
            st.session_state.session_ended = True
            st.rerun()
else:
    st.balloons()
    st.success("✅ Screening complete! The TalentScout team will review your profile and reach out within 3-5 business days.")
    
    # PREMIUM FEATURE: Final Candidate Card
    st.markdown("### 📄 Candidate Screening Summary")
    summary_data = st.session_state.candidate_data
    st.markdown(f"""
    <div style="background-color: white; padding: 20px; border-radius: 12px; border: 1px solid #e2e8f0; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);">
        <h4 style="margin-top:0; color:#1e293b;">{summary_data.get('name', 'Candidate')}</h4>
        <p style="color: #64748b; font-size: 0.9rem;">{summary_data.get('position', 'Applicant')}</p>
        <hr style="margin: 15px 0; border: 0.5px solid #f1f5f9;">
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; font-size: 0.85rem;">
            <div>📧 <b>Email:</b> {summary_data.get('email')}</div>
            <div>📱 <b>Phone:</b> {summary_data.get('phone')}</div>
            <div>⏳ <b>Experience:</b> {summary_data.get('experience')} Years</div>
            <div>📍 <b>Location:</b> {summary_data.get('location')}</div>
            <div>😊 <b>Sentiment:</b> <span style="color:#22c55e; font-weight:bold;">{summary_data.get('sentiment', 'Professional')}</span></div>
            <div>🌐 <b>Language:</b> {summary_data.get('language', 'English')}</div>
        </div>
        <div style="margin-top: 15px; font-size: 0.85rem;">
            🛠️ <b>Tech Stack:</b> {", ".join(summary_data.get('tech_stack', [])) if summary_data.get('tech_stack') else 'Not specified'}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.info("Click '🔄 Start New Session' in the sidebar to screen another candidate.")

# 9. SIDEBAR (Moved here to fix stale state)
with st.sidebar:
    st.markdown(f"<div class='sidebar-header'>🎯 TalentScout<br><small style='font-weight:normal;'>Connecting Tech Talent with Opportunity</small></div>", unsafe_allow_html=True)
    st.divider()
    
    st.markdown("<p class='sidebar-subheader'>📋 Candidate Profile</p>", unsafe_allow_html=True)
    
    fields = [
        ("name", "Full Name", "👤"),
        ("email", "Email Address", "📧"),
        ("phone", "Phone Number", "📱"),
        ("experience", "Years of Exp", "⏳"),
        ("position", "Desired Position", "💼"),
        ("location", "Current Location", "📍"),
        ("tech_stack", "Tech Stack", "🛠️"),
        ("sentiment", "Detected Sentiment", "😊"),
        ("language", "Detected Language", "🌐")
    ]
    
    data = st.session_state.candidate_data
    for key, label, icon in fields:
        val = data.get(key)
        if val:
            if isinstance(val, list):
                val = ", ".join(val)
            st.write(f"✅ **{label}**: {val}")
        else:
            st.write(f"<span style='color:inherit;'>⬜ {label}</span>", unsafe_allow_html=True)
            
    st.divider()
    
    st.markdown("<p class='sidebar-subheader'>🗺️ Screening Progress</p>", unsafe_allow_html=True)
    st.progress(st.session_state.progress / 100)
    st.caption(f"Stage: {STAGE_LABELS.get(st.session_state.current_stage, 'Unknown')}")
    
    st.divider()
    
    if st.button("🔄 Start New Session", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()
