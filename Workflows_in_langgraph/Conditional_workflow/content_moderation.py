from langgraph.graph import StateGraph, START, END
from typing import List, Dict, TypedDict, Optional, Literal

class content(TypedDict):
    post_content: str
    user_reputation: str

    formatted_post: str
    content_flag: str
    result: str

def format_post(state:content) -> content:
    formatted = f"User ({state['user_reputation']}) says: {state['post_content']}"
    return {'formatted_post': formatted}

def analyze_content(state:content) -> content:
    content = state['formatted_post'].lower()
    if 'spam' in content or 'buy' in content or 'sell' in content:
        flag = "REJECT"
    elif state['user_reputation'] == "new_user":
        flag = "REVIEW"
    else:
        flag = "Approved"
    return {'content_flag': flag}

def approve_post(state:content) -> content:
    result = "Post is approved and will be published"
    return {'result': result}

def review_post(state:content) -> content:
    result = "Post is under review need human intervention"
    return {'result': result}

def reject_post(state:content) -> content:
    result = "Post is rejected due to policy violation"
    return {'result': result}

def check_condition(state:content) -> Literal['approve_post', 'review_post', 'reject_post']:
    if state['content_flag'] == 'Approved':
        return 'approve_post'
    elif state['content_flag'] == 'REVIEW':
        return 'review_post'
    else:
        return 'reject_post'


graph = StateGraph(content)
graph.add_node('format_post', format_post)
graph.add_node('analyze_content', analyze_content)
graph.add_node('approve_post', approve_post)
graph.add_node('review_post', review_post)
graph.add_node('reject_post', reject_post)
graph.add_edge(START, 'format_post')
graph.add_edge('format_post', 'analyze_content')
graph.add_conditional_edges('analyze_content', check_condition)
graph.add_edge('approve_post', END)
graph.add_edge('review_post', END)
graph.add_edge('reject_post', END)

workflow = graph.compile()
workflow

initial_state = {'post_content': " this amazing new product!", 'user_reputation': "new_user"}
final_state = workflow.invoke(initial_state)
print(final_state)

from IPython.display import Image

# Generate PNG bytes
png_data = workflow.get_graph().draw_mermaid_png()

# Save to file
with open("workflow_graph.png", "wb") as f:
    f.write(png_data)
