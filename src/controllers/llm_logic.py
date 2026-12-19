import os
import logging
from groq import AsyncGroq
from src.templetes.rag_prompt import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from config import get_settings

logger = logging.getLogger(__name__)


class LLMController:
    def __init__(self, model: str = "qwen/qwen3.8-27b"):
        
        settings=get_settings()
        self.client = AsyncGroq(api_key=settings.GROQ_API_KEY)
        self.model = model

    def augment_context(self, results: list[dict]) -> str:

        context_parts = []
        for i, r in enumerate(results):
            source = os.path.basename(r["metadata"].get("source", "unknown"))
            context_parts.append(
                f"[Document {i+1} | Source: {source}]\n{r['text']}"
            )
        return "\n\n---\n\n".join(context_parts)

    async def generate_answer(self, query: str, results: list[dict]) -> dict:

        if not results:
            return {
                "success": False,
                "answer": "I don't know based on the provided documents.",
                "sources": []
            }

        seen_ids = set()
        unique_results = []
        for r in results:
            if r["id"] not in seen_ids and r["score"] > 0.25:
                seen_ids.add(r["id"])
                unique_results.append(r)


        context = self.augment_context(unique_results)

        user_prompt = USER_PROMPT_TEMPLATE.format(
            context=context,
            question=query
        )

        # Call Groq LLM
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.0,
                max_tokens=512
            )
            answer = response.choices[0].message.content.strip()

            return {
                "success": True,
                "query": query,
                "answer": answer,
                "sources": [
                    {
                        "source": os.path.basename(r["metadata"].get("source", "unknown")),
                        "score": round(r["score"], 4),
                        "chunk_order": r["metadata"].get("chunk_order")
                    }
                    for r in unique_results
                ]
            }

        except Exception as e:
            logger.error(f"Groq LLM generation failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }