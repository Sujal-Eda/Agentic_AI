from langgraph.graph import StateGraph, START, END
from typing import List, TypedDict, Annotated, Optional, Literal
import os
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import operator

load_dotenv()
VLLM_MODEL = os.getenv("VLLM_MODEL", "")
VLLM_URL = os.getenv("VLLM_URL", "")

llm = ChatOpenAI(
    base_url=f"{VLLM_URL}/v1",
    api_key="token-abc123",  # vLLM accepts any non-empty string
    model=VLLM_MODEL,
)

class sentiment(BaseModel):
    sentiment: Literal["positive", "negative"] = Field(description="The sentiment of the post")
    
class diagnosis(BaseModel):
    issues: Literal["bug", "feature", "support", "other"] = Field(description="The category of the issue in the review")
    tone: Literal["positive", "angry", "frustrated", "calm"] = Field(description="The tone of the review")
    urgency: Literal["low", "medium", "high"] = Field(description="The urgency of the issue in the review")

model = llm
structured_model = model.with_structured_output(sentiment)

class conditional(TypedDict):
    review: str
    sentiment: Literal["positive", "negative"]
    diagnosis: dict
    response: str

def find_sentiment(state:conditional) -> conditional:
    prompt = f'What is the sentiment of the following review - {state["review"]}'
    sentiment = structured_model.invoke(prompt).sentiment
    return {'sentiment': sentiment}

def positive_response(state:conditional) -> conditional:
    prompt = f'Please provide a positive response to the following review - {state["review"]}'
    response = model.invoke(prompt).content
    return {'response': response}

def run_diagnosis(state: conditional) -> conditional:

    prompt = f"""Diagnose this negative review:\n\n{state['review']}\nReturn issue_type, tone, and urgency."""
    diagnosis_model = model.with_structured_output(diagnosis)
    response = diagnosis_model.invoke(prompt)

    return {'diagnosis': response.model_dump()}

def negative_response(state:conditional) -> conditional:
    diagnosis = state['diagnosis']
    prompt = f"""You are a support assistant.
The user had a '{diagnosis['issues']}' issue, sounded '{diagnosis['tone']}', and marked urgency as '{diagnosis['urgency']}'.
Write an empathetic, helpful resolution message.
"""
    response = model.invoke(prompt).content
    return {'response': response}

def check_sentiment(state:conditional) -> Literal["positive_response", "run_diagnosis"]:
    if state['sentiment'] == 'positive':
        return 'positive_response'
    else:
        return 'run_diagnosis'

graph = StateGraph(conditional)
graph.add_node('find_sentiment', find_sentiment)
graph.add_node('positive_response', positive_response)
graph.add_node('run_diagnosis', run_diagnosis)
graph.add_node('negative_response', negative_response)

graph.add_edge(START, 'find_sentiment')
graph.add_conditional_edges('find_sentiment', check_sentiment)

graph.add_edge('positive_response', END)
graph.add_edge('run_diagnosis', 'negative_response')
graph.add_edge('negative_response', END)

workflow = graph.compile()
workflow

intial_state={
    'review': "The software has potential, but the performance is inconsistent and the interface can be confusing at times. Frequent bugs and slow customer support made the overall experience frustrating. Needs significant improvement."
}
result = workflow.invoke(intial_state)
print(result)

from IPython.display import Image

# Generate PNG bytes    
png_data = workflow.get_graph().draw_mermaid_png()

# Save to file
with open("LLM_workflow_graph.png", "wb") as f:
    f.write(png_data)