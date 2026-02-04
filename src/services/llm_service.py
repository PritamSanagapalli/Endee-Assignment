import anthropic
import google.generativeai as genai
import ollama
from src.config import settings
from typing import List, Dict, Any

class LLMService:
    def __init__(self):
        self.provider = settings.AI_PROVIDER
        self.model_name = settings.LLM_MODEL
        
        if self.provider == "anthropic":
            self.client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        elif self.provider == "google":
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            self.model = genai.GenerativeModel(self.model_name)
        elif self.provider == "openai":
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        elif self.provider == "ollama":
            self.client = ollama.AsyncClient(host=settings.OLLAMA_BASE_URL)

    async def get_answer(self, question: str, contexts: List[Dict[str, Any]], model_override: str = None) -> str:
        """
        Generates an answer based on the provided contexts and question.
        """
        model_to_use = model_override if model_override else self.model_name
        
        context_text = ""
        for i, ctx in enumerate(contexts):
            metadata = ctx.get("metadata", {})
            section = metadata.get("section", "Unknown Section")
            page = metadata.get("start_page", metadata.get("page", "Unknown Page"))
            content = ctx.get("text", "")
            
            context_text += f"\n[Context {i+1} | Section: {section} | Page: {page}]:\n{content}\n"

        prompt = f"""You are a research assistant. Answer the question based ONLY on the provided context. 
If the information is not in the context, say you don't know. 
Always cite your sources using [Section X, Page Y] format as shown in the context headers.

Context:
{context_text}

Question: {question}

Answer:"""

        if self.provider == "anthropic":
            response = await self.client.messages.create(
                model=model_to_use,
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        
        elif self.provider == "google":
            # If the model is different from the default, we need a new instance
            if model_to_use != self.model_name:
                temp_model = genai.GenerativeModel(model_to_use)
                response = await temp_model.generate_content_async(prompt)
            else:
                response = await self.model.generate_content_async(prompt)
            return response.text
            
        elif self.provider == "openai":
            response = await self.client.chat.completions.create(
                model=model_to_use,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.choices[0].message.content
            
        elif self.provider == "ollama":
            response = await self.client.chat(
                model=model_to_use,
                messages=[{"role": "user", "content": prompt}]
            )
            return response['message']['content']
            
        return "Error: Unsupported LLM provider."
