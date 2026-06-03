# agent.py

from dotenv import load_dotenv
load_dotenv()

from langchain_anthropic import ChatAnthropic
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver

from mock_backend_funcs import predict_colleges_and_courses
from college_details_mcp import get_college_details
from exam_details_mcp import get_exam_details
from course_details_mcp import get_course_details
from prompts import PREDICTOR_SYSTEM_PROMPT


# -----------------------------
# LLM
# -----------------------------
llm = ChatAnthropic(
    model="claude-sonnet-4-6",
    temperature=0,
)

# -----------------------------
# Memory
# -----------------------------
memory = MemorySaver()

# -----------------------------
# Agent
# -----------------------------
agent = create_agent(
    llm,
    tools=[predict_colleges_and_courses,get_college_details,get_exam_details,get_course_details],
    system_prompt=PREDICTOR_SYSTEM_PROMPT,
    checkpointer=memory,   
)

# -----------------------------
# Shared thread config
# -----------------------------
config = {
    "configurable": {
        "thread_id": "my-thread-4"
    }
}

print("Type 'exit' to quit.\n")

# -----------------------------
# Chat loop
# -----------------------------
while True:

    query = input("You: ")

    if query.lower() in ["exit", "quit"]:
        break

    response = agent.invoke(
        {
            "messages": [("user", query)]
        },
        config=config
    )

    print("\nAI:", response["messages"][-1].content)
    print()