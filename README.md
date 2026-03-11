## About

Wanted to try how well doing research, that is, reading background material, formulating hypothesis, testing that and interpreting results can be automated.

More general ambition is to try various capabilities, which could be turned into agentic workflows.

## Current approach

Contextual:

Qualitative researcher reads white papers and metadata of quantitative data we use. The researcher can search web for up to date information. The output is formulating hypothesis and research plan that works as an input for quantitative researcher. The quant can access the quantitative data and write code for the analysis, therefore, it operates as "voice of the data".

Technical:

LangGraph/LangChain for the AI stuff, logging with LangSmith. Currently using Anthropic API for the models, Tavily for websearching, E2B for code interpreter and PyMuPDF for reading pdfs.

## Future ToDos

- Planning to add evaluation for various steps and structured outputs
- Developing better rubric for the research
- Containerization
- Frontend
- Doing badass research:D

## Motivation

- Learning
- Recognizing patterns is fun
- Formulating research approach and interpreting results is fun
- Want to to comprehensive research without using too much time for details

## Desired outcome

- Ability to conduct research in a repeatable predictable way with LLMs
- Not replacing researchers, but just figuring out can providing a research framework for an agent yield cool results