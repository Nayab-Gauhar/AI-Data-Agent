import os
from data_agent.utils.llm_pick import pick_llm
from data_agent.Models.schema import RouterSchema,DataAgentSchema
from langchain_core.messages import HumanMessage,AIMessage
from langgraph.graph import StateGraph,START,END
from .etl_analyst import etl_analyst
from .sql_analyst import sql_analyst

llm = pick_llm("low")

llm_router = llm.with_structured_output(RouterSchema, method="function_calling")

#print(llm_router.invoke("I want to extract the data from the API endpoint and save it to the data/extract folder in the csv format"))

#---------------------------------- Data Agent ----------------------------------#

def router_node(state : DataAgentSchema):

    messages = state.messages[-1].content

    route_response_dict = llm_router.invoke(messages).model_dump()

    route_response = route_response_dict['answer']

    state.route_response = route_response

    return state


def etl_node(state : DataAgentSchema):

    messages = state.messages[-1].content

    response = etl_analyst.invoke(
        {"messages":[HumanMessage(content=f"""{messages}""")]}
    )
    final_response = response['messages'][-1].content

    state.messages = state.messages + [AIMessage(content=final_response)]

    return state

def sql_node(state : DataAgentSchema):

    messages = state.messages[-1].content

    input_schema = {
        "messages": [],
        "user_question": f"{messages}",
        "curated_ques": "",
        "prompt_query_context": "",
        "generated_sql_query": "",
        "is_safe": "No",
        "comments": "",
        "sql_query_execution_result": "",
        "final_answer": ""
    }

    response = sql_analyst.invoke(input_schema)
    state.messages = state.messages + [response['messages'][-1].content]
    return state

#--------------------------------------   Graph ----------------------------------------#

data_agent_graph = StateGraph(DataAgentSchema)

#NODES
data_agent_graph.add_node("router_node", router_node)
data_agent_graph.add_node("etl_node", etl_node)
data_agent_graph.add_node("sql_node", sql_node)

#Edeges
data_agent_graph.add_edge(START,"router_node")
data_agent_graph.add_conditional_edges("router_node",lambda state: state.route_response,{
    "etl": "etl_node",
    "sql": "sql_node"
})

data_agent_graph.add_edge("etl_node",END)
data_agent_graph.add_edge("sql_node",END)

data_agent = data_agent_graph.compile()

#Optional

# from IPython.display import display, Image
# img = Image(data_agent.get_graph().draw_mermaid_png())
# with open("data_agent_graph.png", "wb") as f:
#     f.write(img.data)

if __name__ == "__main__":

    response = data_agent.invoke(
        {"messages":[HumanMessage(content="What are the tables available in the database and what data is available in each table?")],
         "route_response": ""}
    )

    print(response['messages'][-1].content)