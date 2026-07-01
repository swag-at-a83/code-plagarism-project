import streamlit as st

def apply_styles():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400&display=swap');

    /* Global */
    html, body, [class*="css"] {
        font-family: 'Space Grotesk', sans-serif !important;
        background-color: #080c14 !important;
        color: #e2e8f0 !important;
    }

    .stApp {
        background-color: #080c14 !important;
        background-image:
            linear-gradient(rgba(99,179,237,0.04) 1px, transparent 1px),
            linear-gradient(90deg, rgba(99,179,237,0.04) 1px, transparent 1px);
        background-size: 40px 40px;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: rgba(15,23,42,0.95) !important;
        border-right: 1px solid rgba(255,255,255,0.06) !important;
    }

    /* Headings */
    h1, h2, h3 { color: #ffffff !important; font-family: 'Space Grotesk', sans-serif !important; }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #06b6d4, #3b82f6) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.2s !important;
    }
    .stButton > button:hover {
        box-shadow: 0 6px 20px rgba(6,182,212,0.3) !important;
        transform: translateY(-1px) !important;
    }

    /* Inputs */
    .stTextInput > div > div > input {
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 10px !important;
        color: #e2e8f0 !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: rgba(6,182,212,0.5) !important;
        box-shadow: 0 0 0 3px rgba(6,182,212,0.1) !important;
    }

    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #06b6d4, #3b82f6) !important;
        border-radius: 10px !important;
    }

    /* Download button */
    .stDownloadButton > button {
        background: rgba(6,182,212,0.1) !important;
        color: #22d3ee !important;
        border: 1px solid rgba(6,182,212,0.3) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }

    /* Hide Streamlit branding */
    #MainMenu, footer, header { visibility: hidden; }

    /* ── FILE UPLOADER — dark theme fix ── */
    [data-testid="stFileUploader"] {
        background: rgba(15,23,42,0.8) !important;
        border: 1px dashed rgba(6,182,212,0.3) !important;
        border-radius: 12px !important;
    }
    [data-testid="stFileUploader"]:hover {
        border-color: rgba(6,182,212,0.6) !important;
        background: rgba(6,182,212,0.04) !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        background: rgba(15,23,42,0.8) !important;
    }
    [data-testid="stFileUploaderDropzoneInstructions"] {
        color: #64748b !important;
    }
    /* Browse files button */
    [data-testid="stFileUploaderDropzone"] button {
        background: rgba(6,182,212,0.1) !important;
        color: #22d3ee !important;
        border: 1px solid rgba(6,182,212,0.3) !important;
        border-radius: 8px !important;
    }

    /* ── SIDEBAR — better styling ── */
    section[data-testid="stSidebar"] .stRadio > label {
        font-size: 13px !important;
        color: #94a3b8 !important;
        padding: 8px 12px !important;
        border-radius: 8px !important;
        display: block !important;
        transition: all 0.2s !important;
    }
    section[data-testid="stSidebar"] .stRadio > div > label:has(input:checked) {
        background: rgba(6,182,212,0.1) !important;
        color: #22d3ee !important;
        border-left: 3px solid #22d3ee !important;
    }
    section[data-testid="stSidebar"] [data-testid="stRadioLabel"] {
        color: #64748b !important;
        font-size: 11px !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
        margin-bottom: 8px !important;
    }

    /* ── CAPTION — better visibility ── */
    [data-testid="stCaptionContainer"] {
        color: #475569 !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 11px !important;
        margin-bottom: 16px !important;
    }

    /* ── COLUMNS gap ── */
    [data-testid="stHorizontalBlock"] {
        gap: 16px !important;
    }

    /* ── HIDE anchor link arrow on ALL headings ── */
    h1 a, h2 a, h3 a { display: none !important; }
    .stMarkdown a[href^="#"] { display: none !important; }
    [data-testid="stHeadingWithActionElements"] a { display: none !important; }
    [data-testid="stHeadingWithActionElements"] button { display: none !important; }
    [data-testid="stHeadingWithActionElements"] svg { display: none !important; }
    /* Catch all anchor icons streamlit injects */
    .stApp a[data-testid="stHeadingLink"] { display: none !important; }
    a[data-testid="stHeadingLink"] { display: none !important; }

    /* ── SIDEBAR radio — hide circles only, keep text visible ── */
    section[data-testid="stSidebar"] .stRadio [data-testid="stWidgetLabel"] {
        display: none !important;
    }
    section[data-testid="stSidebar"] .stRadio > div {
        display: flex !important;
        flex-direction: column !important;
        gap: 4px !important;
    }
    section[data-testid="stSidebar"] .stRadio input[type="radio"] {
        display: none !important;
    }
    /* Hide only the circle dot — keep the text span visible */
    section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
        display: none !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:last-child {
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:last-child p {
        display: block !important;
        visibility: visible !important;
        color: #64748b !important;
        font-size: 13px !important;
        font-weight: 500 !important;
        margin: 0 !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label {
        padding: 10px 14px !important;
        border-radius: 8px !important;
        cursor: pointer !important;
        transition: all 0.2s !important;
        border-left: 3px solid transparent !important;
        display: flex !important;
        align-items: center !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
        background: rgba(6,182,212,0.06) !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover p {
        color: #94a3b8 !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
        background: rgba(6,182,212,0.1) !important;
        border-left: 3px solid #22d3ee !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {
        color: #22d3ee !important;
    }

    /* ── RUN CHECK button — full width prominent ── */
    [data-testid="stButton"] > button[kind="secondary"] {
        width: 100% !important;
        padding: 14px !important;
        font-size: 15px !important;
        letter-spacing: 0.3px !important;
    }

    </style>
    """, unsafe_allow_html=True)


def welcome_page_html():
    return """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=JetBrains+Mono:wght@400&display=swap');
    .pg { font-family:'Space Grotesk',sans-serif; padding: 20px; }
    .pg-badge {
        display:inline-flex; align-items:center; gap:8px;
        background:rgba(59,130,246,0.1); border:1px solid rgba(59,130,246,0.25);
        border-radius:20px; padding:5px 16px; font-size:11px; color:#60a5fa;
        font-family:'JetBrains Mono',monospace; margin-bottom:28px;
    }
    .pg-dot { width:6px; height:6px; background:#3b82f6; border-radius:50%; display:inline-block; animation:pgpulse 2s infinite; }
    @keyframes pgpulse { 0%,100%{opacity:1} 50%{opacity:0.3} }
    .pg-title { font-size:44px; font-weight:700; line-height:1.12; margin-bottom:16px; letter-spacing:-0.5px; }
    .pg-white { color:#ffffff; display:block; }
    .pg-grad  { display:block; background:linear-gradient(135deg,#60a5fa,#8b5cf6,#06b6d4); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }
    .pg-desc  { font-size:14px; color:#64748b; line-height:1.8; margin-bottom:40px; max-width:480px; }
    .pg-steps { display:flex; flex-direction:column; gap:0; margin-bottom:40px; }
    .pg-step  { display:flex; align-items:flex-start; gap:14px; padding-bottom:24px; position:relative; }
    .pg-step:not(:last-child)::after { content:''; position:absolute; left:16px; top:36px; width:2px; height:24px; background:rgba(255,255,255,0.06); }
    .pg-num   { width:34px; height:34px; flex-shrink:0; border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:12px; font-weight:600; font-family:'JetBrains Mono',monospace; }
    .n1 { background:rgba(59,130,246,0.15); color:#60a5fa; border:1px solid rgba(59,130,246,0.2); }
    .n2 { background:rgba(139,92,246,0.15); color:#a78bfa; border:1px solid rgba(139,92,246,0.2); }
    .n3 { background:rgba(6,182,212,0.15);  color:#22d3ee; border:1px solid rgba(6,182,212,0.2); }
    .pg-step-title { font-size:14px; font-weight:600; color:#e2e8f0; margin-bottom:2px; }
    .pg-step-desc  { font-size:12px; color:#475569; }
    .pg-langs { display:flex; gap:8px; flex-wrap:wrap; }
    .lt { font-family:'JetBrains Mono',monospace; font-size:11px; padding:4px 12px; border-radius:4px; font-weight:500; }
    .py  { background:rgba(59,130,246,0.12); color:#60a5fa; border:1px solid rgba(59,130,246,0.2); }
    .jav { background:rgba(249,115,22,0.12); color:#fb923c; border:1px solid rgba(249,115,22,0.2); }
    .c   { background:rgba(139,92,246,0.12); color:#a78bfa; border:1px solid rgba(139,92,246,0.2); }
    .cpp { background:rgba(236,72,153,0.12); color:#f472b6; border:1px solid rgba(236,72,153,0.2); }
    .js  { background:rgba(250,204,21,0.12); color:#fbbf24; border:1px solid rgba(250,204,21,0.2); }
    </style>

    <div class="pg">
      <div class="pg-badge"><span class="pg-dot"></span> v2.0 — Final Year Project</div>
      <h1 class="pg-title">
        <span class="pg-white">Code Plagiarism</span>
        <span class="pg-grad">Detection System</span>
      </h1>
      <p class="pg-desc">
        An intelligent academic integrity platform using multi-layer AST analysis
        to detect code plagiarism across 5 programming languages.
      </p>
      <div class="pg-steps">
        <div class="pg-step">
          <div class="pg-num n1">01</div>
          <div><div class="pg-step-title">Upload Code Files</div><div class="pg-step-desc">Submit two student files — Python, Java, C, C++ or JavaScript</div></div>
        </div>
        <div class="pg-step">
          <div class="pg-num n2">02</div>
          <div><div class="pg-step-title">Deep Analysis</div><div class="pg-step-desc">5-layer AST engine compares structure, logic and control flow</div></div>
        </div>
        <div class="pg-step">
          <div class="pg-num n3">03</div>
          <div><div class="pg-step-title">Instant Report</div><div class="pg-step-desc">Get similarity score, AI explanation and downloadable PDF report</div></div>
        </div>
      </div>
      <div class="pg-langs">
        <span class="lt py">.py Python</span>
        <span class="lt jav">.java Java</span>
        <span class="lt c">.c C</span>
        <span class="lt cpp">.cpp C++</span>
        <span class="lt js">.js JavaScript</span>
      </div>
    </div>
    """
