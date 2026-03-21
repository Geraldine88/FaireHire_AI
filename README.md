# **FairHire AI — Responsible Resume Screening System**

FairHire AI is a Responsible AI–driven resume evaluation platform designed to make hiring **fairer, more transparent, and more consistent**. It combines modern NLP, embedding‑based ranking, PII anonymization, bias detection, and explainability into a single, auditable workflow.

---

## ** Overview**
Traditional resume screening is often biased, inconsistent, and opaque. FairHire AI solves this by evaluating candidates based on **skills and experience**, not identity. The system anonymizes resumes, ranks candidates using embeddings, detects potential bias, and provides clear explanations for every decision.

FairHire AI demonstrates real‑world Responsible AI engineering aligned with modern industry standards.

---

## ** Objectives**
- **Fairness:** Remove identity‑linked information and evaluate candidates blindly.  
- **Transparency:** Provide explainability reports for every ranking.  
- **Consistency:** Use embeddings and structured scoring to reduce reviewer variability.  
- **Accountability:** Log every model decision for auditability and compliance.  
- **Security:** Protect candidate data through PII detection and anonymization.

---

## ** Key Features**
### **1. Resume Parsing**
Extracts skills, experience, education, and certifications from PDF, DOCX, or text.

### **2. PII Detection & Anonymization**
Removes:
- Names  
- Emails  
- Phone numbers  
- Addresses  
- Schools  
- Demographic clues  

Ensures blind evaluation.

### **3. Embedding‑Based Ranking**
- Converts resumes + job descriptions into vector embeddings  
- Computes similarity scores  
- Ranks candidates based on job relevance  

### **4. Bias Detection**
- Compares rankings before/after anonymization  
- Flags demographic drift or disparate impact  

### **5. Explainability Engine**
- Generates natural‑language explanations  
- Highlights which skills or experiences influenced ranking  

### **6. Audit Logging**
- Stores all model decisions  
- Supports compliance and reproducibility  

### **7. Streamlit Dashboard**
- Visualizes rankings  
- Displays fairness metrics  
- Shows explainability reports  
- Provides HR‑friendly controls  

---

## ** Tech Stack**
- **Python**  
- **Sentence Transformers** (embeddings)  
- **Groq / Llama 3** (LLM evaluation)  
- **spaCy + regex** (PII detection)  
- **Pandas**  
- **Streamlit**  
- **FastAPI** (optional API layer)  
- **SQLite / Postgres** (audit logs)  
- **Docker** (deployment)

---

## ** Project Structure**
```
fairhire-ai/
│
├── data/
├── models/
├── src/
│   ├── parsing/
│   ├── anonymization/
│   ├── ranking/
│   ├── bias_detection/
│   ├── explainability/
│   └── audit/
├── dashboard/
├── api/
├── README.md
└── requirements.txt
```

---

## ** Roadmap**
### **Phase 1 — MVP (Complete)**
- Resume parsing  
- PII anonymization  
- Embedding‑based ranking  
- Basic bias detection  
- Explainability templates  

### **Phase 2 — Enhancements**
- Multi‑model consensus scoring  
- Fairness heatmaps  
- Recruiter feedback loop  
- Multilingual resume support  

### **Phase 3 — Enterprise**
- ATS integrations (Greenhouse, Workday)  
- Full Responsible AI governance dashboard  
- Model monitoring + drift detection  

---

## ** Why FairHire AI Matters**
Hiring decisions shape organizations. FairHire AI ensures those decisions are:

- **Fair**  
- **Transparent**  
- **Explainable**  
- **Consistent**  
- **Responsible**  

It’s a practical demonstration of Responsible AI engineering — the kind of project that stands out in interviews, portfolios, and research applications.
