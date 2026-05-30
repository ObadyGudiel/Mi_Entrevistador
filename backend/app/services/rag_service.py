def search_relevant_context(query: str, interview_id: int):
    # Aquí se hará retrieval sobre CV y descripción del puesto.
    return [
        "Contexto relevante de ejemplo recuperado desde el vector store."
    ]


def build_rag_prompt(question: str, context: list[str]) -> str:
    return f"""
Usa el siguiente contexto para responder o generar una pregunta técnica.

Contexto:
{chr(10).join(context)}

Solicitud:
{question}
"""
