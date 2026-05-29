# agent.py
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage,AIMessage
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict
from dotenv import load_dotenv
load_dotenv()
from mock_backend_funcs import predict_colleges_and_courses
from langchain.agents import create_agent
llm = ChatAnthropic(
    model="claude-sonnet-4-6",
    thinking={"type": "adaptive"}, 
    temperature=0,
)
from prompts import PREDICTOR_SYSTEM_PROMPT


agent = create_agent(llm, tools=[predict_colleges_and_courses],system_prompt=PREDICTOR_SYSTEM_PROMPT)
query="what about general category for the same branch what is the cutoff there ?"

response = agent.invoke(
    {"messages": [("user", query)]},
    config={
        "configurable": {
            "thread_id": "my-thread-3"
        }
    }
)
# 5. Print the last message from the assistant
print(response["messages"][-1].content)



