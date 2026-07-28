import json
from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)


def extract_travel_details(llm, query: str):

    prompt = f"""
You are a travel information extraction system.

Extract travel details from the user query.

Return ONLY JSON.
Do not add markdown.
Do not explain.

JSON format:

{{
    "search_type": "",
    "origin": "",
    "destination": "",
    "departure_date": "",
    "return_date": "",
    "passengers": 1,
    "airline": "",
    "flight_number": "",
    "cabin_class": ""
}}


Rules:

1. Convert airport names to IATA codes.

Examples:
Dubai -> DXB
Abu Dhabi -> AUH
London Heathrow -> LHR
New York JFK -> JFK

2. If flight number exists:
Example:
EK202
QR713

Put it in flight_number.

3. search_type values:

flight_status
flight_search
unknown


User query:

{query}

"""


    response = llm.invoke(
        [
            SystemMessage(
                content=
                "You extract structured travel data."
            ),

            HumanMessage(
                content=prompt
            )
        ]
    )


    content = response.content.strip()


    try:

        details = json.loads(
            content
        )

        return details


    except json.JSONDecodeError:


        return {

            "search_type":"unknown",

            "origin":None,

            "destination":None,

            "departure_date":None,

            "return_date":None,

            "passengers":1,

            "airline":None,

            "flight_number":None,

            "cabin_class":None,

            "raw_response":content
        }