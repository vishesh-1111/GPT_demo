# create_dataset.py
import json
from langsmith import Client
from dotenv import load_dotenv

load_dotenv()

DATASET_NAME = "college-admissions-evals"

def load_jsonl(path: str = "evals.jsonl"):
    evals = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("//"):
                continue
            evals.append(json.loads(line))
    return evals

def main():
    client = Client()

    # Create dataset in LangSmith
    dataset = client.create_dataset(
        dataset_name=DATASET_NAME,
        description="Indian college admissions Q&A evals",
    )

    # Map JSONL fields → LangSmith inputs/outputs schema
    evals = load_jsonl("evals.jsonl")
    examples = [
        {
            "inputs":  {"question": e["user_query"]},
            "outputs": {"answer":   e["expected_output"]},
        }
        for e in evals
    ]

    client.create_examples(dataset_id=dataset.id, examples=examples)
    print(f"✅ Created dataset '{DATASET_NAME}' with {len(examples)} examples.")

if __name__ == "__main__":
    main()