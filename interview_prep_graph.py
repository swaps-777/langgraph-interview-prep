# =============================================================================
# Interview Prep Planner -- A LangGraph Learning Project
# =============================================================================
#
# This project teaches you how LangGraph works by building an interview preparation
# assistant that creates a personalized prep plan based on role, urgency, and
# confidence/preparedness level.
#
# WHAT THIS DOES:
# A user enters the role they are interviewing for and how prepared they feel
# (e.g. "I have a senior backend engineer interview tomorrow and I feel underprepared").
# The system runs 3 specialist engines in PARALLEL:
#   1. Technical topic specialist
#   2. Behavioral interview specialist
#   3. Confidence-building coach
#
# Then a decision node reads all 3 outputs and routes to either:
#   - QUICK PREP: 1-hour focused drill with top 3 gaps
#   - DEEP PREP: 3-hour structured study plan with timed blocks
#
# LANGGRAPH CONCEPTS COVERED:
# 1. State Management (Pydantic) -- interview context flows through the graph
# 2. Nodes -- each function does one job
# 3. Parallel Execution -- 3 specialist nodes run at the same time
# 4. Fan-in -- waiting for all suggestions before decision-making
# 5. Conditional Edges -- routing to quick vs deep based on urgency/preparedness
# 6. Graph Compilation -- turning the graph into a runnable app
#
# GRAPH STRUCTURE:
#
#   START
#     |
#   understand_interview_context
#     |
#     +---> technical_specialist ----------+
#     |                                    |
#     +---> behavioral_specialist --------+---> decide_prep_path
#     |                                    |          |
#     +---> confidence_specialist --------+     (conditional)
#                                             /             \
#                                      quick?               deep?
#                                        |                   |
#                                  quick_prep_plan      deep_prep_plan
#                                        |                   |
#                                       END                 END
#
# HOW TO RUN:
#   python interview_prep_graph.py
#
# DEPENDENCIES:
#   langgraph, langchain-openai, python-dotenv, pydantic
#
# =============================================================================

import sys
import operator
import json
from typing import Annotated

from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END

sys.stdout.reconfigure(encoding="utf-8")
load_dotenv()


class InterviewPrepState(BaseModel):
    # User input
    user_input: str = ""

    # Extracted / interpreted interview context
    job_role: str = ""
    urgency_level: str = ""  # LOW, MEDIUM, HIGH
    preparedness_level: str = ""  # CONFIDENT, MODERATE, UNDERPREPARED

    # Parallel specialist outputs
    technical_suggestion: str = ""
    behavioral_suggestion: str = ""
    confidence_suggestion: str = ""

    # Decision and final output
    needs_deep_prep: bool = False
    prep_reason: str = ""
    final_plan: str = ""

    # Message log
    messages: Annotated[list, operator.add] = []


llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)


def understand_interview_context(state: InterviewPrepState) -> dict:
    """
    Reads the user's interview situation and extracts:
    - job role
    - urgency level
    - preparedness level
    """

    response = llm.invoke(
        f"You are an interview preparation intake assistant.\n\n"
        f"The user says:\n'{state.user_input}'\n\n"
        f"Extract the following fields:\n"
        f"1. job_role: the role they are interviewing for\n"
        f"2. urgency_level: LOW, MEDIUM, or HIGH\n"
        f"   - HIGH means interview is today/tomorrow/very soon or user sounds very stressed\n"
        f"   - MEDIUM means interview is in a few days or user feels somewhat prepared\n"
        f"   - LOW means interview is later or user has enough time\n"
        f"3. preparedness_level: CONFIDENT, MODERATE, or UNDERPREPARED\n\n"
        f"Reply STRICTLY in this JSON format with no extra text:\n"
        f'{{"job_role": "role name", "urgency_level": "LOW/MEDIUM/HIGH", '
        f'"preparedness_level": "CONFIDENT/MODERATE/UNDERPREPARED"}}'
    )

    try:
        result = json.loads(response.content)
        job_role = result.get("job_role", "Unknown role")
        urgency_level = result.get("urgency_level", "MEDIUM")
        preparedness_level = result.get("preparedness_level", "MODERATE")
    except (json.JSONDecodeError, TypeError):
        job_role = "Unknown role"
        urgency_level = "MEDIUM"
        preparedness_level = "MODERATE"

    return {
        "job_role": job_role,
        "urgency_level": urgency_level,
        "preparedness_level": preparedness_level,
        "messages": [
            f"[understand_interview_context] role={job_role}, "
            f"urgency={urgency_level}, preparedness={preparedness_level}"
        ],
    }


