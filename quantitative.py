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


def analyze_dataset(data_path: Path, question: str):
    with Sandbox.create() as sandbox:
        if data_path.is_dir():
            files = list(data_path.glob("*"))
            for f in files:
                if f.is_file():
                    with open(f, "rb") as fh:
                        sandbox.files.write(f"/home/user/{f.name}", fh)
            file_list = ", ".join(f.name for f in files if f.is_file())
            context = f"Files available in /home/user/: {file_list}"
            print(f"Uploaded {len(files)} files")
        else:
            with open(data_path, "rb") as f:
                sandbox.files.write(f"/home/user/{data_path.name}", f)
            context = f"File available at /home/user/{data_path.name}"
            print(f"Uploaded: {data_path.name}")

        run_code = make_run_code_tool(sandbox)
        model = ChatAnthropic(model="claude-sonnet-4-20250514")
        agent = create_agent(model, tools=[run_code])

        result = agent.invoke({
            "messages": [
                {
                    "role": "user",
                    "content": f"{context}. {question}",
                }
            ]
        })
        return result["messages"][-1].content


if __name__ == "__main__":
    # # Download dataset and pick one file
    # path = kagglehub.dataset_download("uciml/bioassay-datasets")
    # test_file = next(Path(path).glob("*.csv"))
    # print(f"Dataset path: {path}")
    # print(f"Test file: {test_file.name}")

    # answer = analyze_dataset(
    #     test_file,
    #     "Show me the first few rows and basic statistics of the dataset.",
    # )
    # print(answer)

    path = Path("./datasets/50")
    answer = analyze_dataset(
        path,
        "Read all the text files and give me a summary of the contents.",
    )
    print(answer)