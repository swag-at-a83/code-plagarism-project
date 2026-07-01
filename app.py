import streamlit as st
from ui_styles import apply_styles
import pandas as pd
import os
from dotenv import load_dotenv
from report_generator import generate_pdf_report
from ai_scorer import (
    get_ai_suspicion_score,
    batch_ai_risk_summary
)
from plagiarism import calculate_similarity_detailed, calculate_similarity
from smart_ai_explainer import generate_smart_explanation
from diff_viewer import generate_diff_html
from auth_db import restore_user
import seaborn as sns
import matplotlib.pyplot as plt

from auth_db import (
    register_user, login_user, save_history,
    get_history, get_user_stats,
    reset_password,
    get_all_users,
    delete_user,
    set_user_status,
    update_user_role,
    get_all_history,
    create_otp,
    verify_otp
)

# ---------------- CONFIG ----------------
st.set_page_config(page_title="Code Plagiarism System", layout="wide")
load_dotenv()
apply_styles()

TEACHER_SECRET = os.getenv("TEACHER_SECRET", "TEACHER123")
ADMIN_SECRET = os.getenv("ADMIN_SECRET", "ADMIN123")

# ---------------- SESSION INIT ----------------
st.session_state.setdefault("page", "welcome")
st.session_state.setdefault("username", "")
st.session_state.setdefault("user_id", None)
st.session_state.setdefault("role", "")

st.session_state.setdefault("last_similarity", 0.0)
st.session_state.setdefault("last_level", "")
st.session_state.setdefault("last_diff", "")
st.session_state.setdefault("last_explanation", "")
# ✅ BUG FIX 1: These two were missing from session init — caused KeyError on first load
st.session_state.setdefault("last_breakdown", {})
st.session_state.setdefault("last_ai_result", None)
st.session_state.setdefault("last_language", "PYTHON")


