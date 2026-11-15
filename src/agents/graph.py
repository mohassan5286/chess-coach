from langgraph.prebuilt import create_react_agent


def build_agent(llm, tools: list, prompt: str):
    return create_react_agent(llm, tools, prompt=prompt)
