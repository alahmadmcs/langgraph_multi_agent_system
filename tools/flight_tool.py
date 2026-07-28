
# Example free API usage
# - AviationStack


# create api key
# https://aviationstack.com/ 
# pip install requests


    
import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("AVIATIONSTACK_API_KEY")

def search_flights(details):

    url = (
        "http://api.aviationstack.com/v1/flights"
    )


    params = {

        "access_key":API_KEY,

        "limit":5
    }

    #response = requests.get(url, params=params)

    # print(response.url)
    # print(response.json())

    # # Flight number search

    if details.get(
        "flight_number"
    ):

        params[
            "flight_iata"
        ] = details[
            "flight_number"
        ]


    # Route search

    elif (
        details.get("origin")
        and
        details.get("destination")
    ):

        params[
            "dep_iata"
        ] = details["origin"]


        params[
            "arr_iata"
        ] = details["destination"]
        
    print(params)
    response=requests.get(
        url,
        params=params,
        timeout=10
    )


    data=response.json()
   # print(data)

    flights=[]


    for flight in data.get("data",[]):
        flights.append(
            f"""
            Flight:
            {flight.get('flight',{}).get('iata')}

            Airline:
            {flight.get('airline',{}).get('name')}

            Departure:
            {flight.get('departure',{}).get('airport')}

            Arrival:
            {flight.get('arrival',{}).get('airport')}

            Status:
            {flight.get('flight_status')}
            """
        )

    #print(flights)

    return "\n".join(flights)