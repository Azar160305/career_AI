"""CareerAI — Your AI-Powered Career Assistant."""
import json
from html import escape

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from career.career_engine import CAREERS, recommend_careers, skill_gaps
from chatbot.chatbot_engine import ChatConfigurationError, reply
from database.database import get_analysis, initialize, list_history, save_analysis
from resume.pdf_parser import ResumePDFError, extract_text
from resume.resume_analyzer import analyze_resume
from ui.components import chips, empty_state, score_gauge
from ui.styles import apply_styles

load_dotenv()
st.set_page_config(page_title="CareerAI | Career Assistant", page_icon="✦", layout="wide", initial_sidebar_state="expanded")

NAV = ["🏠  Dashboard", "📄  Resume Analysis", "🤖  AI Career Chat", "🎯  Career Match", "📊  Skill Gap", "🎤  Interview Prep", "🗺️  Learning Roadmap", "🕘  History", "⚙️  Settings"]

def initialize_state():
    defaults = {"page": NAV[0], "theme": "Light", "analysis": None, "resume_text": "", "filename": "", "careers": [], "chat_messages": [], "chat_input": "", "interview_index": 0, "selected_role": "Data Analyst", "saved_hash": ""}
    for key, value in defaults.items():
        if key not in st.session_state: st.session_state[key] = value

def process_upload(uploaded):
    if uploaded is None: return
    import hashlib
    content = uploaded.getvalue()
    signature = hashlib.sha256(content).hexdigest()
    if signature == st.session_state.get("saved_hash"): return
    try:
        text = extract_text(content)
        analysis = analyze_resume(text)
        careers = recommend_careers(text, analysis["skills"])
        st.session_state.update({"analysis": analysis, "resume_text": text, "filename": uploaded.name, "careers": careers, "saved_hash": signature})
        try:
            save_analysis(uploaded.name, analysis, careers)
        except Exception:
            st.warning("Your resume was analyzed, but history could not be saved. Check local database permissions.")
        st.success("Resume uploaded, text extracted, and analysis is ready.")
    except ResumePDFError as exc:
        st.error(str(exc))
    except Exception as exc:
        st.error(f"We couldn't analyze this resume. Please try another PDF. Details: {exc}")

