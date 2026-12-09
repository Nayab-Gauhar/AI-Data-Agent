from data_agent.agents.route_data_agent import data_agent
from langchain_core.messages import HumanMessage

if __name__ == "__main__":

    response = data_agent.invoke(
        {"messages":[HumanMessage(content="What are the tables available in the database and what data is available in each table give me in hinglish?")],
         "route_response": ""}
    )

    print(response['messages'][-1].content)