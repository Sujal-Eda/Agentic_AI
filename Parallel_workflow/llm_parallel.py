from langgraph.graph import StateGraph, START, END
from typing import List, TypedDict, Annotated
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os
from pydantic import BaseModel, Field
import operator

load_dotenv()
VLLM_MODEL = os.getenv("VLLM_MODEL", "")
VLLM_URL = os.getenv("VLLM_URL", "")

llm = ChatOpenAI(
    base_url=f"{VLLM_URL}/v1",
    api_key="token-abc123",  # vLLM accepts any non-empty string
    model=VLLM_MODEL,
)

class LLMState(BaseModel):
    feedback: str = Field(description="The feedback for the essay")
    score: int = Field(description="The score for the essay, should be between 0 and 10", ge=0, le=10)
 
model = llm
structured_model = model.with_structured_output(LLMState)

class essay(TypedDict):
    essay: str
    language_feedback: str
    analysis_feedback: str
    clarity_feedback: str
    overall_summary: str
    individual_score: Annotated[List[int], operator.add]
    average_score: int

def language_feedback(state: essay) :
    prompt = f'Please provide feedback on the language of the essay {state["essay"]}'
    output = structured_model.invoke(prompt)
    return {
        'language_feedback': output.feedback,
        'individual_score': [output.score]
    }

def analysis_feedback(state: essay) :
    prompt = f'Please provide feedback on the analysis of the essay {state["essay"]}'
    output = structured_model.invoke(prompt)
    return {
        'analysis_feedback': output.feedback,
        'individual_score': [output.score]
    }

def clarity_feedback(state: essay):
    prompt = f'Evaluate the clarity quality of the following essay and provide a feedback and assign a score out of 10 \n {state["essay"]}'
    output = structured_model.invoke(prompt)
    return {
        'clarity_feedback': output.feedback,
        'individual_score': [output.score]
    }

def overall_summary(state: essay) :
    prompt = f'Please provide an overall summary of the essay {state["essay"]}'
    output = model.invoke(prompt).content
    average_score = int(sum(state['individual_score']) / len(state['individual_score']))
    return {
        'overall_summary': output,
        'average_score': average_score
    }


graph = StateGraph(essay)
graph.add_node('language_feedback', language_feedback)
graph.add_node('analysis_feedback', analysis_feedback)
graph.add_node('clarity_feedback', clarity_feedback)
graph.add_node('overall_summary', overall_summary)
graph.add_edge(START, 'language_feedback')
graph.add_edge(START, 'analysis_feedback')
graph.add_edge(START, 'clarity_feedback')
graph.add_edge('language_feedback', 'overall_summary')
graph.add_edge('analysis_feedback', 'overall_summary')
graph.add_edge('clarity_feedback', 'overall_summary')
graph.add_edge('overall_summary', END)

workflow = graph.compile()
workflow


essay1 = """Artificial Intelligence (AI) is the branch of computer science dedicated to creating systems capable of performing tasks that typically require human intelligence, such as learning, reasoning, and problem-solving.  Currently, AI is deeply integrated into daily life through applications like voice assistants, recommendation algorithms, and medical diagnostics, significantly boosting efficiency and accuracy across industries. 

The impact of AI is characterized by a balance of transformative benefits and significant challenges. Key advantages include the automation of repetitive tasks, faster data processing, and improved healthcare outcomes through predictive analytics.  However, these advancements raise critical concerns regarding job displacement, data privacy, and algorithmic bias, necessitating responsible development and ethical regulation to mitigate risks.

Looking forward, AI is poised to drive further innovation in areas like personalized medicine and advanced automation, while also prompting debates about the future of human cognition and work.  While some speculate about the emergence of "superintelligent" systems, most experts emphasize that AI should serve as a collaborative tool that augments human capabilities rather than replacing the unique creativity, empathy, and ethical judgment inherent to human experience. """


initial_state = {'essay': essay1}
final_state = workflow.invoke(initial_state)
print(final_state)