def technical_specialist(state: InterviewPrepState) -> dict:
    """
    Suggests technical topics to review for the target role.
    """

    response = llm.invoke(
        f"You are a technical interview preparation specialist.\n\n"
        f"User input: '{state.user_input}'\n"
        f"Target role: {state.job_role}\n"
        f"Urgency level: {state.urgency_level}\n"
        f"Preparedness level: {state.preparedness_level}\n\n"
        f"Suggest the most important technical topics to review for this interview.\n"
        f"Focus on high-probability interview areas, not a huge syllabus.\n"
        f"Include:\n"
        f"- Top technical concepts\n"
        f"- One or two hands-on practice tasks\n"
        f"- Common mistakes to avoid\n\n"
        f"Keep it practical and concise."
    )

    return {
        "technical_suggestion": response.content,
        "messages": ["[technical_specialist] Done"],
    }


def behavioral_specialist(state: InterviewPrepState) -> dict:
    """
    Suggests behavioral interview story prompts using STAR method.
    """

    response = llm.invoke(
        f"You are a behavioral interview coach.\n\n"
        f"User input: '{state.user_input}'\n"
        f"Target role: {state.job_role}\n"
        f"Urgency level: {state.urgency_level}\n"
        f"Preparedness level: {state.preparedness_level}\n\n"
        f"Suggest behavioral story prompts for this role using the STAR method.\n"
        f"Include:\n"
        f"- 4 to 5 likely behavioral questions\n"
        f"- What kind of real example the candidate should prepare\n"
        f"- How to structure each answer briefly using STAR\n\n"
        f"Keep it concise and interview-focused."
    )

    return {
        "behavioral_suggestion": response.content,
        "messages": ["[behavioral_specialist] Done"],
    }


def confidence_specialist(state: InterviewPrepState) -> dict:
    """
    Suggests confidence-building habits before the interview.
    """

    response = llm.invoke(
        f"You are a confidence and interview mindset coach.\n\n"
        f"User input: '{state.user_input}'\n"
        f"Target role: {state.job_role}\n"
        f"Urgency level: {state.urgency_level}\n"
        f"Preparedness level: {state.preparedness_level}\n\n"
        f"Suggest simple confidence-building habits before the interview.\n"
        f"Include:\n"
        f"- Breathing or grounding technique\n"
        f"- A short confidence routine\n"
        f"- How to handle nervousness during the interview\n"
        f"- A short self-talk line\n\n"
        f"Keep it practical and under 6 sentences."
    )

    return {
        "confidence_suggestion": response.content,
        "messages": ["[confidence_specialist] Done"],
    }


def decide_prep_path(state: InterviewPrepState) -> dict:
    """
    Reads all specialist outputs and decides whether the user needs:
    - Quick Prep: 1-hour focused drill
    - Deep Prep: 3-hour structured prep plan
    """

    response = llm.invoke(
        f"You are an interview prep decision system.\n\n"
        f"User input: '{state.user_input}'\n"
        f"Target role: {state.job_role}\n"
        f"Urgency level: {state.urgency_level}\n"
        f"Preparedness level: {state.preparedness_level}\n\n"
        f"Here are the specialist suggestions:\n\n"
        f"TECHNICAL:\n{state.technical_suggestion}\n\n"
        f"BEHAVIORAL:\n{state.behavioral_suggestion}\n\n"
        f"CONFIDENCE:\n{state.confidence_suggestion}\n\n"
        f"Decision rule:\n"
        f"- Choose QUICK PREP if the interview is very soon OR the user needs only a focused last-minute drill.\n"
        f"- Choose DEEP PREP if there is enough time and the user needs structured improvement across technical, behavioral, and confidence areas.\n"
        f"- If urgency is HIGH, usually choose QUICK PREP because there is limited time.\n"
        f"- If preparedness is UNDERPREPARED but urgency is LOW or MEDIUM, usually choose DEEP PREP.\n\n"
        f"Reply STRICTLY in this JSON format with no extra text:\n"
        f'{{"needs_deep_prep": true/false, "reason": "one sentence explanation"}}'
    )

    try:
        result = json.loads(response.content)
        needs_deep_prep = result["needs_deep_prep"]
        reason = result["reason"]
    except (json.JSONDecodeError, KeyError, TypeError):
        # Safe fallback: if interview seems urgent, route to quick prep
        needs_deep_prep = False
        reason = "Could not parse decision, defaulting to quick prep."

    return {
        "needs_deep_prep": needs_deep_prep,
        "prep_reason": reason,
        "messages": [f"[decide_prep_path] deep_prep={needs_deep_prep}"],
    }


