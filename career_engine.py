"""Transparent skill dictionary, role matching and learning suggestions."""
from __future__ import annotations
import re

SKILL_CATEGORIES={
 "Programming":["Python","Java","C","SQL"],
 "Data Science":["Pandas","NumPy","Scikit-learn","TensorFlow","PyTorch"],
 "Data Analytics":["Excel","Power BI","Tableau","Statistics","Data Visualization"],
 "Web":["HTML","CSS","JavaScript","React","Node.js"],
 "Databases":["MySQL","PostgreSQL","MongoDB"],
 "AI":["Machine Learning","Deep Learning","NLP","Generative AI","Computer Vision"],
}
SKILL_ALIASES={
 "Python":["python"],"Java":["java"],"C":["c language","c programming"],"SQL":["sql","structured query language"],
 "Pandas":["pandas"],"NumPy":["numpy"],"Scikit-learn":["scikit-learn","scikit learn","sklearn"],"TensorFlow":["tensorflow"],"PyTorch":["pytorch"],
 "Excel":["excel","microsoft excel"],"Power BI":["power bi","powerbi"],"Tableau":["tableau"],"Statistics":["statistics","statistical analysis"],"Data Visualization":["data visualization","data visualisation"],
 "HTML":["html"],"CSS":["css"],"JavaScript":["javascript","js"],"React":["react","react.js","reactjs"],"Node.js":["node.js","nodejs"],
 "MySQL":["mysql"],"PostgreSQL":["postgresql","postgres"],"MongoDB":["mongodb"],"Machine Learning":["machine learning","ml"],"Deep Learning":["deep learning"],"NLP":["natural language processing","nlp"],"Generative AI":["generative ai","genai","large language model","llm"],"Computer Vision":["computer vision"]}

ROLE_SKILLS={
 "Data Analyst":["SQL","Excel","Power BI","Tableau","Statistics","Data Visualization","Python","Pandas"],
 "Data Scientist":["Python","SQL","Pandas","NumPy","Scikit-learn","Statistics","Machine Learning","Data Visualization"],
 "Machine Learning Engineer":["Python","Scikit-learn","TensorFlow","PyTorch","Machine Learning","Deep Learning","SQL"],
 "Python Developer":["Python","SQL","MySQL","PostgreSQL","Django","Flask","JavaScript"],
 "Software Developer":["Python","Java","C","SQL","JavaScript","HTML","CSS","React","Node.js"],
}
ROLE_WHY={"Data Analyst":"Your analytics, database and visualization skills support evidence based reporting.","Data Scientist":"Your programming and modeling foundation can support statistical analysis and predictive work.","Machine Learning Engineer":"Your coding and ML tools map to building and deploying model based applications.","Python Developer":"Your Python and database experience can transfer to backend development work.","Software Developer":"Your programming and web technologies align with general software delivery roles."}

def analyze_skills(detected):
    detected=list(dict.fromkeys(detected)); missing=[s for skills in SKILL_CATEGORIES.values() for s in skills if s not in detected]
    counts={s:sum(s in ROLE_SKILLS[r] for r in ROLE_SKILLS) for s in detected}
    strong=[s for s in detected if counts.get(s,0)>=3]
    suggested=[s for s in missing if sum(s in ROLE_SKILLS[r] for r in ROLE_SKILLS)>=2][:12]
    total=sum(len(v) for v in SKILL_CATEGORIES.values())
    return {"detected":detected,"missing":missing,"strong":strong,"suggested":suggested,"coverage":round(len(detected)/total*100),"categories":{cat:[s for s in skills if s in detected] for cat,skills in SKILL_CATEGORIES.items()}}

def recommend_roles(skills, experience_years=0, text=""):
    scores=[]
    lower=text.lower()
    for role,required in ROLE_SKILLS.items():
        matched=[s for s in required if s in skills]; score=round(len(matched)/len(required)*100)
        scores.append({"title":role,"score":score,"matched":matched,"reason":ROLE_WHY[role]})
    scores.sort(key=lambda x:(x["score"],len(x["matched"])),reverse=True)
    return scores[:5]

def get_learning_plan(skills, roles):
    suggestions=[]
    for role in roles[:3]:
        for skill in ROLE_SKILLS[role["title"]]:
            if skill not in skills and skill not in [x["skill"] for x in suggestions]:
                suggestions.append({"skill":skill,"why":f"A common skill for {role['title']} roles."})
            if len(suggestions)>=6:return suggestions
    return suggestions
