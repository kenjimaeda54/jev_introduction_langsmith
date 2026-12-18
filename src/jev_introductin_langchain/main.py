import os

from  dotenv import load_dotenv
from langchain_core.decisions import Noul
from langchain_typesafe import TypeSafeClassifier

load_dotenv()

TYPE_SAFE_AI = os.getenv("TYPE_SAFE_AI","")

classifier = TypeSafeClassifier(api_key=TYPE_SAFE_AI)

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

STATE = "The deploy failed twice and customers are seeing 500s. Can someone look now?"

response = classifier.invoke({"state": STATE, "questions": Questions})

urgency = response.nouls["urgent"].noul

pass