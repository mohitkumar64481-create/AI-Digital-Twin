
import streamlit as st
import os
import smtplib
import uuid

from groq import Groq
from dotenv import load_dotenv
from email.message import EmailMessage
from supabase import create_client


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Digital Twin",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed"
)


# --------------------------------------------------
# ENVIRONMENT VARIABLES AND API KEY
# --------------------------------------------------

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    try:
        API_KEY = st.secrets["GROQ_API_KEY"]
    except Exception:
        API_KEY = None


# --------------------------------------------------
# SUPABASE CONNECTION
# --------------------------------------------------

SUPABASE_URL = str(
    st.secrets.get("SUPABASE_URL", "")
).strip()

SUPABASE_KEY = str(
    st.secrets.get("SUPABASE_KEY", "")
).strip()

supabase = None

if SUPABASE_URL and SUPABASE_KEY:
    try:
        supabase = create_client(
            SUPABASE_URL,
            SUPABASE_KEY
        )
        print("Supabase client initialized successfully.")

    except Exception as error:
        print("Supabase connection error:", str(error))

else:
    print("Supabase URL or key is missing.")


# --------------------------------------------------
# EMAIL NOTIFICATION FUNCTION
# --------------------------------------------------

def send_visit_email(visitor_id):

    try:
        email_address = st.secrets["EMAIL_ADDRESS"]
        email_password = st.secrets["EMAIL_APP_PASSWORD"]

        visitor_code = "VIS-" + visitor_id[:8].upper()

        message = EmailMessage()

        message["Subject"] = (
            "New visitor on your AI Digital Twin"
        )

        message["From"] = email_address
        message["To"] = email_address

        message.set_content(f"""
Someone has visited your AI Digital Twin!

Visitor Code: {visitor_code}

Open your Admin Dashboard to view visitor activity.
""")

        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465
        ) as smtp:

            smtp.login(
                email_address,
                email_password
            )

            smtp.send_message(message)

        print("Visitor email notification sent.")

    except Exception as error:
        print("Email notification error:", str(error))


# --------------------------------------------------
# PREMIUM BLACK AND GOLD THEME
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(
            ellipse at 10% 20%,
            rgba(170, 120, 35, 0.16),
            transparent 35%
        ),
        radial-gradient(
            ellipse at 90% 80%,
            rgba(170, 120, 35, 0.12),
            transparent 35%
        ),
        linear-gradient(
            135deg,
            #050505,
            #15120c,
            #050505
        );

    color: #ffffff;
}