# ---------------- WELCOME ----------------
def welcome_page():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=JetBrains+Mono:wght@400&display=swap');
    html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif !important; }

    .pg-badge {
        display:inline-flex; align-items:center; gap:8px;
        background:rgba(59,130,246,0.1); border:1px solid rgba(59,130,246,0.25);
        border-radius:20px; padding:5px 16px;
        font-size:11px; color:#60a5fa;
        font-family:'JetBrains Mono',monospace; margin-bottom:16px;
    }
    .pg-dot { width:6px; height:6px; background:#3b82f6; border-radius:50%; display:inline-block; animation:pgp 2s infinite; }
    @keyframes pgp { 0%,100%{opacity:1} 50%{opacity:0.3} }
    .pg-title { font-size:38px; font-weight:700; line-height:1.12; margin-bottom:12px; letter-spacing:-0.5px; }
    .pg-white { color:#ffffff; display:block; }
    .pg-grad  { display:block; background:linear-gradient(135deg,#60a5fa,#8b5cf6,#06b6d4); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }
    .pg-desc  { font-size:13px; color:#64748b; line-height:1.8; margin-bottom:28px; }
    .pg-steps { display:flex; flex-direction:column; margin-bottom:28px; }
    .pg-step  { display:flex; align-items:flex-start; gap:14px; padding-bottom:18px; position:relative; }
    .pg-step:not(:last-child)::after { content:''; position:absolute; left:16px; top:34px; width:2px; height:18px; background:rgba(255,255,255,0.06); }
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

    .w-card {
        background:rgba(15,23,42,0.9);
        border:1px solid rgba(255,255,255,0.07);
        border-radius:20px; padding:32px 28px;
        margin-top:60px;
    }
    .w-logo { display:flex; align-items:center; gap:10px; margin-bottom:20px; }
    .w-logo-icon { width:36px; height:36px; border-radius:10px; background:linear-gradient(135deg,#3b82f6,#8b5cf6); display:flex; align-items:center; justify-content:center; font-size:18px; }
    .w-logo-name { font-size:14px; font-weight:600; color:#e2e8f0; }
    .w-logo-sub  { font-size:11px; color:#475569; font-family:monospace; }
    .w-title { font-size:22px; font-weight:700; color:#f1f5f9; margin-bottom:6px; }
    .w-sub   { font-size:13px; color:#475569; margin-bottom:24px; }
    </style>
    """, unsafe_allow_html=True)

    col_left, col_right = st.columns([1.3, 1])

    with col_left:
        st.markdown("""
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
        """, unsafe_allow_html=True)

    with col_right:
        st.markdown("""
        <div class="w-card">
          <div class="w-logo">
            <div class="w-logo-icon">🔍</div>
            <div>
              <div class="w-logo-name">PlagiarismDetect</div>
              <div class="w-logo-sub">// academic integrity system</div>
            </div>
          </div>
          <div class="w-title">Welcome</div>
          <div class="w-sub">Sign in or create a new account to continue</div>
        </div>
        """, unsafe_allow_html=True)

        # Real Streamlit buttons — directly in right column, right below card
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Sign In", use_container_width=True, key="wb_login"):
                st.session_state.page = "login"
                st.rerun()
        with c2:
            if st.button("Register", use_container_width=True, key="wb_reg"):
                st.session_state.page = "register"
                st.rerun()

def login_page():
    st.title("Login")

    u = st.text_input("Username")
    p = st.text_input("Password", type="password")

    if st.button("Login"):
        user = login_user(u, p)
        if user:
            st.session_state.username = u
            st.session_state.user_id = user["user_id"]
            st.session_state.role = user["role"]
            st.session_state.page = "dashboard"
            st.rerun()
        else:
            st.error("Invalid credentials")

    if st.button("Back"):
        st.session_state.page = "welcome"
        st.rerun()


# ---------------- REGISTER ----------------
def register_page():
    st.title("Register")

    u = st.text_input("Username")
    p = st.text_input("Password", type="password")
    email = st.text_input("Email")

    role = st.selectbox("Role", ["Student", "Teacher", "Admin"])

    secret = ""
    if role == "Teacher":
        secret = st.text_input("Teacher Secret", type="password")
    if role == "Admin":
        secret = st.text_input("Admin Secret", type="password")

    if st.button("Create Account"):
        if role == "Teacher" and secret != TEACHER_SECRET:
            st.error("Wrong teacher secret")
        elif role == "Admin" and secret != ADMIN_SECRET:
            st.error("Wrong admin secret")
        else:
            ok = register_user(u, p, email, role.lower())
            if ok:
                st.success("Account created!")
            else:
                st.error("Username exists")

    if st.button("Back"):
        st.session_state.page = "welcome"
        st.rerun()


# ---------------- DASHBOARD ----------------
def dashboard():
    st.session_state.setdefault("confirm_delete_id", None)
    st.sidebar.markdown("""
    <div style="padding:16px 0 24px 0;border-bottom:1px solid rgba(255,255,255,0.06);margin-bottom:16px;">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:4px;">
            <div style="width:32px;height:32px;border-radius:8px;background:linear-gradient(135deg,#06b6d4,#3b82f6);display:flex;align-items:center;justify-content:center;font-size:16px;">🔍</div>
            <div>
                <div style="font-size:13px;font-weight:600;color:#e2e8f0;">PlagiarismDetect</div>
                <div style="font-size:10px;color:#475569;font-family:monospace;">v2.0</div>
            </div>
        </div>
        <div style="margin-top:12px;font-size:11px;color:#475569;text-transform:uppercase;letter-spacing:1px;">Navigation</div>
    </div>
    """, unsafe_allow_html=True)

    menu = ["Checker", "History", "Profile"]

    if st.session_state.role == "teacher":
        menu.append("Teacher Dashboard")
    if st.session_state.role == "admin":
        menu.append("Admin Panel")

    menu.append("Logout")

    choice = st.sidebar.radio("", menu)

    if choice == "Logout":
        st.session_state.clear()
        st.rerun()

    # ---------------- CHECKER ----------------
    if choice == "Checker":
        st.markdown("""
        <div style="margin-bottom:24px;">
            <div style="display:flex;align-items:center;gap:12px;margin-bottom:8px;">
                <div style="width:40px;height:40px;border-radius:10px;background:linear-gradient(135deg,#06b6d4,#3b82f6);display:flex;align-items:center;justify-content:center;font-size:20px;">🔍</div>
                <div>
                    <h2 style="margin:0;color:#ffffff;font-size:24px;font-weight:700;">Code Similarity Checker</h2>
                    <p style="margin:0;color:#475569;font-size:12px;font-family:monospace;">// upload two files to compare</p>
                </div>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px;">
                <span style="background:rgba(59,130,246,0.12);color:#60a5fa;border:1px solid rgba(59,130,246,0.2);font-family:monospace;font-size:11px;padding:3px 10px;border-radius:4px;">.py Python</span>
                <span style="background:rgba(249,115,22,0.12);color:#fb923c;border:1px solid rgba(249,115,22,0.2);font-family:monospace;font-size:11px;padding:3px 10px;border-radius:4px;">.java Java</span>
                <span style="background:rgba(139,92,246,0.12);color:#a78bfa;border:1px solid rgba(139,92,246,0.2);font-family:monospace;font-size:11px;padding:3px 10px;border-radius:4px;">.c C</span>
                <span style="background:rgba(236,72,153,0.12);color:#f472b6;border:1px solid rgba(236,72,153,0.2);font-family:monospace;font-size:11px;padding:3px 10px;border-radius:4px;">.cpp C++</span>
                <span style="background:rgba(250,204,21,0.12);color:#fbbf24;border:1px solid rgba(250,204,21,0.2);font-family:monospace;font-size:11px;padding:3px 10px;border-radius:4px;">.js JavaScript</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        f1 = col1.file_uploader("File 1", type=["py", "java", "c", "cpp", "js", "jsx", "cc", "cxx"])
        f2 = col2.file_uploader("File 2", type=["py", "java", "c", "cpp", "js", "jsx", "cc", "cxx"])

        if st.button("Run Check", use_container_width=True):
            if not f1 or not f2:
                st.warning("Upload both files")
            else:
                f1.seek(0)
                f2.seek(0)
                code1 = f1.read().decode("utf-8")
                code2 = f2.read().decode("utf-8")

                detected_lang = f1.name.rsplit(".", 1)[-1].upper() if "." in f1.name else "PY"
                with st.spinner(f"Analysing {detected_lang} files..."):
                    sim, level, norm1, norm2, breakdown = calculate_similarity_detailed(
                        code1, code2,
                        filename1=f1.name,
                        filename2=f2.name
                    )

                detected = breakdown.get("language", "UNKNOWN")
                st.session_state["last_language"] = detected

                # Warn teacher if language could not be detected
                if detected == "UNKNOWN" or sim == 0.0:
                    st.warning("⚠️ Could not detect language or files are empty. Please upload valid .py .java .c .cpp or .js files.")

                save_history(st.session_state.user_id, sim, level)

                diff_html = generate_diff_html(code1, code2)

                ai_result = None
                if sim >= 40:
                    with st.spinner("Running AI suspicion analysis..."):
                        ai_result = get_ai_suspicion_score(code1, code2, sim, breakdown)

                st.session_state["last_similarity"]  = sim
                st.session_state["last_level"]       = level
                st.session_state["last_diff"]        = diff_html
                st.session_state["last_breakdown"]   = breakdown
                st.session_state["last_ai_result"]   = ai_result
                # Only generate explanation when similarity is meaningful
                if sim > 0:
                    st.session_state["last_explanation"] = generate_smart_explanation(code1, code2, sim)
                else:
                    st.session_state["last_explanation"] = ""

        # ---------------- DISPLAY RESULTS ----------------
        # ✅ BUG FIX 2: Both blocks now use the same condition and same indent level
        if st.session_state["last_diff"]:

            similarity = st.session_state["last_similarity"]
            diff_html  = st.session_state["last_diff"]

            # -------- RISK LOGIC --------
            # ✅ BUG FIX 3: 'risk' and 'risk_color' were missing entirely — caused NameError on PDF generation
            if similarity >= 80:
                risk = "🔴 High Risk"
                risk_color = "#ef4444"
            elif similarity >= 50:
                risk = "🟡 Medium Risk"
                risk_color = "#facc15"
            else:
                risk = "🟢 Low Risk"
                risk_color = "#22c55e"

            # -------- SCORE CARD --------
            # Language badge
            lang = st.session_state.get("last_language", "PYTHON")
            lang_colors = {
                "PYTHON": "#3b82f6",
                "JAVA": "#f97316",
                "C": "#8b5cf6",
                "CPP": "#ec4899",
                "JAVASCRIPT": "#facc15"
            }
            lang_color = lang_colors.get(lang, "#6b7280")
            st.markdown(f'''<div style="margin-bottom:10px;">
                <span style="background:{lang_color};color:black;padding:4px 14px;
                border-radius:20px;font-size:13px;font-weight:600;">
                {lang} file detected</span></div>''', unsafe_allow_html=True)

            st.markdown("### Similarity Analysis")
            st.progress(similarity / 100)

            st.markdown(f"""
            <div style="background:#111827;padding:20px;border-radius:14px;border:1px solid #374151;margin-top:15px;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <div>
                        <div style="font-size:14px;color:#9ca3af;">Similarity Score</div>
                        <div style="font-size:30px;font-weight:700;color:{risk_color};">{similarity:.2f}%</div>
                    </div>
                    <div style="background:{risk_color};padding:10px 18px;border-radius:10px;font-weight:600;color:black;">
                        {risk}
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.divider()

            # -------- AI SUSPICION CARD --------
            if st.session_state.get("last_ai_result"):
                ai = st.session_state["last_ai_result"]
                # Skip display if API call failed
                if "API error" in ai.get("explanation", "") or "Unable to parse" in str(ai.get("techniques_detected", [])):
                    st.info("💡 AI Suspicion Analysis unavailable — add ANTHROPIC_API_KEY to .env to enable.")
                else:
                    suspicion   = ai["suspicion_score"]
                    confidence  = ai["confidence"]
                    techniques  = ai["techniques_detected"]
                    explanation = ai["explanation"]
                    recommend   = ai["recommendation"]
                    suspicious  = ai["most_suspicious_section"]

                    if suspicion >= 80:
                        ai_color = "#ef4444"
                    elif suspicion >= 50:
                        ai_color = "#facc15"
                    else:
                        ai_color = "#22c55e"

                    st.markdown("### AI Suspicion Analysis")

                    st.markdown(f"""
                    <div style="background:#111827;padding:20px;border-radius:14px;border:1px solid #374151;margin-top:10px;">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
                            <div>
                                <div style="font-size:13px;color:#9ca3af;">AI Suspicion Score</div>
                                <div style="font-size:28px;font-weight:700;color:{ai_color};">{suspicion}/100</div>
                            </div>
                            <div style="background:{ai_color};padding:8px 16px;border-radius:8px;font-weight:600;color:black;">
                                {confidence} Confidence
                            </div>
                        </div>
                        <div style="margin-bottom:12px;">
                            <div style="font-size:13px;color:#9ca3af;margin-bottom:6px;">Techniques Detected</div>
                            <div style="display:flex;flex-wrap:wrap;gap:8px;">
                                {"".join(f'<span style="background:#1f2937;border:1px solid #374151;padding:4px 10px;border-radius:6px;font-size:12px;">{t}</span>' for t in techniques)}
                            </div>
                        </div>
                        <div style="margin-bottom:12px;">
                            <div style="font-size:13px;color:#9ca3af;margin-bottom:4px;">AI Explanation</div>
                            <div style="font-size:14px;line-height:1.6;">{explanation}</div>
                        </div>
                        <div style="background:#1f2937;padding:12px;border-radius:8px;margin-bottom:12px;">
                            <div style="font-size:13px;color:#9ca3af;margin-bottom:4px;">Most Suspicious Section</div>
                            <code style="font-size:12px;color:#e2e8f0;">{suspicious}</code>
                        </div>
                        <div style="border-top:1px solid #374151;padding-top:12px;">
                            <div style="font-size:13px;color:#9ca3af;margin-bottom:4px;">Recommendation</div>
                            <div style="font-size:14px;color:#facc15;">{recommend}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.divider()

            # -------- SMART AI EXPLANATION --------
            if st.session_state.get("last_explanation"):
                st.markdown(f'''
                <div style="background:#111827;padding:20px;border-radius:14px;
                border:1px solid #1e293b;margin:8px 0 16px 0;">
                    <div style="font-size:11px;color:#475569;text-transform:uppercase;
                    letter-spacing:1px;margin-bottom:8px;font-family:monospace;">
                    Smart Explanation</div>
                    <div style="font-size:14px;line-height:1.8;color:#94a3b8;">
                    {st.session_state["last_explanation"]}</div>
                </div>
                ''', unsafe_allow_html=True)
            # -------- PDF DOWNLOAD --------
            pdf_buffer = generate_pdf_report(
                st.session_state.username,
                similarity,
                risk
            )

            st.download_button(
                label="📄 Download PDF Report",
                data=pdf_buffer,
                file_name="Plagiarism_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

            st.divider()

            # -------- DIFF COLOR LEGEND --------
            st.markdown("""
            <div style="background:#111827;padding:15px;border-radius:12px;border:1px solid #374151;margin-bottom:15px;">
                <div style="font-size:15px;font-weight:600;margin-bottom:8px;">Code Difference Legend</div>
                <div style="display:flex;gap:25px;flex-wrap:wrap;">
                    <div style="display:flex;align-items:center;gap:8px;">
                        <div style="width:18px;height:18px;background:rgba(34,197,94,0.4);border-radius:4px;"></div>
                        <span>Added Code</span>
                    </div>
                    <div style="display:flex;align-items:center;gap:8px;">
                        <div style="width:18px;height:18px;background:rgba(239,68,68,0.4);border-radius:4px;"></div>
                        <span>Removed Code</span>
                    </div>
                    <div style="display:flex;align-items:center;gap:8px;">
                        <div style="width:18px;height:18px;background:rgba(234,179,8,0.4);border-radius:4px;"></div>
                        <span>Modified Code</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # -------- DIFF VIEWER --------
            wrapped_html = f"""
            <html><head><style>
            body {{ background:#0f172a; color:white; font-family:Segoe UI; }}
            .diff-wrapper {{ max-height:75vh; overflow-y:auto; border-radius:14px; border:1px solid #1e293b; padding:15px; }}
            .diff_add {{ background:rgba(34,197,94,0.2); }}
            .diff_sub {{ background:rgba(239,68,68,0.2); }}
            .diff_chg {{ background:rgba(234,179,8,0.2); }}
            .legend {{ display:none !important; }}
            </style></head>
            <body><div class="diff-wrapper">{diff_html}</div></body></html>
            """
            st.components.v1.html(wrapped_html, height=600, scrolling=True)

    # ---------------- HISTORY ----------------
    if choice == "History":
        df = pd.DataFrame(
            get_history(st.session_state.user_id),
            columns=["Similarity", "Result", "Time"]
        )
        st.dataframe(df, use_container_width=True)

    # ---------------- PROFILE ----------------
    if choice == "Profile":
        total, avg, _ = get_user_stats(st.session_state.user_id)
        st.metric("Username", st.session_state.username)
        st.metric("Checks", total or 0)
        st.metric("Avg Similarity", f"{avg:.2f}%" if avg else "0%")

    # ---------------- TEACHER DASHBOARD ----------------
    if choice == "Teacher Dashboard":
        st.header("Teacher Dashboard")
        st.subheader("Batch Plagiarism Detection")

        uploaded_files = st.file_uploader(
            "Upload multiple student files",
            type=["py", "java", "c", "cpp", "js", "jsx", "cc", "cxx"],
            accept_multiple_files=True
        )

        if st.button("Run Batch Plagiarism Check"):
            if not uploaded_files or len(uploaded_files) < 2:
                st.warning("Please upload at least 2 files.")
            else:
                codes = {}
                for file in uploaded_files:
                    codes[file.name] = file.read().decode("utf-8")

                files = list(codes.keys())
                matrix = []

                for fa in files:
                    row = []
                    for fb in files:
                        if fa == fb:
                            row.append(100)
                        else:
                            # ✅ BUG FIX 4: calculate_similarity returns 4 values, not 5
                            # calculate_similarity_detailed returns 5 — use the right one here
                            sim, _, _, _ = calculate_similarity(codes[fa], codes[fb], filename1=fa, filename2=fb)
                            row.append(sim)
                    matrix.append(row)

                df_results = pd.DataFrame(matrix, index=files, columns=files)

                st.subheader("Plagiarism Matrix")
                st.dataframe(df_results, use_container_width=True)

                st.subheader("Plagiarism Heatmap")
                fig, ax = plt.subplots()
                sns.heatmap(df_results, annot=True, cmap="Reds", ax=ax)
                st.pyplot(fig)

                # ✅ BUG FIX 5: f1/f2 variable names clashed with file uploader widgets above
                # Renamed loop variables to fa/fb to avoid conflict
                high_risk_pairs = []
                for i, fa in enumerate(files):
                    for j, fb in enumerate(files):
                        if i < j and matrix[i][j] >= 80:
                            high_risk_pairs.append({
                                "file1": fa,
                                "file2": fb,
                                "score": matrix[i][j]
                            })

                if high_risk_pairs:
                    st.subheader("AI Batch Risk Summary")
                    with st.spinner("Generating AI summary..."):
                        summary = batch_ai_risk_summary(high_risk_pairs)
                    st.info(summary)

        all_history = get_all_history()

        if not all_history:
            st.info("No student submissions yet.")
            return

        df = pd.DataFrame(
            all_history,
            columns=["Username", "Similarity", "Result", "Time"]
        )
        st.dataframe(df, use_container_width=True)
        st.divider()

        st.subheader("Overall Statistics")
        high_cases     = df[df["Similarity"] >= 80].shape[0]
        moderate_cases = df[(df["Similarity"] >= 50) & (df["Similarity"] < 80)].shape[0]
        low_cases      = df[df["Similarity"] < 50].shape[0]

        col1, col2, col3 = st.columns(3)
        col1.metric("High Similarity Cases", high_cases)
        col2.metric("Moderate Cases", moderate_cases)
        col3.metric("Low Cases", low_cases)

    # ---------------- ADMIN PANEL ----------------
    if choice == "Admin Panel":
        st.header("Admin Panel")

        users = get_all_users()

        if isinstance(users, pd.DataFrame):
            df_users = users.copy()
        else:
            df_users = pd.DataFrame(
                users,
                columns=["ID", "Username", "Role", "Status", "Created At"]
            )

        if df_users.empty:
            st.info("No users found.")
            return

        st.dataframe(df_users, use_container_width=True)
        st.divider()

        user_map = dict(zip(df_users["Username"], df_users["ID"]))
        usernames = list(user_map.keys())

        # DELETE USER
        st.subheader("Delete User (Soft Delete)")
        delete_username = st.selectbox("Select user", usernames, key="delete_user_select")
        delete_user_id  = user_map[delete_username]

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Delete User"):
                st.session_state.confirm_delete_id = delete_user_id
                st.warning("Press CONFIRM to soft delete")
        with col2:
            if (
                st.session_state.confirm_delete_id == delete_user_id
                and st.button("CONFIRM DELETE")
            ):
                delete_user(delete_user_id)
                st.toast(f"🗑️ {delete_username} moved to recovery bin", icon="⚠️")
                st.session_state.confirm_delete_id = None
                st.rerun()

        st.divider()

        # UPDATE ROLE
        st.subheader("Update User Role")
        role_username = st.selectbox("Select user", usernames, key="role_user_select")
        role_user_id  = user_map[role_username]
        new_role      = st.selectbox("New Role", ["student", "teacher", "admin"])

        if st.button("Update Role"):
            update_user_role(role_user_id, new_role)
            st.toast(f"🔄 {role_username} role updated to {new_role}", icon="✅")
            st.rerun()

        st.divider()

        # USER STATUS
        st.subheader("User Status Control")
        status_username = st.selectbox("Select user", usernames, key="status_user_select")
        status_user_id  = user_map[status_username]
        status          = st.selectbox("Set Status", ["active", "disabled"])

        if st.button("Update Status"):
            set_user_status(status_user_id, status)
            st.toast(f"⚙️ {status_username} status → {status}", icon="✅")
            st.rerun()

        st.divider()

        # RECOVERY BIN
        st.subheader("♻️ Recovery Bin")
        deleted_users = df_users[df_users["Status"] == "deleted"]

        if deleted_users.empty:
            st.info("No deleted users")
        else:
            deleted_map     = dict(zip(deleted_users["Username"], deleted_users["ID"]))
            restore_username = st.selectbox("Restore user", list(deleted_map.keys()), key="restore_user_select")
            restore_user_id  = deleted_map[restore_username]

            if st.button("Restore User"):
                restore_user(restore_user_id)
                st.toast(f"✅ {restore_username} restored successfully", icon="🎉")
                st.rerun()


# ---------------- ROUTER ----------------
if st.session_state.page == "welcome":
    welcome_page()
elif st.session_state.page == "login":
    login_page()
elif st.session_state.page == "register":
    register_page()
else:
    dashboard()