def upload_panel(key="resume_upload"):
    st.markdown('<div class="ca-card"><div class="ca-eyebrow">Resume workspace</div><h3>Upload your resume</h3><p class="ca-muted">PDF files only · Text based PDFs work best · 10 MB recommended maximum</p></div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("Choose a PDF resume", type=["pdf"], key=key)
    process_upload(uploaded)
    if st.session_state.analysis:
        st.caption(f"✓ Resume uploaded · ✓ Text extracted · ✓ Analysis ready — {st.session_state.filename}")

def active_data():
    return st.session_state.analysis

def dashboard():
    a = active_data()
    st.markdown('<div class="ca-hero"><div class="ca-eyebrow">Your AI-Powered Career Assistant</div><h1>Welcome to CareerAI 👋</h1><p class="ca-muted">Upload your resume and let AI help you understand your career opportunities.</p></div>', unsafe_allow_html=True)
    if not a:
        st.info("Upload your resume to unlock your personalized career insights.")
        upload_panel()
        return
    best = st.session_state.careers[0] if st.session_state.careers else {"role":"—","match":0}
    gaps = skill_gaps(a["skills"])
    cols = st.columns(4)
    cols[0].metric("Resume score", f'{a["score"]}/100', help="Estimated completeness score based on six resume sections.")
    cols[1].metric("Career match", f'{best["match"]}%', best["role"])
    cols[2].metric("Skills detected", len(a["skills"]))
    cols[3].metric("Skill gaps", len(gaps))
    left, right = st.columns([1, 1.4])
    with left:
        st.markdown('<div class="ca-card"><div class="ca-eyebrow">Resume health</div><h3>Your score</h3></div>', unsafe_allow_html=True)
        score_gauge(a["score"])
    with right:
        st.markdown('<div class="ca-card"><div class="ca-eyebrow">Suggested direction</div><h3>Top career matches</h3></div>', unsafe_allow_html=True)
        for c in st.session_state.careers[:3]:
            st.markdown(f'**{c["role"]}** <span class="ca-muted">{c["match"]}% match</span>', unsafe_allow_html=True)
            st.progress(c["match"] / 100)
    upload_panel("dashboard_upload")

def resume_analysis():
    a = active_data()
    st.title("Resume Intelligence")
    st.caption("A clear view of what your resume communicates today.")
    if not a:
        empty_state("analysis_upload"); upload_panel("analysis_upload_again"); return
    c1, c2 = st.columns([1, 2])
    with c1:
        st.markdown('<div class="ca-card"><div class="ca-eyebrow">Overall estimate</div><h3>Resume score</h3></div>', unsafe_allow_html=True); score_gauge(a["score"])
    with c2:
        st.markdown("### Score breakdown")
        for label, value in a["score_breakdown"].items():
            st.markdown(f"**{label}** · {round(value*100)}%")
            st.progress(float(value))
    st.markdown("### Personal information")
    p1,p2,p3 = st.columns(3); p1.metric("Name", a["name"]); p2.metric("Email", a["email"]); p3.metric("Phone", a["phone"])
    st.markdown("### Skills")
    if a["skills"]:
        grouped = {}
        for item in a["skills"]: grouped.setdefault(item["category"], []).append(item["name"])
        for category, values in grouped.items():
            st.markdown(f"**{category}**"); chips(values)
    else: st.info("No catalog skills detected. Add a skills section or review the extracted PDF text.")
    sections = [("Education",a["education"]),("Experience",a["experience"]),("Projects",a["projects"]),("Certifications",a["certifications"])]
    cols = st.columns(2)
    for i,(title,items) in enumerate(sections):
        with cols[i%2]:
            with st.container(border=True):
                st.markdown(f"#### {title}")
                if items:
                    for item in items[:8]: st.markdown(f"- {item[:260]}")
                else: st.caption(f"No {title.lower()} section detected.")
    st.markdown("### How to improve your score")
    for item in a["recommendations"]: st.markdown(f"- {item}")
    with st.expander("View extracted resume text"):
        st.text(st.session_state.resume_text[:20000])

def career_match():
    st.title("Your Best Career Paths")
    a = active_data()
    if not a: empty_state("career_upload"); upload_panel("career_upload_again"); return
    for c in st.session_state.careers:
        with st.container(border=True):
            left,right = st.columns([3,1])
            left.markdown(f"### {c['role']}  ·  {c['match']}%")
            left.caption(c["about"])
            left.progress(c["match"]/100)
            if c["matched"]:
                left.markdown("**Skills matched**"); chips(c["matched"])
            if c["missing"]:
                left.markdown("**Skills to build**"); chips(c["missing"][:5])
            if right.button("View career roadmap", key=f"roadmap_{c['role']}"):
                st.session_state.selected_role = c["role"]; st.session_state.page = NAV[6]; st.rerun()

def skill_gap_page():
    st.title("Skill Gap Analysis")
    a = active_data()
    if not a: empty_state("skills_upload"); upload_panel("skills_upload_again"); return
    roles = ["All career paths"] + [c["role"] for c in CAREERS]
    target = st.selectbox("Compare skills against", roles, index=(roles.index(st.session_state.selected_role) if st.session_state.selected_role in roles else 0))
    gaps = skill_gaps(a["skills"], None if target == "All career paths" else target)
    found = [s["name"] for s in a["skills"]]
    strong = [s for s in found if s not in {"Machine Learning","Statistics","Deep Learning","NLP"}]
    developing = [s for s in found if s in {"Machine Learning","Statistics","Deep Learning","NLP"}]
    cols = st.columns(3)
    for col,title,items,color in zip(cols,["Strong skills","Developing","Recommended to learn"],[strong,developing,gaps],['🟢','🟡','🔵']):
        with col:
            with st.container(border=True):
                st.markdown(f"### {color} {title}")
                chips(items[:14])
    st.markdown("### Recommended skills to learn")
    if gaps:
        st.dataframe(pd.DataFrame([{"Priority":i+1,"Skill":s,"Why it matters":f"Appears across target role requirements"} for i,s in enumerate(gaps[:8])]), hide_index=True, use_container_width=True)
    else: st.success("Your detected skills cover this role's skill list. Explore adjacent skills to keep building depth.")

def chat_page():
    st.title("CareerAI Assistant")
    st.caption("Ask anything about your resume and career.")
    prompts = ["What are my strongest skills?", "Which job is best for me?", "What skills am I missing?", "Improve my resume", "Generate interview questions", "What should I learn next?"]
    cols = st.columns(3)
    for i,prompt in enumerate(prompts):
        if cols[i%3].button(prompt, key=f"prompt_{i}"):
            st.session_state.chat_input = prompt
    for message in st.session_state.chat_messages:
        kind = "user" if message["role"] == "user" else "assistant"
        safe_message = escape(message["content"]).replace("\n", "<br>")
        st.markdown(f'<div class="ca-chat-{kind}">{safe_message}</div>', unsafe_allow_html=True)
    if not st.session_state.chat_messages:
        st.markdown('<div class="ca-card"><div class="ca-eyebrow">Career companion</div><h3>Let’s make your next move clearer.</h3><p class="ca-muted">Ask for resume feedback, explore career paths, or plan what to learn next.</p></div>', unsafe_allow_html=True)
    with st.form("career_chat_form", clear_on_submit=True):
        query = st.text_input("Ask CareerAI anything…", key="chat_input", placeholder="e.g. Which project should I highlight for a data analyst role?")
        send = st.form_submit_button("Send message", type="primary", use_container_width=True)
    if send and query.strip():
        st.session_state.chat_messages.append({"role":"user","content":query.strip()})
        a = active_data()
        context = "No resume is uploaded yet. Ask general career questions; do not claim to know personal resume details."
        if a:
            context = json.dumps({"analysis":a,"career_matches":st.session_state.careers,"resume_text":st.session_state.resume_text[:9000]}, ensure_ascii=False)
        try:
            answer = reply(st.session_state.chat_messages, context)
            st.session_state.chat_messages.append({"role":"assistant","content":answer})
        except ChatConfigurationError as exc:
            st.session_state.chat_messages.append({"role":"assistant","content":str(exc)})
        except RuntimeError as exc:
            st.session_state.chat_messages.append({"role":"assistant","content":str(exc)})
        st.rerun()
    if st.session_state.chat_messages and st.button("Clear conversation"):
        st.session_state.chat_messages = []; st.rerun()

QUESTION_BANK = {
    "Python": ["How do lists, tuples, and sets differ in Python?", "What is a Python generator, and when would you use one?"],
    "SQL": ["How would you find the second-highest salary in a table?", "Explain the difference between an INNER JOIN and a LEFT JOIN."],
    "Machine Learning": ["What is the difference between supervised and unsupervised learning?", "How do you detect and address overfitting?"],
    "Data Analytics": ["How would you investigate a sudden drop in a key business metric?", "What makes a dashboard useful to its audience?"],
    "Projects": ["Walk me through a project you are proud of. What was your contribution?", "What trade-off did you make in a recent project, and why?"],
    "HR": ["Tell me about yourself and the kind of work you want to do next.", "Describe a time you received difficult feedback and how you acted on it."],
}

def interview_page():
    st.title("AI Interview Coach")
    st.caption("Practice focused questions and get ready to explain your thinking.")
    c1,c2,c3 = st.columns(3)
    role = c1.selectbox("Job role", [c["role"] for c in CAREERS], key="interview_role")
    difficulty = c2.selectbox("Difficulty", ["Easy","Medium","Hard"], index=1)
    category = c3.selectbox("Question type", list(QUESTION_BANK))
    question_list = QUESTION_BANK[category]
    index = st.session_state.interview_index % len(question_list)
    st.markdown(f'<div class="ca-hero"><div class="ca-eyebrow">Question {index+1:02d} · {difficulty} · {category}</div><h2>{question_list[index]}</h2><p class="ca-muted">Target role: {role}</p></div>', unsafe_allow_html=True)
    answer_key = f"answer_{category}_{index}"
    with st.expander("Show a sample answer approach"):
        st.markdown("Structure your response in clear steps, explain the reasoning, and connect it to a concrete example from your experience. For behavioral questions, use Situation, Task, Action, and Result.")
    if st.button("Explain with AI", key="explain_interview"):
        context = f"The user is practicing for {role}. Interview question: {question_list[index]} Difficulty: {difficulty}. Give a concise answer framework and one illustrative example."
        try:
            st.session_state[answer_key] = reply([], context)
        except (ChatConfigurationError, RuntimeError) as exc:
            st.session_state[answer_key] = str(exc)
    if st.session_state.get(answer_key): st.info(st.session_state[answer_key])
    with st.form("practice_answer"):
        user_answer = st.text_area("Your answer", placeholder="Write a few notes or practice your response…", height=120)
        submitted = st.form_submit_button("Get AI feedback", type="primary")
    if submitted and user_answer.strip():
        context = f"Interview question: {question_list[index]}\nCandidate response: {user_answer}\nGive kind, specific feedback with one strength and two improvements."
        try: st.markdown(reply([], context))
        except (ChatConfigurationError, RuntimeError) as exc: st.warning(str(exc))
    if st.button("Next question →"):
        st.session_state.interview_index += 1; st.rerun()

def roadmap_page():
    st.title("Learning Roadmap")
    a = active_data()
    if not a: empty_state("roadmap_upload"); upload_panel("roadmap_upload_again"); return
    roles = [c["role"] for c in st.session_state.careers]
    default = roles.index(st.session_state.selected_role) if st.session_state.selected_role in roles else 0
    role = st.selectbox("Target role", roles or ["Data Analyst"], index=default)
    st.session_state.selected_role = role
    matched = next((c for c in st.session_state.careers if c["role"] == role), None)
    gaps = matched["missing"] if matched else skill_gaps(a["skills"], role)
    steps = ["Your current foundation"] + gaps[:5] + [f"Build a portfolio project for {role}", f"Prepare for {role} interviews"]
    st.markdown(f"<div class='ca-eyebrow'>Personalized path to {role}</div>", unsafe_allow_html=True)
    for i, step in enumerate(steps):
        with st.container(border=True):
            col1,col2 = st.columns([1,8]); col1.markdown(f"### {i+1:02d}"); col2.markdown(f"**{step}**")
            if i == 0: col2.caption("Start with the skills already visible in your resume.")
            elif i <= len(gaps): col2.caption("A detected gap from the selected career profile. Learn the fundamentals, then apply them in a small project.")
            else: col2.caption("Turn your learning into evidence you can discuss with employers.")

def history_page():
    st.title("Analysis History")
    st.caption("Your resume analyses saved on this device.")
    try: records = list_history()
    except Exception as exc:
        st.error(f"History database is unavailable: {exc}"); return
    if not records: st.info("No saved analyses yet. Upload a resume from the dashboard to begin."); return
    table = pd.DataFrame([{"Date":r["created_at"],"Resume":r["filename"],"Score":f'{r["score"]}/100',"Best career match":r["best_match"],"Record":r["id"]} for r in records])
    st.dataframe(table.drop(columns="Record"), hide_index=True, use_container_width=True)
    options = {f'{r["created_at"]} · {r["filename"]}':r["id"] for r in records}
    selected = st.selectbox("View a previous analysis", list(options))
    if st.button("View selected analysis"):
        row = get_analysis(options[selected])
        if row:
            st.markdown(f"### {row['filename']} · {row['score']}/100")
            st.caption(f"Best match: {row['best_match']} · Name: {row['name'] or 'Not detected'}")
            chips(json.loads(row["skills_json"]))
            with st.expander("Analysis details"):
                details = json.loads(row["analysis_json"])
                st.json({k:v for k,v in details.items() if k not in ("skills",)})

def settings_page():
    st.title("Settings")
    st.caption("Personalize your local CareerAI experience.")
    theme = st.radio("Appearance", ["Light","Dark"], horizontal=True, index=0 if st.session_state.theme == "Light" else 1)
    st.session_state.theme = theme
    st.markdown("### AI connection")
    import os
    if os.getenv("OPENAI_API_KEY", "").strip(): st.success("LLM API key detected. AI chat and interview feedback are available.")
    else: st.info("To enable AI chat and generated interview feedback, copy .env.example to .env and add your OPENAI_API_KEY, then restart CareerAI.")
    st.markdown("### Privacy")
    st.write("Resume text is analyzed in the running app session. Local history saves extracted summary fields and skills in SQLite on this device. When you use AI chat, relevant resume context is sent to your configured LLM provider.")
    st.markdown("### About")
    st.write("CareerAI · Your AI-Powered Career Assistant")

def main():
    initialize_state()
    try: initialize()
    except Exception as exc: st.warning(f"History storage is unavailable: {exc}")
    apply_styles(st.session_state.theme)
    with st.sidebar:
        st.markdown("<div style='font-family:Manrope,sans-serif;font-weight:800;font-size:1.35rem'>✦ CareerAI</div><div class='ca-muted' style='font-size:.82rem;margin-bottom:1.4rem'>Your AI-Powered Career Assistant</div>", unsafe_allow_html=True)
        current = st.session_state.page if st.session_state.page in NAV else NAV[0]
        page = st.radio("Navigate", NAV, index=NAV.index(current), label_visibility="collapsed")
        st.session_state.page = page
        st.markdown("---")
        st.caption("CAREER WORKSPACE")
        if active_data():
            st.success(f"Resume ready · {st.session_state.analysis['score']}/100")
        else:
            st.caption("Upload a resume to personalize your workspace.")
        theme = st.toggle("🌙 Dark mode", value=st.session_state.theme == "Dark")
        st.session_state.theme = "Dark" if theme else "Light"
    # Re-apply after reading sidebar theme so the choice is reflected immediately.
    apply_styles(st.session_state.theme)
    page = st.session_state.page
    if page == NAV[0]: dashboard()
    elif page == NAV[1]: resume_analysis()
    elif page == NAV[2]: chat_page()
    elif page == NAV[3]: career_match()
    elif page == NAV[4]: skill_gap_page()
    elif page == NAV[5]: interview_page()
    elif page == NAV[6]: roadmap_page()
    elif page == NAV[7]: history_page()
    else: settings_page()
    st.markdown("<div class='ca-muted' style='text-align:center;padding:2rem 0 .5rem;font-size:.78rem'>CareerAI · Career insights are estimates to help guide your next step.</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()
