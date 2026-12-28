import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END

from state import StudyState

load_dotenv()


# Hàm hỗ trợ: chuẩn hóa response.content (có thể là str hoặc list) thành chuỗi thuần
def _extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict):
                if item.get("type") == "text" or "text" in item:
                    parts.append(item.get("text") or "")
            else:
                text = getattr(item, "text", None)
                parts.append(text if isinstance(text, str) else str(item))
        return "\n".join(p for p in parts if p).strip()
    return "" if content is None else str(content)


# Khởi tạo mô hình Gemini
def get_llm():
    model_name = os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
    return ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.3
    )


# NODE 1: Phân tích tài liệu
def analyze_node(state: StudyState):

    llm = get_llm()

    prompt = f"""
    Analyze the following study document.

    Identify:
    1. Main topic
    2. Important ideas
    3. Key concepts
    4. Important information

    Document:
    {state['document_text'][:30000]}
    """

    response = llm.invoke(prompt)

    return {
        "analysis": _extract_text(response.content)
    }


# NODE 2: Tóm tắt tài liệu
def summarize_node(state: StudyState):

    llm = get_llm()

    prompt = f"""
    You are an intelligent study assistant.

    Summarize the following document.

    Summary style: {state['summary_style']}

    User requirements: {state['user_request']}

    Document analysis:
    {state['analysis']}

    Original document:
    {state['document_text'][:30000]}

    Previous feedback:
    {state.get('feedback') or ''}

    Create a clear, accurate and well-organized summary.
    Use headings and bullet points when appropriate.
    """

    response = llm.invoke(prompt)

    return {
        "summary": _extract_text(response.content),
        "attempts": state["attempts"] + 1
    }


# NODE 3: Đánh giá bản tóm tắt
def evaluate_node(state: StudyState):

    llm = get_llm()

    prompt = f"""
    Evaluate the quality of this study summary.

    Original document:
    {state['document_text'][:20000]}

    Summary:
    {state['summary']}

    Check:
    1. Accuracy
    2. Important information coverage
    3. Clarity
    4. Organization

    If the summary is good, start your answer with PASS.
    Otherwise, start your answer with REVISE and explain why.
    """

    response = llm.invoke(prompt)

    feedback = _extract_text(response.content)

    approved = feedback.strip().upper().startswith("PASS")

    return {
        "feedback": feedback,
        "approved": approved
    }


# Điều hướng sau khi đánh giá
def route_after_evaluation(state: StudyState):

    if state["approved"]:
        return END

    if state["attempts"] >= 2:
        return END

    return "summarize"


# Xây dựng LangGraph
def build_graph():

    workflow = StateGraph(StudyState)

    workflow.add_node("analyze", analyze_node)
    workflow.add_node("summarize", summarize_node)
    workflow.add_node("evaluate", evaluate_node)

    workflow.add_edge(START, "analyze")
    workflow.add_edge("analyze", "summarize")
    workflow.add_edge("summarize", "evaluate")

    workflow.add_conditional_edges(
        "evaluate",
        route_after_evaluation
    )

    return workflow.compile()