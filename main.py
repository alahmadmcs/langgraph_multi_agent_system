import os
import operator
from typing import TypedDict, Annotated

import psycopg
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.postgres import PostgresSaver
from langchain_core.messages import(
    AnyMessage,
    AIMessage,
    HumanMessage,
    SystemMessage
)

from langchain_groq import ChatGroq
from tools.flight_tool import search_flights
from tools.tavily_tool import tavily_search
from tools.travel_extractor import extract_travel_details
from dotenv import load_dotenv
load_dotenv()

DATABASE_URL=os.getenv("DATABASE_URL")

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY")
)

class TravelState(TypedDict):
    messages: Annotated[
        list[AnyMessage],
        operator.add
    ]
    user_query:str
    travel_details:dict
    flight_results:str
    hotel_results:str
    itinerary:str
    llm_calls:int

def flight_agent(state:TravelState):
    query=state["user_query"]
    details = extract_travel_details(
        llm,
        query
    )

   
   
    if not details.get("origin"):
        return {
            "flight_results":
            "Please provide departure city/airport"
        }


    if not details.get("destination"):
        return {
            "flight_results":
            "Please provide destination city/airport"
        }
    
    flight_data=search_flights(details)
    #print(flight_data)
    return {
        "flight_results": flight_data,
        "messages": [
            AIMessage(content=f"Flight results fetched")
        ],
        "llm_calls": state.get("llm_calls",0) +1
    }


def hotel_agent(state:TravelState):
    query=f"Best hotesl for {state["user_query"]}"
    hotel_results=tavily_search(query)
    return {
        "hotel_results":hotel_results,
        "messages": [
            AIMessage(content=f"Hotel information fetched")
        ],
        "llm_calls": state.get("llm_calls",0) +1
    }

def itinerary_agent(state:TravelState):
    prompt=f"""
    Create a travel itinerary User Query {state["user_query"]}

    Flight Results: {state['flight_results']}

    Hotel Results: {state['hotel_results']}
    """

    response=llm.invoke([
        SystemMessage(
            content="You are an expert travel planner"
        ),
        HumanMessage(content=prompt)
    ])

    return {
        "itinerary": response.content,
        "messages": [response],
        "llm_calls": state.get("llm_calls",0) + 1
    }

def final_agent(state:TravelState):
    final_prompt=f"""
        Generate final travel response.

        Flights:
        {state["flight_results"]}

        Hotels:
        {state['hotel_results']}

        Itinerary: 
        {state['itinerary']}
        """

    response=llm.invoke([
        HumanMessage(content=final_prompt)
    ])

    return {
        "messages": [response],
        "llm_calls": state.get("llm_calls",0) +1
    }



graph=StateGraph(TravelState)
graph.add_node("flight_agent",flight_agent)
graph.add_node("hotel_agent",hotel_agent)
graph.add_node("itinerary_agent",itinerary_agent)
graph.add_node("final_agent",final_agent)

graph.add_edge(START,"flight_agent")
graph.add_edge("flight_agent","hotel_agent")
graph.add_edge("hotel_agent","itinerary_agent")
graph.add_edge("itinerary_agent","final_agent")
graph.add_edge("final_agent",END)


_conn = psycopg.connect(
    DATABASE_URL,
    autocommit=True
)
checkpointer=PostgresSaver(_conn)
checkpointer.setup()

app=graph.compile(checkpointer=checkpointer)

# if __name__ == "__main__":
#     config={
#         "configurable":{
#             "thread_id": "G5_Tech"
#         }
#     }
#     user_input=input("Enter user travel request: ")

#     result = app.invoke(
#         {
#             "messages": [
#                 HumanMessage(content=user_input)
#             ],
#             "user_query": user_input,
#             "flight_results": "",
#             "hotel_results": "",
#             "itinerary": "",
#             "llm_calls": 0
            
#         },
#         config=config
#     )

    # print("\n Final Response:\n")
    # for message in result["messages"]:
    #     print(message.content)