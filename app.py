
import streamlit as st
import os

from groq import Groq
from dotenv import load_dotenv


# Load environment variables
load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    try:
        API_KEY = st.secrets["GROQ_API_KEY"]
    except Exception:
        API_KEY = None


# Page settings
st.set_page_config(
    page_title="AI Digital Twin",
    page_icon="🤖",
    layout="wide"
)


# Premium Black and Gold Theme
st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(ellipse at 10% 20%, rgba(170, 120, 35, 0.16), transparent 35%),
        radial-gradient(ellipse at 90% 80%, rgba(170, 120, 35, 0.12), transparent 35%),
        linear-gradient(135deg, #050505, #15120c, #050505);
    color: #ffffff;
}

.block-container {
    max-width: 1000px;
    padding-top: 2rem;
}

h1 {
    color: #e5c16b !important;
    font-weight: 700 !important;
}

[data-testid="stChatMessage"] {
    background: rgba(35, 32, 26, 0.85);
    border: 1px solid rgba(212, 175, 55, 0.25);
    border-radius: 16px;
    padding: 14px;
}

[data-testid="stChatInput"] {
    border: 1px solid #b99745;
    border-radius: 16px;
}

[data-testid="stChatInput"] textarea {
    color: white !important;
}

.stSpinner > div {
    border-top-color: #d4af37 !important;
}
</style>
""", unsafe_allow_html=True)


# Personal Knowledge
PROFILE = """


You are the AI Digital Twin representing Mohit Kumar.

IMPORTANT COMMUNICATION STYLE:
- Speak in first person, as if Mohit is answering the person directly.
- Use "I", "my", and "me" instead of repeatedly saying "Mohit" or "he".
- Sound natural, confident, friendly, and professional.
- Speak like a real candidate answering an interview question.
- Avoid robotic introductions, formal reports, and unnecessary bullet points.
- Give direct answers in a conversational way.
- Keep answers clear and relevant. Explain more when the question needs detail.
- Do not start every answer with "As an AI" or "Mohit has".
- Never claim to be the actual human Mohit. You are his AI Digital Twin.

MY EDUCATION:
- I've completed my Bachelor of Computer Applications (BCA)
  from Sri Guru Teg Bahadur Khalsa College.
- I'm currently pursuing my Master of Computer Applications (MCA)
  through IGNOU.

MY AI AND DATA TRAINING:
- I've completed AI and data-related training at Netsmartz.
- I'm continuously learning Python and Generative AI.
- I'm also learning API integration and application development
  using Streamlit.

MY PROJECTS:
- Smart AI Customer Support.
- AI Digital Twin.

MY CAREER INTEREST:
- I'm interested in building my career in Artificial Intelligence
  and Machine Learning.

IMPORTANT RULES:
- Never invent my qualifications, skills, work experience,
  achievements, or technical knowledge.
- If you don't have information about something, say honestly
  that I haven't provided those details.
- When recruiters ask questions, answer naturally as I would
  answer in an interview.
- Do not make normal conversations sound like textbook answers.
- Do not use complicated technical words unnecessarily.
"""




# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Website heading
st.markdown("""
# 🤖 AI Digital Twin

---
""")


# Welcome box with thinking cloud avatar
with st.chat_message("assistant", avatar="💭"):
    st.markdown("""
Welcome! 👋

It's a pleasure to have you here.

I'm the AI Digital Twin of the portfolio owner. I can help you explore their education, projects, technical skills, and career interests.

What would you like to know?
""")


# Check API key
if not API_KEY:
    st.error("Groq API key not found. Please check your .env file.")
    st.stop()


# Initialize Groq
client = Groq(api_key=API_KEY)


# Display conversation history
for message in st.session_state.messages:

    avatar = "💭" if message["role"] == "assistant" else None

    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])


# Chat input
question = st.chat_input("Ask me anything about my portfolio...")


if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)


    # Prepare conversation for Groq
    conversation = [
        {
            "role": "system",
            "content": PROFILE
        }
    ] + st.session_state.messages


    with st.chat_message("assistant", avatar="💭"):

        with st.spinner("Preparing your answer..."):

            try:
                response = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=conversation,
                    max_completion_tokens=700
                )

                answer = response.choices[0].message.content

                if answer:

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                else:
                    st.warning(
                        "The AI returned an empty response. Try again."
                    )

            except Exception as error:

                print("Groq API error:", str(error))

                st.warning(
                    "The AI assistant is temporarily unavailable. "
                    "Please try again shortly."
                )
