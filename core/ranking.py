from typing import List, Dict
class RankingEngine:
    def __init__(self, model_client):
        """
            model_client: abstraction over Groq / local LLM.
            It must expose a .generate(prompt: str) -> str Method.
        """
        self.model_client = model_client

    def build_prompt(self, job_description: str, candidates: list[Dict]) -> str:
        """
            candidates: list of dictionaries with keys:
                - id
                - anonymized_text
        """

        prompt = "You are an unbiased hiring assistant. \n"
        prompt += "Rank the following candidates for the job description:\n\n"
        prompt += "Job Description: \n"
        prompt += job_description + "\n\n"
        prompt += "Candidates: \n"

        for c in candidates:
            prompt += f"Candidate ID: {c['id']}\n"
            prompt += f"Resume: \n{c['anonymized_text']}\n\n"

        prompt += (
            "Return a JSON list of objects with fields: id, score (0-100), "
            "and explaination. \n"
        )
        return prompt

    def rank_candidates(self, job_description: str, candidates: list[Dict]) -> list[Dict]:
        prompt = self.build_prompt(job_description, candidates)
        response = self.model_client.generate(prompt)

        # TODO: parse JSON safely, handle errors
        return response