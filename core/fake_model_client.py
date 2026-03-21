"""
This simulates LLM behavior.
This lets you build the UI, test the ranking pipeline, and verify the architecture
before integrating real models.
"""
import random
import json

class FakeModelClient:
    def generate(self, prompt: str)->list:
        """
            Simulates an LLM returning ranked candidates.
            Returns a list of dicts: [{id, score, explanation}, ...]
        """
        # Extract candidate IDs from the prompt

        ids = []
        for line in prompt.splitlines():
            if line.startswith("Candidate ID:"):
                try:
                    ids.append(int(line.split(":")[1].strip()))
                except:
                    pass
        results = []
        for cids in ids:
            score = random.randint(50, 95)
            explanation = f"Candidate {cid} scored {score} based on simulated matching."
            results.append(
                {
                    "id" : cid,
                    "score" : score,
                    "explanation" : explanation
                }
            )

        return results
