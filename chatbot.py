"""Optional LLM resume Q&A with a local, no-key fallback."""
from __future__ import annotations
import os
import requests
from dotenv import load_dotenv
load_dotenv()

def _fallback(question, analysis):
    q=question.lower(); skills=analysis.get("skills",[]); roles=analysis.get("roles",[])
    if any(k in q for k in ("strong skill","strength","skill")):
        return "Your resume currently shows these skills: " + (", ".join(skills) if skills else "no skills from the built in list yet") + ". Consider adding a concrete project or result beside each relevant skill."
    if any(k in q for k in ("role","job","career","target")):
        if roles: return "Based on the skills detected, your strongest match is **"+roles[0]["title"]+f"** ({roles[0]['score']}% skill overlap). " + roles[0]["reason"]
        return "Add more specific skills and project outcomes to your resume so role matching has a useful starting point."
    if any(k in q for k in ("improve","better","missing","gap")):
        plan=analysis.get("learning",[])
        return "A practical next step is to quantify project results and add context to your bullets. Skills to explore: " + (", ".join(x["skill"] for x in plan[:5]) if plan else "add tools and outcomes that match your target role") + "."
    return "I can answer questions about the skills and role matches extracted from this resume. " + ("The detected skills include " + ", ".join(skills[:8]) + "." if skills else "No predefined skills have been identified yet.")

def answer_resume_question(question, analysis, history=None):
    api_key=os.getenv("OPENAI_API_KEY")
    if not api_key: return _fallback(question,analysis)
    try:
        resume_context={k:analysis.get(k) for k in ("name","skills","education","experience","projects","certifications","experience_years","roles","learning")}
        messages=[{"role":"system","content":"You are a practical career coach. Answer using only the supplied resume analysis and context. Be concise and specific. Do not invent credentials or facts. If information is missing, say so. Resume analysis JSON: "+str(resume_context)}]
        for item in (history or [])[-6:]: messages.append({"role":item["role"],"content":item["content"]})
        messages.append({"role":"user","content":question})
        response=requests.post(os.getenv("OPENAI_API_URL","https://api.openai.com/v1/chat/completions"),headers={"Authorization":f"Bearer {api_key}","Content-Type":"application/json"},json={"model":os.getenv("OPENAI_MODEL","gpt-4o-mini"),"messages":messages,"temperature":0.3},timeout=30)
        response.raise_for_status(); return response.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        return _fallback(question,analysis)+"\n\n*(The AI service is unavailable right now; this answer used the local career guide.)*"
