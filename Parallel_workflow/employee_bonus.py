from langgraph.graph import StateGraph, START, END
from typing import List, Dict, TypedDict, Optional

class employee(TypedDict):
    employee_name: str
    monthly_salary: int
    working_hours: int
    projects: int

    yearly_salary: int
    bonus: int
    project_status: str
    summary: str

def yearly_salary(state: employee) -> employee:
    yearly_salary = state['monthly_salary'] * 12
    return {'yearly_salary': yearly_salary}

def bonus(state: employee) -> employee:
    bonus = state['monthly_salary'] * 0.2
    return {'bonus': bonus}

def project_status(state: employee) -> employee:
    if state['projects'] >= 5:
        status = 'Excellent'
    else:
        status = 'Average'
    return {'project_status': status}

def summary(state: employee) -> employee:
    summary = f"Employee {state['employee_name']} has a yearly salary of {state['yearly_salary']} and a bonus of {state['bonus']}. Project status is {state['project_status']}."
    return {'summary': summary}

graph = StateGraph(employee)
graph.add_node('yearly_salary', yearly_salary)
graph.add_node('bonus', bonus)
graph.add_node('project_status', project_status)
graph.add_node('summary', summary)
graph.add_edge(START, 'yearly_salary')
graph.add_edge(START, 'bonus')
graph.add_edge(START, 'project_status')
graph.add_edge('yearly_salary', 'summary')
graph.add_edge('bonus', 'summary')
graph.add_edge('project_status', 'summary')
graph.add_edge('summary', END)

workflow = graph.compile()

initial_state = {'employee_name': 'John Doe', 'monthly_salary': 55000, 'working_hours': 160, 'projects': 7}
final_state = workflow.invoke(initial_state)
print(final_state['summary']) # Employee John Doe has a yearly salary of 720000 and a bonus of 108000. Project status is Excellent.final_state


from IPython.display import Image

# Generate PNG bytes
png_data = workflow.get_graph().draw_mermaid_png()

# Save to file
with open("workflow_graph.png", "wb") as f:
    f.write(png_data)

# Display in notebook
Image(png_data)
