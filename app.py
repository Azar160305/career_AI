"""AI Resume & Career Assistant — local Streamlit portfolio app."""
from __future__ import annotations

import streamlit as st
import pandas as pd

from resume_analyzer import analyze_resume, extract_pdf_text, validate_resume_text
from career_engine import analyze_skills, recommend_roles, get_learning_plan
from database import init_db, save_analysis, list_analyses, get_analysis
from chatbot import answer_resume_question

st.set_page_config(page_title="AI Resume & Career Assistant", page_icon="✦", layout="wide", initial_sidebar_state="expanded")
init_db()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root { --ink:#17241f; --muted:#74817a; --green:#176b52; --mint:#e8f4ed; --line:#e7ece8; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:var(--ink); }
.stApp { background:#f7f9f7; }
[data-testid="stSidebar"] { background:#fff; border-right:1px solid var(--line); }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#6d7b73; }
h1,h2,h3 { font-family:'Manrope',sans-serif; letter-spacing:-.035em; }
h1 { font-size:2.4rem !important; }
.hero { background:linear-gradient(115deg,#123f34,#176b52 72%,#268667); color:white; padding:34px 38px; border-radius:20px; margin:4px 0 24px; }
.hero h1 { color: #111827 !important;; margin:4px 0 8px; }
.hero p { color:#d3e9de; max-width:680px; margin:0; font-size:1.05rem; }
.eyebrow { color:#acd9c0; text-transform:uppercase; letter-spacing:.13em; font-weight:700; font-size:.72rem; }
.card { background:#fff; border:1px solid var(--line); border-radius:16px; padding:20px 22px; height:100%; }
.card-label { color:var(--muted); text-transform:uppercase; font-size:.72rem; font-weight:700; letter-spacing:.08em; }
.card-value { font-family:'Manrope',sans-serif; font-weight:800; font-size:1.85rem; margin-top:8px; }
.card-note { color:var(--muted); font-size:.85rem; margin-top:3px; }
.section-kicker { color:var(--green); font-size:.74rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; }
.skill { display:inline-block; padding:6px 11px; border-radius:999px; background:#eaf4ee; color:#21674e; font-size:.82rem; margin:3px 4px 3px 0; font-weight:600; }
.skill-muted { background:#f0f2f0; color:#758079; }
.note { background:#edf6f0; border-left:3px solid #278564; padding:13px 16px; border-radius:8px; color:#36584a; }
div.stButton > button[kind="primary"] { background:#176b52; border-color:#176b52; border-radius:10px; font-weight:700; }
div.stButton > button { border-radius:10px; }
[data-testid="stMetric"] { background:white; border:1px solid var(--line); border-radius:14px; padding:14px 18px; }
.stProgress > div > div { background:#23805f; }
</style>
""", unsafe_allow_html=True)

if "page" not in st.session_state: st.session_state.page = "Dashboard"
if "analysis" not in st.session_state: st.session_state.analysis = None
if "resume_text" not in st.session_state: st.session_state.resume_text = ""
if "chat" not in st.session_state: st.session_state.chat = []

with st.sidebar:
    st.markdown("<div style='font-family:Manrope;font-weight:800;font-size:1.13rem;color:#176b52'>✦ Career companion</div>", unsafe_allow_html=True)
    st.caption("AI RESUME & CAREER ASSISTANT")
    st.divider()
    pages = ["Dashboard", "Resume Analysis", "Career Recommendations", "Skill Gap", "AI Chatbot", "History"]
    for page in pages:
        if st.button(("◉  " if st.session_state.page == page else "○  ") + page, key="nav_" + page, use_container_width=True):
            st.session_state.page = page
    st.divider()
    st.caption("YOUR WORKSPACE")
    st.markdown("<div class='note'>🔒 Your resume stays on this device. API keys are read from your local environment.</div>", unsafe_allow_html=True)

def need_resume():
    if not st.session_state.analysis:
        st.info("Upload a PDF resume from the dashboard to get started.")
        return False
    return True

def skill_pills(items, muted=False):
    if not items: st.caption("Nothing identified yet."); return
    cls = "skill skill-muted" if muted else "skill"
    st.markdown("".join(f"<span class='{cls}'>{s}</span>" for s in items), unsafe_allow_html=True)

def run_analysis(pdf):
    try:
        text = extract_pdf_text(pdf)
        ok, message = validate_resume_text(text)
        if not ok: st.error(message); return
        result = analyze_resume(text)
        result["skill_analysis"] = analyze_skills(result["skills"])
        result["roles"] = recommend_roles(result["skills"], result["experience_years"], text)
        result["learning"] = get_learning_plan(result["skills"], result["roles"])
        result["resume_text"] = text
        result["file_name"] = pdf.name
        st.session_state.resume_text = text
        st.session_state.analysis = result
        st.session_state.chat = []
        save_analysis(result)
        st.success("Resume analyzed and saved to your local history.")
    except Exception as exc:
        st.error(f"We couldn't analyze this file: {exc}")

page = st.session_state.page
if page == "Dashboard":
    st.markdown("<div class='hero'><div class='eyebrow'>Your next career move starts here</div><h1>AI Resume & Career Assistant</h1><p>Turn your experience into a clear career plan. Understand your strengths, discover roles that fit, and build the skills to get there.</p></div>", unsafe_allow_html=True)
    left, right = st.columns([1.25,.75], gap="large")
    with left:
        st.markdown("### Start with your resume")
        st.write("Upload a PDF and get a private, practical breakdown of your skills and next steps.")
        pdf = st.file_uploader("Choose a resume PDF", type=["pdf"], label_visibility="collapsed")
        if pdf:
            with st.expander("PDF selected", expanded=True): st.write(f"**{pdf.name}** · {pdf.size / 1024:.0f} KB")
            if st.button("✦  Analyze my resume", type="primary", use_container_width=True): run_analysis(pdf)
        else: st.caption("PDF format · Your file is processed locally")
        if st.session_state.analysis:
            st.markdown("### Latest analysis")
            a = st.session_state.analysis
            c1,c2,c3 = st.columns(3)
            c1.metric("Skills found", len(a["skills"]))
            c2.metric("Role matches", len(a["roles"]))
            c3.metric("Experience", f"{a['experience_years']:g} yrs" if a["experience_years"] else "—")
            st.markdown(f"**Top match:** {a['roles'][0]['title'] if a['roles'] else 'Build your profile'}")
            if st.button("View full analysis →"): st.session_state.page = "Resume Analysis"; st.rerun()
    with right:
        st.markdown("### Your career toolkit")
        for icon,title,body in [("01","Resume insights","See your skills, experience and key details in one place."),("02","Role matching","Explore career paths that align with your current strengths."),("03","Skill roadmap","Find the gaps that matter and plan what to learn next."),("04","Resume chat","Ask questions and get answers grounded in your resume.")]:
            st.markdown(f"<div class='card' style='margin-bottom:12px;padding:16px 19px'><span class='section-kicker'>{icon}</span><br><b>{title}</b><div class='card-note'>{body}</div></div>",unsafe_allow_html=True)
    rows = list_analyses(limit=5)
    if rows:
        st.markdown("### Recent activity")
        st.dataframe(pd.DataFrame(rows)[["created_at","file_name","skills_count","top_role"]], hide_index=True, use_container_width=True)

elif page == "Resume Analysis":
    st.markdown("<span class='section-kicker'>Your profile</span>",unsafe_allow_html=True); st.title("Resume analysis")
    if need_resume():
        a=st.session_state.analysis
        st.markdown(f"**{a['name'] or 'Candidate'}**  ·  {a['email'] or 'Email not found'}  ·  {a['phone'] or 'Phone not found'}")
        st.markdown("### Skills identified"); skill_pills(a["skills"])
        c1,c2=st.columns(2)
        with c1:
            st.markdown("### Programming languages"); skill_pills(a["skill_analysis"]["categories"].get("Programming",[]))
            st.markdown("### Tools & frameworks"); skill_pills(a["skill_analysis"]["categories"].get("Tools & frameworks",[]))
            st.markdown("### Education"); [st.markdown(f"- {x}") for x in a["education"]] if a["education"] else st.caption("No education details detected")
        with c2:
            st.markdown("### Certifications"); [st.markdown(f"- {x}") for x in a["certifications"]] if a["certifications"] else st.caption("No certifications detected")
            st.markdown("### Projects"); [st.markdown(f"- {x}") for x in a["projects"]] if a["projects"] else st.caption("No project headings detected")
            st.markdown("### Work & internship experience"); [st.markdown(f"- {x}") for x in a["experience"]] if a["experience"] else st.caption("No experience section detected")
        st.markdown(f"**Estimated experience:** {a['experience_years']:g} years" if a["experience_years"] else "**Estimated experience:** Not explicitly stated")
        with st.expander("Extracted resume text preview"):
            st.text(a["resume_text"][:1800] + ("…" if len(a["resume_text"])>1800 else ""))

elif page == "Career Recommendations":
    st.markdown("<span class='section-kicker'>Explore your options</span>",unsafe_allow_html=True); st.title("Career recommendations")
    if need_resume():
        a=st.session_state.analysis
        st.markdown("Role fit is estimated from your detected skills and experience. Use it as a starting point, not a hiring prediction.")
        for i,r in enumerate(a["roles"]):
            with st.container(border=True):
                x,y=st.columns([4,1]); x.markdown(f"### {i+1}. {r['title']}"); y.metric("Fit",f"{r['score']}%")
                st.progress(r["score"]/100); st.write(r["reason"])
                st.caption("Matching strengths: " + (", ".join(r["matched"][:6]) or "Transferable experience"))

elif page == "Skill Gap":
    st.markdown("<span class='section-kicker'>Build what comes next</span>",unsafe_allow_html=True); st.title("Your skill gap")
    if need_resume():
        sa=st.session_state.analysis["skill_analysis"]
        c1,c2,c3=st.columns(3); c1.metric("Detected",len(sa["detected"])); c2.metric("Suggested",len(sa["suggested"])); c3.metric("Coverage",f"{sa['coverage']}%")
        if sa["detected"]:
            st.markdown("### Skills found across your resume")
            chart=pd.DataFrame({"Skill":sa["detected"],"Present":1}).set_index("Skill")
            st.bar_chart(chart, color="#258160", height=260)
        c1,c2=st.columns(2)
        with c1: st.markdown("### Strong skills"); skill_pills(sa["strong"])
        with c2: st.markdown("### Skills to explore"); skill_pills(sa["suggested"],True)
        st.markdown("### Learning recommendations")
        for item in st.session_state.analysis["learning"]: st.markdown(f"- **{item['skill']}** — {item['why']}")
        st.caption("Suggestions are based on common role skill patterns, not a job listing or assessment.")

elif page == "AI Chatbot":
    st.markdown("<span class='section-kicker'>Ask your resume</span>",unsafe_allow_html=True); st.title("Resume chatbot")
    if need_resume():
        st.markdown("Ask about your experience, strengths, role fit, or ways to improve your resume.")
        if not st.session_state.chat:
            for prompt in ["What are my strongest skills?","Which role should I target first?","What should I improve on my resume?"]:
                if st.button(prompt,key="prompt_"+prompt): st.session_state.pending_prompt=prompt
        for m in st.session_state.chat:
            with st.chat_message(m["role"]): st.markdown(m["content"])
        question=st.chat_input("Ask a question about your resume…") or st.session_state.pop("pending_prompt",None)
        if question:
            st.session_state.chat.append({"role":"user","content":question})
            with st.chat_message("user"): st.markdown(question)
            with st.chat_message("assistant"):
                with st.spinner("Thinking through your resume…"):
                    reply=answer_resume_question(question,st.session_state.analysis,st.session_state.chat[:-1])
                    st.markdown(reply)
            st.session_state.chat.append({"role":"assistant","content":reply})

elif page == "History":
    st.markdown("<span class='section-kicker'>Your workspace</span>",unsafe_allow_html=True); st.title("Analysis history")
    rows=list_analyses(limit=100)
    if not rows: st.info("Your completed analyses will appear here.")
    else:
        st.dataframe(pd.DataFrame(rows)[["created_at","file_name","skills_count","top_role"]],hide_index=True,use_container_width=True)
        selected=st.selectbox("Open a past analysis",options=[r["id"] for r in rows],format_func=lambda i: next(f"{r['created_at']} · {r['file_name']}" for r in rows if r["id"]==i))
        if st.button("Load selected analysis"):
            saved=get_analysis(selected)
            if saved:
                st.session_state.analysis=saved; st.session_state.resume_text=saved["resume_text"]; st.session_state.page="Resume Analysis"; st.rerun()
    st.caption("History is saved in a local SQLite database. Avoid uploading documents to shared devices.")
