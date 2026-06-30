from langgraph.graph import StateGraph, START, END
from typing import List, Dict, TypedDict, Optional

class temperature(TypedDict):
    celcius: float
    fahrenheit: float
    weather_label: str
    suggestion: str

def temp_convert(state: temperature) -> temperature:
    celcius = state['celcius']
    fahrenheit = celcius * 1.8 + 32
    return temperature(celcius=celcius, fahrenheit=fahrenheit)

def weather_label(state: temperature) -> temperature:
    fahrenheit = state['fahrenheit']
    if fahrenheit > 80:
        state['weather_label'] = "HOT"
    elif fahrenheit > 60:
        state['weather_label'] = "MODERATE"
    else:
        state['weather_label'] = "COLD"
    return state

def suggestion(state: temperature) -> temperature:
    fahrenheit = state['fahrenheit']
    weather_label = state['weather_label']
    if weather_label == "HOT":
        state['suggestion'] = "Wear light clothing"
    elif weather_label == "MODERATE":
        state['suggestion'] = "Wear medium clothing"
    else:
        state['suggestion'] = "Wear heavy clothing"
    return state

graph = StateGraph(temperature)
graph.add_node('temp_convert', temp_convert)
graph.add_node('weather_label', weather_label)
graph.add_node('suggestion', suggestion)
graph.add_edge(START, 'temp_convert')
graph.add_edge('temp_convert', 'weather_label')
graph.add_edge('weather_label', 'suggestion')
graph.add_edge('suggestion', END)

workflow = graph.compile()
workflow

initial_state = {'celcius': 30}
final_state = workflow.invoke(initial_state)
print(final_state)

from IPython.display import Image

# Generate PNG bytes
png_data = workflow.get_graph().draw_mermaid_png()

# Save to file
with open("workflow_graph.png", "wb") as f:
    f.write(png_data)

# Display in notebook
Image(png_data)
