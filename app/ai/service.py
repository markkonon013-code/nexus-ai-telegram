from openai import AsyncOpenAI

from app.database.db import Database


class AIService:
    def __init__(
        self,
        client: AsyncOpenAI,
        model: str,
        system_prompt: str,
        database: Database,
    ) -> None:
        self.client = client
        self.model = model
        self.system_prompt = system_prompt
        self.database = database

    async def answer(self, user_id: int, prompt: str) -> str:
        history = self.database.get_history(user_id)
        memory = self.database.get_memory(user_id)
        instructions = self.system_prompt
        if memory:
            instructions += "\n\nСведения, которые пользователь попросил сохранить:\n" + memory

        response = await self.client.responses.create(
            model=self.model,
            instructions=instructions,
            input=[
                {"role": item["role"], "content": item["content"]}
                for item in history
            ] + [{"role": "user", "content": prompt}],
        )
        answer = (response.output_text or "").strip()
        if not answer:
            answer = "Не удалось получить текстовый ответ. Попробуй повторить запрос."

        self.database.add_message(user_id, "user", prompt)
        self.database.add_message(user_id, "assistant", answer)
        return answer
