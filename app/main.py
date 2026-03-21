import streamlit as st
from django_mysql.rewrite_query import replacement_template
from openai import embeddings

from core.parsing import parse_plaintext_resume
from core.anonymization import anonymize_text
from core.embeddings import EmbeddingGenerator
from core.ranking import RankingEngine
from core.fake_model_client import FakeModelClient

st.set_page_config(page_title="FairHaire AI", layout="wide")

st.title("FairHire AI - Responsible Resume Screening")

st.sidebar.header("Upload Resume")

uploaded_files = st.sidebar.file_uploader(
    "Upload Resume file (.txt for now)",
    type=["txt"],
    accept_multiple_files=True,
)

job_description = st.text_area("Job Description", height=200)

if uploaded_files and job_description:
    st.subheader("Parsed & Anonymized Resume")

    emb_gen = EmbeddingGenerator()

    candidates = []
    for i, f in enumerate(uploaded_files, start=1):
        # Save to temp and parse

        content = f.read().decode("utf-8", errors="ignore")
        parsed = {
            'file_name': f.name,
            'raw_text': content,
        }

        anonymize_text, replacement_map, pii = anonymize_text(parsed['raw_text'])
        embedding = emb_gen.embed_text(anonymize_text)

        candidates.append(
            {
                'id': i,
                'file_name': f.name,
                'raw_text': parsed['raw_text'],
                'anonymized_text': anonymize_text,
                'pii': pii,
                'replacement_map': replacement_map,
                'embedding': embedding,
            }
        )

    for c in candidates:
        with st.expander(f"Candidate {c['id']} - {c['file_name']}"):
            st.write('**Anonymized Resume:**')
            st.write(c['anonymized_text'])
            st.write('**Detection PII:**')
            st.json(c['pii'])

# Building candidate list
if st.button("Rank Candidates"):
    st.subheader("Rank Results")

    model_client = FakeModelClient()
    engine = RankingEngine(model_client)

    result = engine.rank_candidates(job_description, candidates)

    for r in result:
        st.write(f"**Candidate {r['id']} — Score: {r['score']}**")
        st.write(r["explanation"])
        st.write("---")
