
import os
import re

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import MessagesState, StateGraph, START
from langgraph.prebuilt import ToolNode, tools_condition

from app.agents.prompts import SYSTEM_PROMPT
from app.tools.investigation_tools import investigate_payment_failures
from app.services.ai_report_service import generate_ai_report

load_dotenv()

llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
    temperature=0,
    max_tokens=4096,
    reasoning_effort="low",
    api_key=os.getenv("GROQ_API_KEY"),
)

tools = [investigate_payment_failures]

llm_with_tools = llm.bind_tools(tools)



def validate_investigation(result):
    """Validate investigation data without rejecting insufficient data."""

    if not isinstance(result, dict) or "error" in result:
        return False

    spike = result.get("spike_analysis", {})
    recent = spike.get("recent", {})
    baseline = spike.get("baseline", {})

    for period in (recent, baseline):
        total = period.get("total_payments")
        failed = period.get("failed_payments")
        rate = period.get("failure_rate_percent")

        if not all(isinstance(v, (int, float)) for v in (total, failed, rate)):
            return False

        if total < 0 or failed < 0 or failed > total:
            return False

        # Zero payments legitimately produce a zero failure rate.
        expected_rate = round((failed / total) * 100, 2) if total > 0 else 0.0

        if abs(expected_rate - rate) > 0.02:
            return False

    expected_difference = round(
        recent["failure_rate_percent"] - baseline["failure_rate_percent"], 2
    )

    actual_difference = spike.get("difference_percentage_points")

    if actual_difference is None:
        return False

    if abs(expected_difference - actual_difference) > 0.02:
        return False

    return True



def chatbot(state: MessagesState):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *state["messages"],
    ]

    response = llm_with_tools.invoke(messages)

    return {"messages": [response]}


builder = StateGraph(MessagesState)

builder.add_node("chatbot", chatbot)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "chatbot")

builder.add_conditional_edges(
    "chatbot",
    tools_condition,
)

builder.add_edge("tools", "chatbot")

graph = builder.compile()

def extract_window_minutes(question: str) -> int:
    import re

    text = question.lower()

    match = re.search(
        r"\b(\d+)\s*(minutes?|mins?|hours?|hrs?|days?)\b",
        text
    )

    if not match:
        return 60

    value = int(match.group(1))
    unit = match.group(2)

    if unit.startswith(("minute", "min")):
        minutes = value
    elif unit.startswith(("hour", "hr")):
        minutes = value * 60
    else:
        minutes = value * 1440

    if minutes < 5:
        raise ValueError("Investigation window must be at least 5 minutes.")

    minutes = min(minutes, 1440)

    return minutes

def chat_with_razorpilot(question: str) -> str:
    import json
    import re

    # Extract investigation window deterministically
    requested_window = extract_window_minutes(question)

    # Extract payment method deterministically
    question_upper = question.upper()

    methods = ["NETBANKING", "UPI", "CARD", "WALLET"]
    method = "UPI"

    for item in methods:
        if re.search(rf"\b{item}\b", question_upper):
            method = item
            break

    # Call the investigation tool with exact arguments
    raw_data = investigate_payment_failures.invoke({
        "method": method,
        "window_minutes": requested_window
    })

    print("Requested payment method:", method)
    print("Requested investigation window:", requested_window)

    # Validate investigation results
    if not validate_investigation(raw_data):
        return "Investigation data failed validation. Please retry."

    # Generate AI interpretation
    report = generate_ai_report(
        investigation=raw_data,
        llm=llm,
    )

    return json.dumps(report, indent=2, default=str)

if __name__ == "__main__":
    test_questions = [
        "Investigate UPI failures in the last 60 minutes",
        "Investigate failures in the last 2 hours",
        "Investigate failures in the past 3 days",
        "Investigate UPI failures",
    ]

    for question in test_questions:
        print(question, "->", extract_window_minutes(question))