from langgraph.graph import StateGraph, START, END
from typing import List, Dict, Optional, TypedDict
from dotenv import load_dotenv
import os
from langchain_openai import ChatOpenAI

load_dotenv()
VLLM_MODEL = os.getenv("VLLM_MODEL", "")
VLLM_URL = os.getenv("VLLM_URL", "")

llm = ChatOpenAI(
    base_url=f"{VLLM_URL}/v1",
    api_key="token-abc123",  # vLLM accepts any non-empty string
    model=VLLM_MODEL,
)

class LLMState(TypedDict):
    question: str
    answer: str
    accuracy: float

def question(state: LLMState) -> LLMState:
    question = state['question']
    prompt = f'Answer the question: {question}'
    answer = llm.invoke(prompt).content
    return LLMState(question=question, answer=answer)

def answer(state: LLMState) -> LLMState:
    answer = state['answer']
    prompt = f'Is the answer correct: {answer}'
    accuracy = llm.invoke(prompt).content
    return LLMState(answer=answer, accuracy=float(accuracy))

def accuracy(state: LLMState) -> LLMState:
    accuracy = state['accuracy']
    return LLMState(accuracy=accuracy)


graph = StateGraph(LLMState)
graph.add_node('question', question)
graph.add_node('answer', answer)
graph.add_node('accuracy', accuracy)
graph.add_edge(START, 'question')
graph.add_edge('question', 'answer')
graph.add_edge('answer', 'accuracy')
graph.add_edge('accuracy', END)

workflow = graph.compile()
workflow

initial_state = {'question': 'What is the capital of France?'}
final_state = workflow.invoke(initial_state)
print(final_state['answer'])