from langgraph.graph import StateGraph, START, END
from typing import List, TypedDict, Annotated, Optional, Literal
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.message import add_messages

load_dotenv()

vllm_model = os.getenv("VLLM_MODEL", "")
vllm_url = os.getenv("VLLM_URL", "")

llm = ChatOpenAI(
    base_url=f"{vllm_url}/v1",
    api_key="token-abc123",  # vLLM accepts any non-empty string
    model=vllm_model,
)

class chat_state(TypedDict):
    message: Annotated[List[BaseMessage], add_messages]


def chat_node(state: chat_state):
    messages = state['message']
    response = llm.invoke(messages)
    return {'message': [response]}


checkpoint = MemorySaver()
graph = StateGraph(chat_state)
graph.add_node('chat_node', chat_node)
graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)

workflow = graph.compile(checkpointer=checkpoint)