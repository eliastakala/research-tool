from dotenv import load_dotenv
import os
from pathlib import Path
from langchain_anthropic import ChatAnthropic
from langchain_core.tools import tool
from langchain.agents import create_agent
from tavily import TavilyClient
import pymupdf

load_dotenv()

def hello():
    res = "Hello from qualitative"
    return res

def make_pdf_reader_tool(pdf_path: Path):
    # Extract text once upfront, tool just searches it
    doc = pymupdf.open(pdf_path)
    full_text = "\n".join(page.get_text() for page in doc)
    doc.close()

    @tool
    def read_pdf(query: str) -> str:
        """Search the uploaded PDF for information relevant to the query.
        Returns the full document text. Use this to answer questions about the PDF."""
        # For MVP, return full text — for larger docs you'd chunk + embed
        return full_text #[:15000]  # Token-safe truncation

    return read_pdf


def make_tavily_search_tool():
    client = TavilyClient()

    @tool
    def web_search(query: str) -> str:
        """Search the web for current information. Use for finding research,
        news, definitions, or any external context."""
        results = client.search(query, max_results=5)
        formatted = []
        for r in results["results"]:
            formatted.append(f"**{r['title']}**\n{r['url']}\n{r['content']}\n")
        return "\n---\n".join(formatted) or "No results found."

    return web_search


def qualitative_research(question: str, pdf_path: Path | None = None):
    tools = [make_tavily_search_tool()]
    if pdf_path:
        tools.append(make_pdf_reader_tool(pdf_path))

    model = ChatAnthropic(model="claude-sonnet-4-20250514")
    agent = create_agent(model, tools=tools)

    context = ""
    if pdf_path:
        context = f"You have access to a PDF document: {pdf_path.name}. "

    result = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": f"{context}{question}",
            }
        ]
    })
    return result["messages"][-1].content


if __name__ == "__main__":
    # Example 1:
    answer = qualitative_research(
        "What is the main benefit of enabling exchange in transactions with compatibility requirements, like organ donation? Furthermore, based on the article, what is the mathematical elegance of this and what aspects are generalizable to other pressing issues? If you are unsure about something you can fetch up-to-date information.",
        pdf_path=Path("./context-research/kidney_exchange.pdf")
    )
    print("=== Expert Research ===")
    print(answer)