def quick_prep_plan(state: InterviewPrepState) -> dict:
    """
    Creates a 1-hour focused interview drill.
    """

    response = llm.invoke(
        f"You are a senior interview preparation coach.\n\n"
        f"Create a 1-hour QUICK PREP plan for this user.\n\n"
        f"User input: '{state.user_input}'\n"
        f"Target role: {state.job_role}\n"
        f"Urgency level: {state.urgency_level}\n"
        f"Preparedness level: {state.preparedness_level}\n"
        f"Decision reason: {state.prep_reason}\n\n"
        f"Use these specialist suggestions:\n\n"
        f"TECHNICAL:\n{state.technical_suggestion}\n\n"
        f"BEHAVIORAL:\n{state.behavioral_suggestion}\n\n"
        f"CONFIDENCE:\n{state.confidence_suggestion}\n\n"
        f"Create a focused 1-hour plan with:\n"
        f"1. Top 3 gaps to focus on\n"
        f"2. Timed 60-minute schedule\n"
        f"3. One technical drill\n"
        f"4. One behavioral STAR story drill\n"
        f"5. One confidence routine before the call\n\n"
        f"Make the output structured, practical, and easy to follow."
    )

    return {
        "final_plan": f"QUICK INTERVIEW PREP PLAN - 1 HOUR\n{'=' * 50}\n{response.content}",
        "messages": ["[quick_prep_plan] Generated 1-hour quick plan"],
    }


def deep_prep_plan(state: InterviewPrepState) -> dict:
    """
    Creates a 3-hour structured interview preparation plan.
    """

    response = llm.invoke(
        f"You are a senior interview preparation coach.\n\n"
        f"Create a 3-hour DEEP PREP plan for this user.\n\n"
        f"User input: '{state.user_input}'\n"
        f"Target role: {state.job_role}\n"
        f"Urgency level: {state.urgency_level}\n"
        f"Preparedness level: {state.preparedness_level}\n"
        f"Decision reason: {state.prep_reason}\n\n"
        f"Use these specialist suggestions:\n\n"
        f"TECHNICAL:\n{state.technical_suggestion}\n\n"
        f"BEHAVIORAL:\n{state.behavioral_suggestion}\n\n"
        f"CONFIDENCE:\n{state.confidence_suggestion}\n\n"
        f"Create a structured 3-hour plan with timed blocks:\n"
        f"1. Technical revision block\n"
        f"2. Hands-on/system-design/problem-solving block\n"
        f"3. Behavioral STAR story preparation block\n"
        f"4. Mock interview/self-review block\n"
        f"5. Confidence and closing routine\n\n"
        f"Make the output structured, practical, and easy to follow."
    )

    return {
        "final_plan": f"DEEP INTERVIEW PREP PLAN - 3 HOURS\n{'=' * 50}\n{response.content}",
        "messages": ["[deep_prep_plan] Generated 3-hour deep plan"],
    }


def route_after_decision(state: InterviewPrepState) -> str:
    if state.needs_deep_prep:
        return "deep"
    else:
        return "quick"


graph = StateGraph(InterviewPrepState)

graph.add_node("understand_interview_context", understand_interview_context)
graph.add_node("technical_specialist", technical_specialist)
graph.add_node("behavioral_specialist", behavioral_specialist)
graph.add_node("confidence_specialist", confidence_specialist)
graph.add_node("decide_prep_path", decide_prep_path)
graph.add_node("quick_prep_plan", quick_prep_plan)
graph.add_node("deep_prep_plan", deep_prep_plan)

graph.add_edge(START, "understand_interview_context")

# Parallel fan-out
graph.add_edge("understand_interview_context", "technical_specialist")
graph.add_edge("understand_interview_context", "behavioral_specialist")
graph.add_edge("understand_interview_context", "confidence_specialist")

# Fan-in to decision node
graph.add_edge("technical_specialist", "decide_prep_path")
graph.add_edge("behavioral_specialist", "decide_prep_path")
graph.add_edge("confidence_specialist", "decide_prep_path")

# Conditional routing
graph.add_conditional_edges(
    "decide_prep_path",
    route_after_decision,
    {
        "quick": "quick_prep_plan",
        "deep": "deep_prep_plan",
    },
)

graph.add_edge("quick_prep_plan", END)
graph.add_edge("deep_prep_plan", END)

app = graph.compile()


def run_interview_prep(user_input: str):
    print("=" * 60)
    print("  INTERVIEW PREP PLANNER")
    print(f"  You said: \"{user_input}\"")
    print("=" * 60)

    result = app.invoke(
        {
            "user_input": user_input,
            "messages": [],
        }
    )

    print("\n" + "=" * 60)
    print("  YOUR PERSONALIZED INTERVIEW PREP PLAN")
    print("=" * 60)
    print(f"\n{result['final_plan']}")

    print("\n" + "-" * 60)
    print("  MESSAGE LOG")
    print("-" * 60)
    for msg in result["messages"]:
        print(f"  {msg}")

    return result


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  INTERVIEW PREP PLANNER")
    print("=" * 60)
    print("\n  Tell me your interview role and how prepared you feel.")
    print("  Example: I have a senior backend engineer interview tomorrow and I feel underprepared.")
    print("  Type 'quit' to exit.\n")

    while True:
        user_input = input("  Interview situation > ").strip()

        if user_input.lower() in ("quit", "exit", "q"):
            print("\n  All the best for your interview. Goodbye!\n")
            break

        if not user_input:
            continue

        run_interview_prep(user_input)
        print("\n")
