from datetime import datetime, timezone
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    failed: list[str]


def node(name, action, log):
    def run(state):
        started = datetime.now(timezone.utc)
        try:
            action()
            error = ""
        except Exception as e:
            error = f"{type(e).__name__}: {e}"[:500]
        log(name, started, error)
        return {"failed": state["failed"] + ([name] if error else [])}
    return run


def build(steps, log):
    graph, previous = StateGraph(State), START
    for name, action in steps:
        graph.add_node(name, node(name, action, log))
        graph.add_edge(previous, name)
        previous = name
    graph.add_edge(previous, END)
    return graph.compile()
