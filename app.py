"""
app.py — LinkedIn Viral Growth Architect
=========================================
AI-powered LinkedIn Ghostwriter & Content Strategist.
Generates high-engagement posts with viral hooks, smart formatting,
audience-adaptive content, and LinkedIn algorithm optimization.

Built with Streamlit + LangChain + Groq (Llama 3.3 70B)
"""

import streamlit as st
from linkedin_engine import (
    LinkedInAIEngine,
    LENGTH_CONFIG,
    AUDIENCE_STRATEGIES,
    to_unicode_bold,
    to_unicode_italic
)

# ──────────────────────────────────────────────
# Page Config
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="✍️ LinkedIn Viral Growth Architect",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ──────────────────────────────────────────────
# Custom CSS — Premium Dark Theme
# ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Global ── */
.stApp {
    font-family: 'Inter', sans-serif;
}

/* ── Hero Card ── */
.hero-card {
    background: linear-gradient(135deg, #0077B5 0%, #00A0DC 50%, #0e76a8 100%);
    padding: 2.2rem 2.8rem;
    border-radius: 20px;
    color: white;
    margin-bottom: 1.8rem;
    box-shadow: 0 20px 60px rgba(0, 119, 181, 0.35);
    position: relative;
    overflow: hidden;
}
.hero-card::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -20%;
    width: 300px;
    height: 300px;
    background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-card h1 {
    font-size: 2.1rem;
    font-weight: 900;
    margin: 0 0 0.4rem 0;
    position: relative;
    z-index: 1;
}
.hero-card p {
    opacity: 0.92;
    font-size: 1.05rem;
    margin: 0;
    position: relative;
    z-index: 1;
    line-height: 1.6;
}

/* ── Feature Cards ── */
.feature-card {
    background: linear-gradient(145deg, #1e1e2e, #2a2a3e);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 1.4rem 1.6rem;
    text-align: center;
    box-shadow: 0 8px 32px rgba(0,0,0,0.2);
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    min-height: 140px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.feature-card:hover {
    transform: translateY(-6px);
    box-shadow: 0 16px 48px rgba(0, 119, 181, 0.2);
    border-color: rgba(0, 119, 181, 0.3);
}
.feature-icon {
    font-size: 2rem;
    margin-bottom: 0.5rem;
}
.feature-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: #e0e0ff;
    margin: 0;
}
.feature-desc {
    font-size: 0.78rem;
    color: #888;
    margin-top: 0.3rem;
}

/* ── Post Preview Box ── */
.post-preview {
    background: linear-gradient(145deg, #ffffff 0%, #f8f9fa 100%);
    border: 1px solid #e0e0e0;
    border-radius: 16px;
    padding: 2rem 2.2rem;
    color: #1a1a1a;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    font-size: 0.95rem;
    line-height: 1.7;
    white-space: pre-wrap;
    box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    position: relative;
    max-height: 600px;
    overflow-y: auto;
}
.post-preview::before {
    content: 'in';
    position: absolute;
    top: 12px;
    right: 16px;
    font-family: 'Inter', sans-serif;
    font-weight: 900;
    font-size: 1.2rem;
    color: #0077B5;
    opacity: 0.3;
}

/* ── Stat Badge ── */
.stat-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(0, 119, 181, 0.1);
    border: 1px solid rgba(0, 119, 181, 0.2);
    border-radius: 20px;
    padding: 0.3rem 0.9rem;
    font-size: 0.8rem;
    color: #00A0DC;
    font-weight: 600;
    margin: 0.2rem;
}

/* ── Tone Pill ── */
.tone-pill {
    display: inline-block;
    padding: 0.25rem 0.8rem;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a1628 0%, #0d2137 40%, #0a1628 100%);
}
[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    color: #e0f0ff;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 12px;
    padding: 0.5rem 1.5rem;
    font-weight: 600;
}

/* ── Copy Button Area ── */
.copy-area {
    background: linear-gradient(145deg, #1a2a1a, #1a3a1a);
    border: 1px solid rgba(0, 200, 83, 0.2);
    border-radius: 12px;
    padding: 1rem 1.5rem;
    margin-top: 1rem;
    text-align: center;
}

/* ── Info Box ── */
.info-box {
    background: linear-gradient(145deg, #1a1a2e, #252540);
    border-left: 4px solid #0077B5;
    border-radius: 0 12px 12px 0;
    padding: 1.2rem 1.5rem;
    margin: 1rem 0;
    font-size: 0.9rem;
    line-height: 1.6;
}
.info-box strong {
    color: #00A0DC;
}

/* ── Scrollbar styling ── */
.post-preview::-webkit-scrollbar {
    width: 6px;
}
.post-preview::-webkit-scrollbar-track {
    background: #f1f1f1;
    border-radius: 10px;
}
.post-preview::-webkit-scrollbar-thumb {
    background: #c1c1c1;
    border-radius: 10px;
}

/* ── Length indicator ── */
.length-indicator {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 0.5rem;
}
.length-bar {
    height: 4px;
    border-radius: 2px;
    flex-grow: 1;
    margin: 0 0.5rem;
    background: rgba(255,255,255,0.1);
    overflow: hidden;
}
.length-fill {
    height: 100%;
    border-radius: 2px;
    background: linear-gradient(90deg, #0077B5, #00A0DC);
    transition: width 0.5s ease;
}
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Session State
# ──────────────────────────────────────────────
if "ai_engine" not in st.session_state:
    st.session_state.ai_engine = None
if "api_key_set" not in st.session_state:
    st.session_state.api_key_set = False
if "generated_post" not in st.session_state:
    st.session_state.generated_post = ""
if "post_history" not in st.session_state:
    st.session_state.post_history = []
if "generation_count" not in st.session_state:
    st.session_state.generation_count = 0


# ──────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔑 API Konfiqurasiya")
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        placeholder="gsk_...",
        help="https://console.groq.com adresindən əldə edin"
    )
    if api_key:
        st.session_state.ai_engine = LinkedInAIEngine(api_key)
        st.session_state.api_key_set = True
        st.success("✅ AI Engine aktivdir")

    st.markdown("---")

    # ── Post Style ──
    st.markdown("## 🎨 Post Style")

    tone = st.selectbox(
        "Ton / Üslub",
        ["Professional", "Storytelling", "Controversial", "Educational", "Minimalist"],
        index=0,
        help="Postunuzun tonunu seçin"
    )

    tone_descriptions = {
        "Professional": "📊 Data-driven, peşəkar, etibarlı",
        "Storytelling": "📖 Hekayə əsaslı, emosional, yaddaqalan",
        "Controversial": "🔥 Cəsarətli, fərqli düşüncə, diskussiya yaradan",
        "Educational": "🎓 Öyrədici, addım-addım, praktiki",
        "Minimalist": "✨ Qısa, təsirli, az sözlə çox mənalı"
    }
    st.caption(tone_descriptions.get(tone, ""))

    st.markdown("---")

    # ── Target Audience ──
    st.markdown("## 🎯 Target Audience")

    audience = st.selectbox(
        "Hədəf Auditoriya",
        list(AUDIENCE_STRATEGIES.keys()),
        index=5,
        help="Postunuzu kimə yönəltmək istəyirsiniz?"
    )

    st.markdown("---")

    # ── Length Slider ──
    st.markdown("## 📏 Post Uzunluğu")

    length_options = list(LENGTH_CONFIG.keys())
    length = st.select_slider(
        "Uzunluq",
        options=length_options,
        value="Medium",
        help="Postun uzunluğunu tənzimləyin"
    )

    length_cfg = LENGTH_CONFIG[length]
    pct = {"Short": 33, "Medium": 66, "Long": 100}[length]

    st.markdown(f"""
    <div class="length-indicator">
        <span style="font-size: 0.75rem; opacity: 0.6;">Qısa</span>
        <div class="length-bar">
            <div class="length-fill" style="width: {pct}%;"></div>
        </div>
        <span style="font-size: 0.75rem; opacity: 0.6;">Uzun</span>
    </div>
    """, unsafe_allow_html=True)
    st.caption(f"📝 {length_cfg['description']}")
    st.caption(f"🔢 Təxmini söz sayı: {length_cfg['words']}")

    st.markdown("---")

    # ── Stats ──
    st.markdown("## 📈 Statistika")
    st.markdown(f"""
    <div class="stat-badge">✍️ {st.session_state.generation_count} post yaradılıb</div><br>
    <div class="stat-badge">📚 {len(st.session_state.post_history)} tarixçədə</div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.caption("Built with ❤️ using Streamlit + Groq AI")
    st.caption("🧠 Human-in-the-loop: Bu alət yazıçını əvəz etmir, ilham verir.")


# ──────────────────────────────────────────────
# Main Content
# ──────────────────────────────────────────────

# Hero
st.markdown("""
<div class="hero-card">
    <h1>✍️ LinkedIn Viral Growth Architect</h1>
    <p>AI ilə gücləndirilmiş LinkedIn post generatoru — viral hook-lar, smart formatlaşdırma, 
    auditoriyaya uyğun strategiyalar və LinkedIn alqoritm optimizasiyası ilə.</p>
</div>
""", unsafe_allow_html=True)

# Feature Cards
fc1, fc2, fc3, fc4 = st.columns(4)
with fc1:
    st.markdown("""<div class="feature-card">
        <div class="feature-icon">🎣</div>
        <div class="feature-title">Hook Generator</div>
        <div class="feature-desc">Dopamin tetikleyici ilk 2 sətir</div>
    </div>""", unsafe_allow_html=True)
with fc2:
    st.markdown("""<div class="feature-card">
        <div class="feature-icon">🎨</div>
        <div class="feature-title">5 Fərqli Ton</div>
        <div class="feature-desc">Professional-dan Controversial-a</div>
    </div>""", unsafe_allow_html=True)
with fc3:
    st.markdown("""<div class="feature-card">
        <div class="feature-icon">🎯</div>
        <div class="feature-title">Auditoriya Targeting</div>
        <div class="feature-desc">Recruiter, Developer, Founder</div>
    </div>""", unsafe_allow_html=True)
with fc4:
    st.markdown("""<div class="feature-card">
        <div class="feature-icon">📊</div>
        <div class="feature-title">Alqoritm Optimizasiya</div>
        <div class="feature-desc">LinkedIn alqoritminə uyğun</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Tabs ──
tab1, tab2, tab3, tab4 = st.tabs([
    "✍️ Post Yarat",
    "🎣 Hook Lab",
    "🔍 Post Analiz",
    "📚 Tarixçə"
])


# ━━━━━━━━━━━ TAB 1: Generate Post ━━━━━━━━━━━
with tab1:
    if not st.session_state.api_key_set:
        st.warning("⚠️ Zəhmət olmasa sidebar-dan Groq API Key daxil edin.")
    else:
        st.markdown("### ✍️ Post Generatoru")

        # Topic input
        topic = st.text_area(
            "Mövzu və ya Xam Fikir",
            placeholder="Məs: AI alətlərinin freelancer-lər üçün iş tapmaqda rolu, "
                        "və ya: Bu gün mentorumədan öyrəndiyim 3 şey...",
            height=120,
            help="Mövzunu qısa və ya ətraflı yaza bilərsiniz. AI onu viral posta çevirəcək."
        )

        # Extra instructions
        extra = st.text_input(
            "Əlavə Təlimatlar (opsional)",
            placeholder="Məs: Şəxsi təcrübə əlavə et, statistika istifadə et...",
            help="AI-ya əlavə göstərişlər vermək istəyirsinizsə"
        )

        # Current settings display
        st.markdown(f"""
        <div class="info-box">
            <strong>Cari Parametrlər:</strong><br>
            🎨 Ton: <strong>{tone}</strong> &nbsp;|&nbsp;
            🎯 Auditoriya: <strong>{audience}</strong> &nbsp;|&nbsp;
            📏 Uzunluq: <strong>{length}</strong> ({LENGTH_CONFIG[length]['words']} söz)
        </div>
        """, unsafe_allow_html=True)

        # Generate button
        generate_clicked = st.button(
            "🚀 Viral Post Yarat",
            use_container_width=True,
            type="primary",
            disabled=not topic
        )

        if generate_clicked and topic:
            with st.spinner("🧠 AI viral post hazırlayır..."):
                response_area = st.empty()
                full_response = ""
                for chunk in st.session_state.ai_engine.generate_post_stream(
                    topic=topic,
                    tone=tone,
                    audience=audience,
                    length=length,
                    extra_instructions=extra
                ):
                    full_response += chunk
                    response_area.markdown(full_response + "▌")
                response_area.empty()

                st.session_state.generated_post = full_response
                st.session_state.generation_count += 1
                st.session_state.post_history.insert(0, {
                    "topic": topic,
                    "tone": tone,
                    "audience": audience,
                    "length": length,
                    "post": full_response
                })

        # Display generated post
        if st.session_state.generated_post:
            st.markdown("---")
            st.markdown("### 📋 Hazır Post")

            # Post preview in LinkedIn-style card
            post_escaped = (
                st.session_state.generated_post
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("\n", "<br>")
            )
            st.markdown(
                f'<div class="post-preview">{post_escaped}</div>',
                unsafe_allow_html=True
            )

            # Post stats
            word_count = len(st.session_state.generated_post.split())
            char_count = len(st.session_state.generated_post)
            line_count = st.session_state.generated_post.count('\n') + 1
            hashtag_count = st.session_state.generated_post.count('#')

            st.markdown(f"""
            <div style="margin-top: 1rem; display: flex; flex-wrap: wrap; gap: 0.5rem;">
                <div class="stat-badge">📝 {word_count} söz</div>
                <div class="stat-badge">🔤 {char_count} simvol</div>
                <div class="stat-badge">📄 {line_count} sətir</div>
                <div class="stat-badge"># {hashtag_count} hashtag</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Copy to clipboard
            col_copy, col_regen = st.columns(2)

            with col_copy:
                # Use Streamlit's built-in code block for easy copying
                st.code(st.session_state.generated_post, language=None)
                st.caption("☝️ Yuxarıdakı 📋 ikonuna klikləyərək kopyalaya bilərsiniz")

            with col_regen:
                if st.button("🔄 Yenidən Yarat", use_container_width=True):
                    st.session_state.generated_post = ""
                    st.rerun()

            # Algorithm tips
            st.markdown("""
            <div class="info-box">
                <strong>💡 LinkedIn Alqoritm Məsləhətləri:</strong><br>
                → Xarici linkləri posta yox, <strong>ilk rəyə</strong> əlavə edin<br>
                → Paylaşdıqdan sonra ilk 60 dəqiqədə rəylərə cavab verin<br>
                → Postdan əvvəl 15-20 dəqiqə başqa postlarla interact edin<br>
                → Həftənin ən yaxşı saatları: Çərşənbə axşamı-Cümə arası, 8:00-10:00
            </div>
            """, unsafe_allow_html=True)


# ━━━━━━━━━━━ TAB 2: Hook Lab ━━━━━━━━━━━
with tab2:
    if not st.session_state.api_key_set:
        st.warning("⚠️ Zəhmət olmasa sidebar-dan Groq API Key daxil edin.")
    else:
        st.markdown("### 🎣 Hook Lab — Viral Açılış Generator")
        st.caption(
            "Postunuzun ilk 2 sətrini daxil edin, AI sizə 3 fərqli "
            "psixoloji triggerlə alternativ hook-lar təklif edəcək."
        )

        current_hook = st.text_area(
            "Cari Hook / Açılış Sətirləri",
            placeholder="Məs: I spent 5 years building something nobody wanted.\nHere's what I learned.",
            height=100
        )

        hook_tone = st.selectbox(
            "Hook Tonu",
            ["Professional", "Storytelling", "Controversial", "Educational", "Minimalist"],
            key="hook_tone"
        )

        if st.button("🎯 Alternativ Hook-lar Yarat", use_container_width=True, disabled=not current_hook):
            with st.spinner("🧠 AI hook alternativləri hazırlayır..."):
                response_area = st.empty()
                full_response = ""
                for chunk in st.session_state.ai_engine.improve_hook_stream(current_hook, hook_tone):
                    full_response += chunk
                    response_area.markdown(full_response + "▌")
                response_area.markdown(full_response)

        # Hook formulas reference
        with st.expander("📚 Hook Formulaları (Referans)"):
            st.markdown("""
**1. 🎭 Contrarian (Əks Fikir)**
> "Everyone says X. They're wrong. Here's why."

**2. 📖 Story Opener (Hekayə Açılışı)**
> "3 years ago, I [dramatic event]. It changed everything."

**3. 📊 Shocking Stat (Şok Statistika)**
> "[Surprising number] that will change how you think about [topic]."

**4. ⚡ Direct Challenge (Birbaşa Çağırış)**
> "Stop doing X. Right now. Here's why it's killing your [result]."

**5. 🔮 Curiosity Gap (Maraq Boşluğu)**
> "I discovered something that changed my career. But it's not what you think."

**6. ❓ Question Hook (Sual)**
> "What if everything you know about [topic] is wrong?"

**7. 📋 List Hook (Siyahı)**
> "I've [done X] for [Y years]. Here are [N] things I wish I knew earlier."
            """)


# ━━━━━━━━━━━ TAB 3: Post Analyzer ━━━━━━━━━━━
with tab3:
    if not st.session_state.api_key_set:
        st.warning("⚠️ Zəhmət olmasa sidebar-dan Groq API Key daxil edin.")
    else:
        st.markdown("### 🔍 Post Analiz — Engagement Optimallaşdırma")
        st.caption(
            "Mövcud LinkedIn postunuzu yapışdırın, AI onu analiz edib "
            "engagement-i artırmaq üçün konkret təkliflər verəcək."
        )

        post_to_analyze = st.text_area(
            "Analiz üçün LinkedIn Postu",
            placeholder="Postunuzu buraya yapışdırın...",
            height=200
        )

        if st.button("🔎 Analiz Et", use_container_width=True, disabled=not post_to_analyze):
            with st.spinner("🧠 AI postunuzu analiz edir..."):
                response_area = st.empty()
                full_response = ""
                for chunk in st.session_state.ai_engine.analyze_post_stream(post_to_analyze):
                    full_response += chunk
                    response_area.markdown(full_response + "▌")
                response_area.markdown(full_response)


# ━━━━━━━━━━━ TAB 4: History ━━━━━━━━━━━
with tab4:
    st.markdown("### 📚 Post Tarixçəsi")

    if not st.session_state.post_history:
        st.info("📝 Hələ heç bir post yaradılmayıb. 'Post Yarat' tabından başlayın.")
    else:
        for i, entry in enumerate(st.session_state.post_history):
            with st.expander(
                f"📄 {entry['topic'][:60]}{'...' if len(entry['topic']) > 60 else ''} "
                f"— {entry['tone']} | {entry['audience']} | {entry['length']}",
                expanded=(i == 0)
            ):
                # Post metadata
                st.markdown(f"""
                <div style="display: flex; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 1rem;">
                    <div class="stat-badge">🎨 {entry['tone']}</div>
                    <div class="stat-badge">🎯 {entry['audience']}</div>
                    <div class="stat-badge">📏 {entry['length']}</div>
                    <div class="stat-badge">📝 {len(entry['post'].split())} söz</div>
                </div>
                """, unsafe_allow_html=True)

                # Post content
                post_escaped = (
                    entry['post']
                    .replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                    .replace("\n", "<br>")
                )
                st.markdown(
                    f'<div class="post-preview">{post_escaped}</div>',
                    unsafe_allow_html=True
                )

                # Copy
                st.code(entry['post'], language=None)

        # Clear history
        if st.button("🗑️ Tarixçəni Təmizlə", use_container_width=True):
            st.session_state.post_history = []
            st.rerun()
