def generate_final_report(candidate_name: str, position: str, answers: list):
    return {
        "candidate_name": candidate_name,
        "position": position,
        "technical_score": 85,
        "communication_score": 78,
        "problem_solving_score": 82,
        "strengths": ["Conocimiento técnico general", "Buena lógica de solución"],
        "weaknesses": ["Debe profundizar en seguridad", "Debe mejorar explicación de pruebas"],
        "recommendation": "Recomendado con observaciones",
        "summary": "El candidato cumple parcialmente con el perfil solicitado.",
    }
