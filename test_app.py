import streamlit as st

st.title("✅ Streamlit Test")
st.write("Wenn du das siehst, funktioniert Streamlit korrekt!")
st.button("Test Button")

from chatbot.llm_connector import ask_groq

def run_chatbot():
    print("Battery Test Chatbot gestartet. 'exit' zum Beenden.")
    while True:
        user_input = input("Du: ")
        if user_input.lower() in ["exit", "quit"]:
            break
        answer = ask_groq(user_input)
        print(f"Bot: {answer}\n")

if __name__ == "__main__":
    run_chatbot()
