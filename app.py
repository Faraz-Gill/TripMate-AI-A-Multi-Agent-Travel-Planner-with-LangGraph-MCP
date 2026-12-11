# import traceback
# import uvicorn
# import logfire

# from fastapi import FastAPI, HTTPException
# from pydantic import BaseModel

# from backend.backend import run_travel_agent

# # This is to allow nested event loops for async calls in FastAPI
# import nest_asyncio
# nest_asyncio.apply()

# app = FastAPI(
#     title="TripMate AI",
#     description="LangGraph Multi-Agent Travel Planner API",
#     version="1.0.0"
# )

# # Configure Logfire
# logfire.configure(
#     service_name="tripmate-ai-backend",
#     environment="production"
# )

# # monitor system level resource
# logfire.instrument_system_metrics()

# # Instrument FastAPI
# logfire.instrument_fastapi(app)

# # Request model
# class TravelRequest(BaseModel):
#     message: str
#     thread_id: str | None = None


# # Response model
# class TravelResponse(BaseModel):
#     success: bool
#     thread_id: str
#     answer: str
#     flight_results: str
#     hotel_results: str
#     weather_results: str
#     itinerary: str
#     llm_calls: int


# # Main travel endpoit
# @app.post("/api/travel", response_model=TravelResponse)  #resonse must match structure of TravelResponse
# async def travel_planner(request_data: TravelRequest):
#     try:
#         user_message = request_data.message.strip()

#         if not user_message:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Message cannot be empty."
#             )

#         # Track travel agent execution
#         with logfire.span(
#             "TripMate Travel Agent Execution",
#             thread_id = request_data.thread_id):

#             result = run_travel_agent(
#                 user_input=user_message,
#                 thread_id=request_data.thread_id
#             )

#         logfire.info(
#             "Travel plan generated successfully",
#             thread_id=result["thread_id"],
#             llm_calls=result["llm_calls"]
#         )

#         return {
#             "success": True,
#             "thread_id": result["thread_id"],
#             "answer": result["answer"],
#             "flight_results": result["flight_results"],
#             "hotel_results": result["hotel_results"],
#             "weather_results": result["weather_results"],
#             "itinerary": result["itinerary"],
#             "llm_calls": result["llm_calls"]
#         }

#     except HTTPException:
#         raise

#     except Exception as e:
#         logfire.exception(
#             "Travel planning failed"
#         )

#         print("ERROR:", e)
#         traceback.print_exc()

#         raise HTTPException(
#             status_code=500,
#             detail=str(e)
#         )


# # Health check
# @app.get("/health")
# async def health_check():
#     return {
#         "statu": "ok",
#         "message": "TripMate AI API is running"
#     }

# @app.get("/logfire-test")
# async def logfire_test():

#     logfire.info("TripMate AI Logfire test successful")

#     return {
#         "status": "success",
#         "message": "Logfire test event sent"
#     }

# if __name__ == "__main__":
#     uvicorn.run(
#         "app:app",
#         host="127.0.0.1",
#         port=8000,
#         reload=True
#     )













import traceback
import uvicorn
import logfire

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from backend.backend import run_travel_agent

import nest_asyncio
nest_asyncio.apply()


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="TripMate AI",
    description="LangGraph Multi-Agent Travel Planner API",
    version="1.0.0"
)


# ==========================================
# LOGFIRE CONFIGURATION
# ==========================================

logfire.configure(
    service_name="tripmate-ai-backend",
    environment="production"
)

logfire.instrument_system_metrics()
logfire.instrument_fastapi(app)


# ==========================================
# REQUEST MODEL
# ==========================================

class TravelRequest(BaseModel):
    message: str
    thread_id: str | None = None


# ==========================================
# RESPONSE MODEL
# ==========================================

class TravelResponse(BaseModel):
    success: bool
    thread_id: str
    answer: str
    flight_results: str
    hotel_results: str
    weather_results: str
    itinerary: str
    llm_calls: int


# ==========================================
# MAIN TRAVEL ENDPOINT
# ==========================================

@app.post(
    "/api/travel",
    response_model=TravelResponse
)

async def travel_planner(request_data: TravelRequest):

    try:

        user_message = request_data.message.strip()

        if not user_message:
            raise HTTPException(
                status_code=400,
                detail="Message cannot be empty."
            )

        # ==================================
        # RUN TRAVEL AGENT
        # ==================================

        with logfire.span(
            "TripMate Travel Agent Execution",
            thread_id=request_data.thread_id
        ):

            result = run_travel_agent(
                user_input=user_message,
                thread_id=request_data.thread_id
            )

        # ==================================
        # DEBUG BACKEND RESULTS
        # ==================================

        print("\n====================================")
        print("TRIPMATE FASTAPI RESPONSE DEBUG")
        print("====================================")

        print("\nFLIGHT RESULTS:")
        print(result.get("flight_results"))

        print("\nHOTEL RESULTS:")
        print(result.get("hotel_results"))

        print("\nWEATHER RESULTS:")
        print(result.get("weather_results"))

        print("\nITINERARY:")
        print(result.get("itinerary"))

        print("\nLLM CALLS:")
        print(result.get("llm_calls"))

        print("\n====================================")
        print("END DEBUG")
        print("====================================\n")

        # ==================================
        # VALIDATE WEATHER RESULTS
        # ==================================

        weather_results = result.get(
            "weather_results",
            ""
        )

        if not weather_results:
            print("WARNING: WEATHER RESULTS ARE EMPTY!")

        else:
            print("SUCCESS: WEATHER RESULTS RECEIVED!")

        # ==================================
        # LOG SUCCESS
        # ==================================

        logfire.info(
            "Travel plan generated successfully",
            thread_id=result["thread_id"],
            llm_calls=result["llm_calls"],
            weather_available=bool(weather_results)
        )

        # ==================================
        # RETURN API RESPONSE
        # ==================================

        response_data = {
            "success": True,
            "thread_id": result["thread_id"],
            "answer": result["answer"],
            "flight_results": result.get("flight_results", ""),
            "hotel_results": result.get("hotel_results", ""),
            "weather_results": result.get["weather_results",""],
            "itinerary": result.get("itinerary", ""),
            "llm_calls": result.get("llm_calls", 0)
        }

        print("FASTAPI WEATHER FIELD:")
        print(response_data["weather_results"])

        return response_data

    except HTTPException:
        raise

    except Exception as e:

        logfire.exception(
            "Travel planning failed"
        )

        print("\nTRAVEL PLANNING ERROR:", repr(e))
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
async def health_check():

    return {
        "status": "ok",
        "message": "TripMate AI API is running"
    }


# ==========================================
# LOGFIRE TEST
# ==========================================

@app.get("/logfire-test")
async def logfire_test():

    logfire.info(
        "TripMate AI Logfire test successful"
    )

    return {
        "status": "success",
        "message": "Logfire test event sent"
    }


# ==========================================
# RUN SERVER
# ==========================================

if __name__ == "__main__":

    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )


