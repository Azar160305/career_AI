"""PDF extraction and lightweight, explainable resume parsing."""
from __future__ import annotations
import re
from typing import Any
from PyPDF2 import PdfReader
from career_engine import SKILL_CATEGORIES, SKILL_ALIASES

def extract_pdf_text(file) -> str:
    reader=PdfReader(file)
    return "\n".join(page.extract_text() or "" for page in reader.pages).strip()

def validate_resume_text(text: str) -> tuple[bool,str]:
    if len(text.strip()) < 80:
        return False,"We couldn't find enough selectable text in this PDF. It may be scanned or image-only. Please try a text-based PDF, or run OCR on the document before uploading."
    if len(re.findall(r"[A-Za-z]{2,}",text)) < 15:
        return False,"This PDF doesn't contain enough readable resume text to analyze. Please check the file or try another text-based PDF."
    return True,"Resume text looks readable."

def _section(text: str, headings: list[str]) -> list[str]:
    lines=[re.sub(r"\s+"," ",x).strip(" •\t-") for x in text.splitlines()]
    start=None
    for i,line in enumerate(lines):
        normalized=line.lower().strip(" :")
        if any(re.fullmatch(h,normalized) for h in headings): start=i+1; break
    if start is None:return []
    out=[]
    for line in lines[start:]:
        if not line: continue
        if len(line)<45 and re.fullmatch(r"[A-Za-z /&()-]+",line) and any(re.fullmatch(h,line.lower().strip(" :")) for h in ALL_HEADINGS): break
        if len(line)>4: out.append(line)
        if len(out)>=8: break
    return out

ALL_HEADINGS=[r"education",r"academic background",r"skills?",r"technical skills",r"certifications?",r"licenses?",r"projects?",r"work experience",r"professional experience",r"internships?",r"experience",r"employment history"]

def analyze_resume(text: str) -> dict[str,Any]:
    email_match=re.search(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}",text,re.I)
    phone_match=re.search(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3,5}\)?[\s.-]?)?\d{3,5}[\s.-]?\d{4}",text)
    first_lines=[re.sub(r"\s+"," ",x).strip() for x in text.splitlines() if x.strip()][:8]
    name=""
    for line in first_lines:
        if len(line.split())<=4 and re.fullmatch(r"[A-Za-z][A-Za-z .'-]+",line) and not re.search(r"resume|curriculum|profile",line,re.I): name=line; break
    lower=text.lower(); found=[]
    for canonical,aliases in SKILL_ALIASES.items():
        if any(re.search(r"(?<!\w)"+re.escape(alias.lower())+r"(?!\w)",lower) for alias in aliases): found.append(canonical)
    categories={"Programming":[],"Tools & frameworks":[]}
    for cat,skills in SKILL_CATEGORIES.items():
        for skill in skills:
            if skill in found: categories["Programming" if cat=="Programming" else "Tools & frameworks"].append(skill)
    dates=re.findall(r"(?:19|20)\d{2}",text)
    years=0.0
    duration=re.findall(r"(\d+(?:\.\d+)?)\s*\+?\s*years?",text,re.I)
    if duration: years=max(float(v) for v in duration)
    elif len(dates)>=2:
        vals=list(map(int,dates)); years=max(0,min(50,(max(vals)-min(vals))))
    cert=_section(text,[r"certifications?",r"licenses?",r"certificates?"])
    proj=_section(text,[r"projects?",r"selected projects"])
    edu=_section(text,[r"education",r"academic background",r"academic qualifications"])
    exp=_section(text,[r"work experience",r"professional experience",r"internships?",r"experience",r"employment history"])
    return {"name":name,"email":email_match.group(0) if email_match else "","phone":phone_match.group(0).strip() if phone_match else "","education":edu,"skills":found,"skill_categories":categories,"certifications":cert,"projects":proj,"experience":exp,"experience_years":years}
