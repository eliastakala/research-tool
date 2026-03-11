from dotenv import load_dotenv
import os
import kagglehub
from pathlib import Path
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from e2b_code_interpreter import Sandbox
from langchain.agents import create_agent

load_dotenv()

def make_run_code_tool(sandbox: Sandbox):
    @tool
    def run_code(code: str) -> str:
        """Execute Python code and return the output. Use this for data analysis."""
        execution = sandbox.run_code(code)
        if execution.error:
            return f"Error: {execution.error}"
        output = "\n".join([str(r) for r in execution.results])
        logs = "".join(execution.logs.stdout)
        return output or logs or "No output"
    return run_code


def analyze_dataset(file_path: Path, question: str):
    with Sandbox.create() as sandbox:
        # Upload once, reused across all tool calls
        with open(file_path, "rb") as f:
            sandbox.files.write(f"/home/user/{file_path.name}", f)
        print(f"Uploaded: {file_path.name}")

        run_code = make_run_code_tool(sandbox)
        model = ChatAnthropic(model="claude-sonnet-4-20250514")
        agent = create_agent(model, tools=[run_code])

        result = agent.invoke({
            "messages": [
                {
                    "role": "user",
                    "content": f"File available at /home/user/{file_path.name}. {question}",
                }
            ]
        })
        return result["messages"][-1].content


if __name__ == "__main__":
    # Download dataset and pick one file
    path = kagglehub.dataset_download("uciml/bioassay-datasets")
    test_file = next(Path(path).glob("*.csv"))
    print(f"Dataset path: {path}")
    print(f"Test file: {test_file.name}")

    answer = analyze_dataset(
        test_file,
        "Show me the first few rows and basic statistics of the dataset.",
    )
    print(answer)