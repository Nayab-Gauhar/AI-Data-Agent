from types import SimpleNamespace

from langchain_core.messages import AIMessage, HumanMessage

from data_agent.agents import route_data_agent


def test_router_falls_back_to_general(monkeypatch):
    monkeypatch.setattr(
        route_data_agent,
        "llm_router",
        SimpleNamespace(invoke=lambda _: None),
    )
    monkeypatch.setattr(
        route_data_agent,
        "llm",
        SimpleNamespace(invoke=lambda _: AIMessage(content="Hi! I can help with data.")),
    )

    result = route_data_agent.data_agent.invoke({
        "messages": [HumanMessage(content="Hi")],
        "route_response": "",
    })

    assert result["route_response"] == "general"
    assert result["messages"][-1].content == "Hi! I can help with data."