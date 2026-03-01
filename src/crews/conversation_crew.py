"""Conversation Crew: single ConversationAgent with RAG memory."""

from crewai import Crew, Task

from agents.conversation_agent import make_conversation_agent


class ConversationCrew:
    def __init__(self, qdrant_rag=None, redis_session=None) -> None:
        self._qdrant = qdrant_rag
        self._session = redis_session
        self._agent = make_conversation_agent()

    def respond(self, user_id: int, message: str) -> str:
        """Generate a response to a user message with memory context."""
        # Retrieve relevant memories
        memory_context = ""
        if self._qdrant:
            memories = self._qdrant.search_memories(message, top_k=3)
            if memories:
                memory_context = "\nRelevant context from past conversations:\n" + "\n".join(
                    f"- {m.get('text', '')}" for m in memories
                )

        # Get recent conversation history
        history_context = ""
        if self._session:
            history = self._session.get_field(user_id, "chat_history", [])
            if history:
                recent = history[-4:]  # last 4 exchanges
                history_context = "\nRecent conversation:\n" + "\n".join(
                    f"{h['role']}: {h['content']}" for h in recent
                )

        task = Task(
            description=(
                f"User message: {message}\n"
                f"{memory_context}\n"
                f"{history_context}\n\n"
                "Respond helpfully. Be concise. Mix Indonesian and English naturally."
            ),
            expected_output="A helpful, conversational response",
            agent=self._agent,
        )

        crew = Crew(agents=[self._agent], tasks=[task], verbose=False)
        response = str(crew.kickoff())

        # Save to memory and session
        if self._qdrant:
            self._qdrant.add_memory(
                text=f"User: {message}\nAgent: {response}",
                metadata={"user_id": user_id, "type": "conversation"},
            )
        if self._session:
            history = self._session.get_field(user_id, "chat_history", [])
            history.extend([
                {"role": "user", "content": message},
                {"role": "assistant", "content": response},
            ])
            self._session.set_field(user_id, "chat_history", history[-20:])  # keep last 20

        return response