.block-container {
    max-width: 1000px;
    padding-top: 1.5rem;
    padding-left: 1rem;
    padding-right: 1rem;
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

/* Mobile responsiveness */

@media (max-width: 600px) {

    .block-container {
        padding: 1rem 0.75rem 2rem 0.75rem;
    }

    h1 {
        font-size: 1.7rem !important;
    }

    [data-testid="stChatMessage"] {
        padding: 10px;
        border-radius: 12px;
    }

    [data-testid="stChatInput"] {
        width: 100%;
    }

}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# PRIVATE ADMIN DASHBOARD
# --------------------------------------------------

st.sidebar.markdown("### 🔐 Admin Access")

page = st.sidebar.radio(
    "Choose section",
    [
        "AI Digital Twin",
        "Admin Dashboard"
    ]
)


if page == "Admin Dashboard":

    st.title("🔐 Private Admin Dashboard")

    admin_password = ""

    try:
        admin_password = st.secrets["ADMIN_PASSWORD"]

    except Exception:
        pass

    if not admin_password:

        st.error(
            "Admin password is not configured."
        )

        st.stop()

    entered_password = st.text_input(
        "Enter admin password",
        type="password"
    )

    if st.button("Login"):

        if entered_password == admin_password:

            st.session_state.admin_authenticated = True

        else:

            st.session_state.admin_authenticated = False

            st.error("Incorrect password.")

    if st.session_state.get(
        "admin_authenticated",
        False
    ):

        st.success("Admin access granted.")

        if supabase:

            try:

                sessions = (
                    supabase.table("visitor_sessions")
                    .select("*")
                    .order("created_at", desc=True)
                    .execute()
                    .data
                )

                logs = (
                    supabase.table("chat_logs")
                    .select("*")
                    .order("created_at", desc=True)
                    .execute()
                    .data
                )

                st.metric(
                    "Visitor Sessions",
                    len(sessions)
                )

                st.subheader("Recruiter Conversations")

                st.dataframe(
                    logs,
                    use_container_width=True
                )

                st.subheader("Visitor History")

                st.dataframe(
                    sessions,
                    use_container_width=True
                )

            except Exception as error:

                st.error(
                    "Could not load dashboard data."
                )

                print(
                    "Dashboard error:",
                    str(error)
                )

        else:

            st.error("Supabase is not connected.")

    # Stop the normal chatbot from appearing in the admin section.
    st.stop()


# --------------------------------------------------
# PERSONAL KNOWLEDGE / AI PROFILE
# --------------------------------------------------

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

- AI Digital Twin.
- StudyPilot AI (In progress).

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


# --------------------------------------------------
# INITIALIZE CHAT HISTORY
# --------------------------------------------------

if "messages" not in st.session_state:

    st.session_state.messages = []


# --------------------------------------------------
# VISITOR SESSION IDENTIFICATION
# --------------------------------------------------

if "visitor_id" not in st.session_state:

    st.session_state.visitor_id = str(
        uuid.uuid4()
    )


if "visitor_code" not in st.session_state:

    st.session_state.visitor_code = (
        "VIS-" +
        st.session_state.visitor_id[:8].upper()
    )


if "intro_done" not in st.session_state:

    st.session_state.intro_done = False


# --------------------------------------------------
# WEBSITE HEADING
# --------------------------------------------------

st.markdown("""
# 🤖 AI Digital Twin

---
""")


# --------------------------------------------------
# WELCOME MESSAGE
# --------------------------------------------------

with st.chat_message(
    "assistant",
    avatar="💭"
):

    st.markdown("""
Welcome! 👋

It's a pleasure to have you here.

I'm the AI Digital Twin of the portfolio owner. I can help you explore their education, projects, technical skills, and career interests.

What would you like to know?
""")


# --------------------------------------------------
# COMPACT VISITOR INTRODUCTION FORM
# --------------------------------------------------

if not st.session_state.intro_done:

    with st.container(border=True):

        st.markdown(
            "**Quick Introduction** · Optional"
        )

        with st.form("visitor_intro_form"):

            visitor_name = st.text_input("Name")

            visitor_email = st.text_input("Email")

            visitor_company = st.text_input("Company")

            visitor_linkedin = st.text_input(
                "LinkedIn (optional)"
            )

            submit_col, skip_col = st.columns(
                [1, 1]
            )

            with submit_col:

                submitted = st.form_submit_button(
                    "Submit",
                    use_container_width=True
                )

            with skip_col:

                skipped = st.form_submit_button(
                    "Skip",
                    use_container_width=True
                )

            if submitted or skipped:

                if supabase:

                    try:

                        supabase.table(
                            "visitor_sessions"
                        ).insert({

                            "visitor_id":
                                st.session_state.visitor_id,

                            "visitor_code":
                                st.session_state.visitor_code,

                            "visitor_name":
                                visitor_name.strip()
                                if submitted else None,

                            "company":
                                visitor_company.strip()
                                if submitted else None,

                            "email":
                                visitor_email.strip()
                                if submitted else None,

                            "linkedin":
                                visitor_linkedin.strip()
                                if submitted else None

                        }).execute()

                    except Exception as error:

                        print(
                            "Visitor details error:",
                            str(error)
                        )

                st.session_state.intro_done = True

                send_visit_email(
                    st.session_state.visitor_id
                )

                st.rerun()


# --------------------------------------------------
# CHECK GROQ API KEY
# --------------------------------------------------

if not API_KEY:

    st.error(
        "Groq API key not found. Please check your .env file."
    )

    st.stop()


# --------------------------------------------------
# INITIALIZE GROQ CLIENT
# --------------------------------------------------

client = Groq(
    api_key=API_KEY
)


# --------------------------------------------------
# DISPLAY CONVERSATION HISTORY
# --------------------------------------------------

for message in st.session_state.messages:

    avatar = (
        "💭"
        if message["role"] == "assistant"
        else None
    )

    with st.chat_message(
        message["role"],
        avatar=avatar
    ):

        st.markdown(
            message["content"]
        )


# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

question = st.chat_input(
    "Ask me anything about my portfolio..."
)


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


    with st.chat_message(
        "assistant",
        avatar="💭"
    ):

        with st.spinner(
            "Preparing your answer..."
        ):

            try:

                response = client.chat.completions.create(

                    model="openai/gpt-oss-120b",

                    messages=conversation,

                    max_completion_tokens=700

                )

                answer = (
                    response.choices[0].message.content
                )

                if answer:

                    st.markdown(answer)

                    st.session_state.messages.append({

                        "role": "assistant",
                        "content": answer

                    })

                    # Save conversation in Supabase

                    if supabase:

                        try:

                            supabase.table(
                                "chat_logs"
                            ).insert({

                                "visitor_id":
                                    st.session_state.visitor_id,

                                "question": question,

                                "answer": answer

                            }).execute()

                        except Exception as error:

                            print(
                                "Chat logging error:",
                                str(error)
                            )

                else:

                    st.warning(
                        "The AI returned an empty response. Try again."
                    )

            except Exception as error:

                print(
                    "Groq API error:",
                    str(error)
                )

                st.warning(
                    "The AI assistant is temporarily unavailable. "
                    "Please try again shortly."
                )
