from langchain_core.messages import HumanMessage
from simple_chatbot import workflow

config = {"configurable": {"thread_id": "1"}}

if __name__ == "__main__":
    print("Chatbot ready. Type 'exit' to quit.")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ("exit", "quit"):
            break

        result = workflow.invoke(
            {"message": [HumanMessage(content=user_input)]},
            config=config,
        )
        print("AI:", result["message"][-1].content)
