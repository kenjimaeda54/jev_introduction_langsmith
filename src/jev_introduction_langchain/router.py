import os

from  dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ModelRouterMiddleware, ModelChoice
from langchain_openai import ChatOpenAI
from langchain_typesafe import TypeSafeClassifier
from pydantic import SecretStr

load_dotenv()


API_KEY_MODEL = os.getenv("API_KEY_MODEL","")
BASE_URL_MODEL = os.getenv("BASE_URL_MODEL", "")


def make_openrouter_model(model_name: str) -> ChatOpenAI:
    return ChatOpenAI(
        model=model_name,
        api_key=SecretStr(API_KEY_MODEL),
        base_url=f'{BASE_URL_MODEL}/v1',
    )

fast_llm = make_openrouter_model("deepseek/deepseek-v4.1-flash-1017")
powerful_llm = make_openrouter_model("meta/muse-ember-1.1")

router = ModelRouterMiddleware(
    classifier=TypeSafeClassifier(
        api_key=API_KEY_MODEL,
        model="google/gemini-decision-2",
        base_url=BASE_URL_MODEL,
    ),
    choices= {
        "fast": ModelChoice(
            model=fast_llm,
            criteria="Direct lookups, short factual answers, and small localized edits.",
        ),
        "powerful": ModelChoice(
            model=powerful_llm,
            criteria="Multi-step reasoning, architecture, and high-stakes decisions.",
        )
    },
    instructions="Choose the least costly model that can complete the task safely.",
)

agent = create_agent(model=fast_llm, middleware=[router])


if __name__ == "__main__":
    for tasks in [
        "What is the capital of Australia? Answer in one word.",
        "We're migrating a monolith with a 2TB Postgres database to microservices ",
        "with zero downtime. Propose a phased plan and call out the two riskiest steps.",
    ]:

        result =  agent.invoke({"messages": [{"role": "user", "content": tasks}]})
        reply = result["messages"][-1]

        #como pegar oque vem do AIMessage
        print("=================")
        print(f'texto = {reply.content}')
        print(f'modelo_executado = {reply.response_metadata.get("model_name")}')
        print("=================")
        # texto = reply.content  # 'Canberra'
        # meta = reply.response_metadata
        # modelo_executado = meta.get("model_name")  # 'deepseek/deepseek-v4.1-flash-1017'
        # custo = meta.get("cost")  # 9.15e-06
        # tokens = meta.get("token_usage", {})  # prompt/completion/reasoning tokens
        # usage = reply.usage_metadata or {}
