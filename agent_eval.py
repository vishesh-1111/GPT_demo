# eval_agent.py
from langsmith import Client
from langchain_anthropic import ChatAnthropic
from agentevals.trajectory.llm import (
    create_trajectory_llm_as_judge,
    TRAJECTORY_ACCURACY_PROMPT_WITH_REFERENCE,
)
from langchain_core.messages import HumanMessage, AIMessage
from agent import graph
from dotenv import load_dotenv

load_dotenv()

DATASET_NAME = "college-admissions-evals"

# ─── Target function ──────────────────────────────────────────────────────────
# LangSmith calls this with each example's `inputs` dict
# and expects a dict back matching your `outputs` schema

def run_agent(inputs: dict) -> dict:
    result = graph.invoke({"question": inputs["question"]})
    return {"answer": result["answer"]}

# ─── LLM-as-judge evaluator ───────────────────────────────────────────────────
# Uses agentevals with Claude as judge
# Wraps plain answer strings as minimal message trajectories for the evaluator

judge = ChatAnthropic(model="claude-sonnet-4-6")

trajectory_evaluator = create_trajectory_llm_as_judge(
    prompt=TRAJECTORY_ACCURACY_PROMPT_WITH_REFERENCE,
    judge=judge,
)

def correctness_evaluator(outputs: dict, reference_outputs: dict) -> dict:
    """
    Adapts plain input/output strings into the message format
    agentevals trajectory judge expects, then returns a LangSmith score.
    """
    actual   = outputs.get("answer", "")
    expected = reference_outputs.get("answer", "")

    result = trajectory_evaluator(
        outputs=[AIMessage(content=actual)],
        reference_outputs=[AIMessage(content=expected)],
    )

    return {
        "key":     "correctness",
        "score":   1 if result.get("score") else 0,
        "comment": result.get("comment", ""),
    }

# ─── Run evaluation ───────────────────────────────────────────────────────────

def main():
    client = Client()

    experiment_results = client.evaluate(
        run_agent,
        data=DATASET_NAME,
        evaluators=[correctness_evaluator],
        experiment_prefix="admissions-agent-eval",
        description="LLM-as-judge eval on college admissions agent",
    )

    print(experiment_results)

if __name__ == "__main__":
    main()