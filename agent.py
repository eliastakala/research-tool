from dotenv import load_dotenv
import os
import kagglehub
from pathlib import Path
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from e2b_code_interpreter import Sandbox
from langchain.agents import create_agent

load_dotenv()

# Download dataset and pick one file for testing
path = kagglehub.dataset_download("uciml/bioassay-datasets")
test_file = next(Path(path).glob("*.csv"))
print(f"Dataset path: {path}")
print(f"Test file: {test_file.name}")

@tool
def run_code(code: str) -> str:
    """Execute Python code and return the output. Use this for data analysis."""
    with Sandbox.create() as sandbox:
        with open(test_file, "rb") as f:
            sandbox.files.write(f"/home/user/{test_file.name}", f)
        print(f"Uploaded: {test_file.name}")

        execution = sandbox.run_code(code)
        if execution.error:
            return f"Error: {execution.error}"
        output = "\n".join([str(r) for r in execution.results])
        logs = "".join(execution.logs.stdout)
        return output or logs or "No output"

model = ChatAnthropic(model="claude-sonnet-4-20250514")
agent = create_agent(model, tools=[run_code])

result = agent.invoke({
    "messages": [
        {"role": "user", "content": f"I have uploaded {test_file.name} to /home/user/. Show me the first few rows and basic statistics of the dataset."}
    ]
})

print(result["messages"][-1].content)