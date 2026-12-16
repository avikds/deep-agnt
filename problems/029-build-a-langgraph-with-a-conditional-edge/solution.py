def build_graph():
    """Return a compiled LangGraph that loops `work` then runs `finish`."""

    import operator
    from typing import Annotated, TypedDict
    from langgraph.graph import END, START, StateGraph

    class State(TypedDict):
        log: Annotated[list, operator.add]
        count: int

    def work(state: State):
        return {
            "log": ["work"],
            "count": state["count"] + 1
        }

    def finish(state: State):
        return {
            "log": ["finish"]
        }

    def route(state: State):
        if state["count"] < 3:
            return "work"
        return "finish"

    graph = StateGraph(State)

    graph.add_node("work", work)
    graph.add_node("finish", finish)

    graph.add_edge(START, "work")

    graph.add_conditional_edges(
        "work",
        route,
        {
            "work": "work",
            "finish": "finish"
        }
    )

    graph.add_edge("finish", END)

    return graph.compile()
