import os

from  dotenv import load_dotenv
from langchain_core.decisions import Noul
from langchain_typesafe import TypeSafeClassifier

load_dotenv()

API_KEY_MODEL = os.getenv("API_KEY_MODEL","")
TYPE_SAFE_URL = os.getenv("BASE_URL_MODEL","")

classifier = TypeSafeClassifier(
    api_key=API_KEY_MODEL,
    base_url=TYPE_SAFE_URL,
    model="google/gemini-decision-2"
)

Questions = {
    "urgent":  Noul(instructions="""
        Is this message explicitly requesting immediate action?
        Consider the requested timeframe and wording.
        Do not classify a message as urgent solely because
        it describes a technical failure or customer impact.
        If the sender explicitly says the issue can be handled
        next week, classify it as not urgent.
        """)
}

STATE = "The deploy failed twice and customers are seeing 500s. Can someone look next week?"

response = classifier.invoke({"state": STATE, "questions": Questions})

urgency = response.nouls["urgent"].noul

if urgency >= 0.8:
    print("Call the on-call engineer immediately.")
else:
    print("Open a ticket and assign it to the next available engineer.")


pass