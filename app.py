import streamlit as st
import google.generativeai as genai

# ─────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────
st.set_page_config(
    page_title="AI Email Reply Generator",
    page_icon="📧",
    layout="centered"
)

# ─────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .main { background-color: #f0f4f8; }
    .title { font-size: 2.2rem; font-weight: 700; color: #0e7490; text-align: center; margin-bottom: 0.2rem; }
    .subtitle { text-align: center; color: #6b7280; font-size: 1rem; margin-bottom: 1.5rem; }
    .badge { display: inline-block; background: #0e7490; color: white; border-radius: 20px;
             padding: 2px 12px; font-size: 0.75rem; font-weight: 600; margin: 2px; }
    .reply-box { background: white; border-left: 4px solid #0e7490; border-radius: 8px;
                 padding: 1.2rem; font-size: 0.95rem; color: #1f2937; white-space: pre-wrap; }
    .tip { background: #ecfdf5; border-radius: 8px; padding: 0.8rem 1rem;
           color: #065f46; font-size: 0.85rem; margin-top: 1rem; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────
st.markdown('<div class="title">📧 AI Email Reply Generator</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Paste any email → Choose tone → Get a perfect AI-generated reply instantly</div>', unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center; margin-bottom:1.5rem;">
  <span class="badge">🧠 LLM Powered</span>
  <span class="badge">✍️ Prompt Engineering</span>
  <span class="badge">🎯 Tone Control</span>
  <span class="badge">⚡ Gemini 1.5 Flash</span>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# SIDEBAR — API KEY
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Setup")
    api_key = st.text_input(
        "🔑 Enter your Gemini API Key",
        type="password",
        placeholder="AIzaSy...",
        help="Get your free key at https://aistudio.google.com/app/apikey"
    )
    st.markdown("[👉 Get Free API Key](https://aistudio.google.com/app/apikey)")
    st.divider()
    st.markdown("### 📖 How it works")
    st.markdown("""
1. Paste the email you received
2. Choose your reply tone
3. Add any extra instructions
4. Click **Generate Reply**
5. Copy & send! ✅
    """)
    st.divider()
    st.markdown("### 🛠️ Tech Stack")
    st.markdown("""
- 🤖 Google Gemini 1.5 Flash
- 🐍 Python + Streamlit
- 🧠 Few-shot Prompt Engineering
- 🎯 Role + Tone Prompting
    """)

# ─────────────────────────────────────────
# MAIN FORM
# ─────────────────────────────────────────
col1, col2 = st.columns([2, 1])

with col1:
    email_input = st.text_area(
        "📨 Paste the email you received:",
        height=200,
        placeholder="Hi, I wanted to follow up on the project proposal we discussed last week. Could you please share an update on the timeline and next steps? Looking forward to hearing from you.\n\nBest regards,\nJohn"
    )

with col2:
    tone = st.selectbox(
        "🎨 Reply Tone:",
        ["Professional", "Friendly", "Formal", "Apologetic", "Assertive"]
    )
    reply_length = st.selectbox(
        "📏 Reply Length:",
        ["Short (2-3 lines)", "Medium (1 paragraph)", "Detailed (2-3 paragraphs)"]
    )
    your_name = st.text_input("✍️ Your Name:", placeholder="G. Anvesh")

extra_context = st.text_input(
    "💡 Any extra instructions? (optional)",
    placeholder="e.g. Mention that the report will be ready by Friday"
)

# ─────────────────────────────────────────
# PROMPT ENGINEERING FUNCTION
# ─────────────────────────────────────────
def build_prompt(email, tone, length, name, context):
    """
    Advanced prompt using:
    - Role prompting
    - Tone control
    - Length specification
    - Few-shot style instruction
    - Context injection
    """
    length_map = {
        "Short (2-3 lines)": "2-3 lines only",
        "Medium (1 paragraph)": "one concise paragraph",
        "Detailed (2-3 paragraphs)": "2-3 well-structured paragraphs"
    }

    signature = f"\n\nBest regards,\n{name}" if name else ""

    prompt = f"""You are an expert email communication specialist with 10+ years of experience writing clear, effective, and professional emails.

Your task is to write a reply to the email below.

STRICT RULES:
- Tone must be: {tone}
- Length must be: {length_map[length]}
- Do NOT include a subject line
- Do NOT add any explanation or preamble — output ONLY the email reply body
- End with an appropriate closing and this signature: {name if name else '[Your Name]'}
- Sound human, natural, and genuine — not robotic

{"ADDITIONAL CONTEXT TO INCLUDE: " + context if context else ""}

EMAIL RECEIVED:
\"\"\"
{email}
\"\"\"

Write the {tone.lower()} reply now:"""

    return prompt

# ─────────────────────────────────────────
# GENERATE BUTTON
# ─────────────────────────────────────────
generate_btn = st.button("⚡ Generate Reply", type="primary", use_container_width=True)

if generate_btn:
    if not api_key:
        st.error("⚠️ Please enter your Gemini API key in the sidebar first!")
    elif not email_input.strip():
        st.warning("📨 Please paste the email you want to reply to!")
    else:
        with st.spinner("🤖 AI is crafting your reply..."):
            try:
                # Configure Gemini
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel(
                    model_name="gemini-1.5-flash",
                    generation_config={
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "max_output_tokens": 1024,
                    }
                )

                # Build advanced prompt
                prompt = build_prompt(email_input, tone, reply_length, your_name, extra_context)

                # Generate reply
                response = model.generate_content(prompt)
                reply = response.text.strip()

                # Display result
                st.success("✅ Reply Generated!")
                st.markdown("### 📬 Your AI-Generated Reply:")
                st.markdown(f'<div class="reply-box">{reply}</div>', unsafe_allow_html=True)

                # Copy button
                st.code(reply, language=None)

                # Show prompt technique used
                with st.expander("🧠 See Prompt Engineering Techniques Used"):
                    st.markdown("""
| Technique | How it's used here |
|---|---|
| **Role Prompting** | AI is told it's an "expert email specialist" |
| **Tone Control** | Tone is injected dynamically into the prompt |
| **Constraint Setting** | Length, format rules enforced strictly |
| **Context Injection** | User's extra instructions added to prompt |
| **Output Formatting** | AI told to output ONLY the reply, no preamble |
                    """)

                st.markdown('<div class="tip">💡 Tip: You can tweak the tone or add more context and regenerate for a different version!</div>', unsafe_allow_html=True)

            except Exception as e:
                st.error(f"❌ Error: {str(e)}\n\nMake sure your API key is correct!")

# ─────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────
st.divider()
st.markdown("""
<div style="text-align:center; color:#9ca3af; font-size:0.8rem;">
  Built by <b>G. Anvesh</b> · Powered by Google Gemini 1.5 Flash · 
  <a href="https://github.com/ganvesh24" style="color:#0e7490;">GitHub</a>
</div>
""", unsafe_allow_html=True)
