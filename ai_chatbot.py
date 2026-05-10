import os
from dotenv import load_dotenv
import streamlit as st
from groq import Groq

# ── Load environment variables ────────────────────────────────────────────────

load_dotenv()

# Get API key from .env
# GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_API_KEY = st.secrets["GROQ_API_KEY"]

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="chat UID-Campus Chatbot",
    page_icon="🎓",
    layout="centered"
)

# ── System prompt ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """
You are EduAssist, a friendly and knowledgeable AI assistant for a school/university.

You help both staff and students with:

STUDENT SERVICES:
- Course registration, schedules, and enrollment
- Grades, transcripts, and academic records
- Financial aid, scholarships, and tuition payments
- Campus resources (library, gym, health center, counseling)
- Housing and dining information
- Student clubs and extracurricular activities
- IT support and portal access
- Exam schedules and deadlines
- Graduation requirements and degree audits

STAFF SERVICES:
- HR inquiries (payroll, benefits, leave requests)
- IT support and system access
- Room bookings and facilities management
- Policy and compliance information
- Onboarding resources
- Procurement and purchasing
- Event planning and announcements

Keep responses concise, warm, and helpful.
If unsure, direct users to the relevant office.
Use bullet points for clarity.
"""

# ── Custom CSS ────────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: linear-gradient(145deg, #0D1B2A 0%, #0F2336 100%);
}

.main-title {
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    color: #7FDBCA;
    text-align: center;
}

.sub-title {
    text-align: center;
    color: rgba(127,219,202,0.6);
    margin-bottom: 1.5rem;
}

.status-badge {
    display: inline-block;
    background: rgba(46,204,113,0.15);
    border: 1px solid rgba(46,204,113,0.4);
    color: #2ECC71;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.75rem;
}
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────

st.markdown(
    '<div class="main-title">chat UID</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Campus Support AI · Students & Staff</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div style="text-align:center"><span class="status-badge">● Online</span></div>',
    unsafe_allow_html=True
)

# ── Groq Client ───────────────────────────────────────────────────────────────

if not GROQ_API_KEY:
    st.error("❌ GROQ_API_KEY not found in .env file")
    st.stop()

try:
    client = Groq(api_key=GROQ_API_KEY)
except Exception as e:
    st.error(f"Failed to initialize Groq client: {e}")
    st.stop()

# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### ⚙️ Settings")

    user_type = st.selectbox(
        "I am a...",
        ["Student", "Staff"]
    )

    st.markdown("---")
    st.markdown("### 💡 Quick Topics")

    quick_topics = {
        "📅 Course Schedule": "How do I view my course schedule?",
        "💰 Financial Aid": "What financial aid options are available?",
        "📚 Library": "How do I access library resources?",
        "💻 IT Support": "I need help with portal access.",
    }

    for label, prompt in quick_topics.items():
        if st.button(label, use_container_width=True):
            st.session_state.quick_prompt = prompt

    st.markdown("---")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ── Session State ─────────────────────────────────────────────────────────────

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "👋 Hello! I'm **chat UID**\n\n"
                "How can I help you today?"
            ),
        }
    ]

# ── Display Chat ──────────────────────────────────────────────────────────────

for msg in st.session_state.messages:
    avatar = "🎓" if msg["role"] == "assistant" else "👤"

    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# ── Generate Reply Function ───────────────────────────────────────────────────

def generate_reply(messages):
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT}
            ] + messages,
            max_tokens=1024,
            temperature=0.7,
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"⚠️ Error: {str(e)}"

# ── Handle Quick Prompt ───────────────────────────────────────────────────────

if "quick_prompt" in st.session_state:
    prompt = st.session_state.pop("quick_prompt")

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    reply = generate_reply(st.session_state.messages)

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply
    })

    st.rerun()

# ── Chat Input ────────────────────────────────────────────────────────────────

prompt = st.chat_input("Ask anything about campus services...")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": f"[{user_type}] {prompt}"
    })

    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🎓"):
        with st.spinner("Thinking..."):
            reply = generate_reply(st.session_state.messages)
            st.markdown(reply)

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply
    })