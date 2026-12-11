import streamlit as st
import requests
import uuid

## PAGE CONFIGURATION
st.set_page_config(
    page_title="TripMate-AI A Multi Agent Travel Planner with LangGraph and MCP",
    page_icon="✈️",
    layout="wide"
)

## API CONFIGURATION
API_URL = "https://tripmate-ai-backend-wqc7.onrender.com/api/travel"

## SESSION STATE
if "thread_id" not in st.session_state:
    st.session_state.thread_id = f"user_{uuid.uuid4().hex}"

if "messages" not in st.session_state:
    st.session_state.messages = []

if "trip_data" not in st.session_state:
    st.session_state.trip_data = None

## SIDEBAR
with st.sidebar:
    st.title("✈️ TripMate AI")

    if st.button("➕ New Trip", use_container_width=True):
        st.session_state.thread_id = f"user_{uuid.uuid4().hex}"
        st.session_state.messages = []
        st.session_state.trip_data = None
        st.rerun()

    st.caption("Current Thread ID")
    st.code(st.session_state.thread_id)

    st.caption("Powered by")

    st.write("🧠 LangGraph")
    st.write("📊 LangSmith")
    st.write("🔥 Logfire")
    st.write("⚡ Groq")
    st.write("🔎 Tavily MCP")
    st.write("✈️ AviationStack Flights")
    st.write("🌤️ Open Weather")
    st.write("🐘 PostgreSQL")



### MAIN HEADER

st.title("✈️ TripMate AI")
st.caption(
    "Your AI-powered travel assistant. "
    "Plan trips, discover flights, find hotels "
    "and generate personalized itineraries."
)

st.divider()


## WELCOME SCREEN
if not st.session_state.messages:
    st.subheader("🌍 Where would you like to travel?")
    st.write(
        "Tell me your destination, departure city, "
        "travel dates and budget. I'll help you plan your journey."
    )

    suggestions = [
        "Plan a 20-day umrah trip to Saudi Arabia from Pakistan including flights, hotels, and Ziarah under 5 lakhs.",
        "Plan a 7-day budget trip to Malaysia.",
        "Find flights and hotels for Istanbul.",
        "Plan a honeymoon trip to Maldives."
    ]

    cols = st.columns(2)

    for i, suggestion in enumerate(suggestions):
        with cols[i % 2]:
            if st.button(
                suggestion,
                key=f"suggestion_{i}",
                use_container_width=True):

                st.session_state.pending_message = suggestion
                st.rerun()

## DISPLAY CHAT HISTORY
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


## CHAT INPUT
user_input = st.chat_input(
    "Ask TripMate AI to plan your next trip..."
)

pending_message = st.session_state.pop(
    "pending_message",
    None
)


## PROCESS USER MESSAGE
if user_input or pending_message:
    prompt = user_input or pending_message

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate AI response
    with st.chat_message("assistant"):
        with st.spinner(
            "TripMate AI is searching flights, hotels "
            "and preparing your itinerary..."):

            try:
                response = requests.post(
                    API_URL,
                    json={
                        "message": prompt,
                        "thread_id": st.session_state.thread_id
                    },
                    timeout=300
                )

                response.raise_for_status()
                data = response.json()

                # Check API response
                if not data.get("success", False):
                    st.error("Unable to generate your travel plan."
                             )
                    
                else:
                    answer = data.get(
                        "answer",
                        "No answer generated."
                    )

                    # Display complete answer ONCE
                    st.markdown(answer)

                    # Save assistant response
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                    # Save travel results
                    st.session_state.trip_data = data

                    # Rerun to display updated tabs
                    st.rerun()


            except requests.exceptions.ConnectionError:
                st.error(
                    "Cannot connect to FastAPI. "
                    "Make sure your backend is running."
                )

            except requests.exceptions.Timeout:
                st.error(
                    "Request Timed out. Please try again."
                )

            except requests.exceptions.HTTPError as e:
                st.error(
                    f"API Error: {e.response.text}"
                )

            except Exception as e:
                st.error(
                    f"Something went wrong: {str(e)}"
                )
