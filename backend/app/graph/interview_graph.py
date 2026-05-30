from langgraph.graph import StateGraph, START, END
from app.graph.state import InterviewState
from app.graph.nodes import (
    analyze_cv,
    analyze_job_description,
    generate_interview_question,
    evaluate_candidate_answer,
    generate_report_node,
)


def build_interview_graph():
    graph = StateGraph(InterviewState)

    graph.add_node("analyze_cv", analyze_cv)
    graph.add_node("analyze_job_description", analyze_job_description)
    graph.add_node("generate_interview_question", generate_interview_question)
    graph.add_node("evaluate_candidate_answer", evaluate_candidate_answer)
    graph.add_node("generate_report_node", generate_report_node)

    graph.add_edge(START, "analyze_cv")
    graph.add_edge("analyze_cv", "analyze_job_description")
    graph.add_edge("analyze_job_description", "generate_interview_question")
    graph.add_edge("generate_interview_question", "evaluate_candidate_answer")
    graph.add_edge("evaluate_candidate_answer", "generate_report_node")
    graph.add_edge("generate_report_node", END)

    return graph.compile()
