import os
import streamlit as st
from PIL import Image
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI


# Load and set images in the first place
header_images = Image.open('assets/banner.png')
st.image(header_images)

# Title
st.title("My Financial Planner ChatBot")

st.markdown(
    """
    Bot ini membantu kamu membuat rencana keuangan yang dipersonalisasi berdasarkan input pendapatan dan pengeluaran, 
    serta memberikan jawaban atas masalah finansial spesifikmu :)
    """
)

# Subheader
st.subheader("Data Keuangan Kamu")

# User inputs
st.markdown("##### Pendapatan Bulanan")
income = st.number_input("Pendapatan Bulanan (Rp)", min_value=0, step=100000)

st.markdown("##### Detail Pengeluaran Bulanan")
rent = st.number_input("Sewa/Kontrakan/KPR (Rp)", min_value=0, step=50000)
food = st.number_input("Makan/Groceries (Rp)", min_value=0, step=50000)
transport = st.number_input("Transportasi (Rp)", min_value=0, step=50000)
internet = st.number_input("Internet/Pulsa/HP (Rp)", min_value=0, step=50000)
entertainment = st.number_input("Hiburan (Rp)", min_value=0, step=50000)
others = st.number_input("Pengeluaran Lainnya (Listrik/Air/Orang Tua/Dll) (Rp)", min_value=0, step=50000)
saving = st.number_input("Target Tabungan Bulanan (Rp)", min_value=0, step=100000)

# Calculate total expenses
total_expenses = rent + food + transport + internet + entertainment + others

confirm_data = st.button("Simpan Data")

# Save ordered data
if confirm_data:
    st.session_state["financial_data"] = {
        "income": income,
        "expenses": {
            "Sewa": rent,
            "Makan": food,
            "Transportasi": transport,
            "Internet": internet,
            "Hiburan": entertainment,
            "Lainnya": others,
        },
        "total_expenses": total_expenses,
        "saving": saving,
    }

# Stop here if financial data not confirmed yet
if "financial_data" not in st.session_state:
    st.info("Masukkan detail keuangan terlebih dahulu.")
    st.stop()

# API KEY
if "GOOGLE_API_KEY" not in os.environ:
    google_api_key = st.text_input("Google API Key", type="password")
    start_button = st.button("Start")
    if start_button:
        os.environ["GOOGLE_API_KEY"] = google_api_key
        st.rerun()
    st.stop()

# Init LLM
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")

# System message using financial planner personality
if "messages_history" not in st.session_state:
    fin = st.session_state["financial_data"]
    exp_desc = "\n".join([f"- {k}: Rp {v}" for k, v in fin["expenses"].items()])

    st.session_state["messages_history"] = [
        SystemMessage(
            f"""
                Kamu adalah financial planner yang memberikan masukan paling realistis 
                berdasarkan data berikut:

                Pendapatan: Rp {fin['income']}

                Detail Pengeluaran:
                {exp_desc}

                Total Pengeluaran: Rp {fin['total_expenses']}
                Target Tabungan: Rp {fin['saving']}

                Jelaskan seperti ke anak kelas 2 SD, santai, lucu, dan pakai bahasa Indonesia.
            """
        )
    ]

messages_history = st.session_state["messages_history"]

# Display previous messages
for message in messages_history:
    if type(message) is SystemMessage:
        continue
    role = "User" if type(message) is HumanMessage else "AI"
    with st.chat_message(role):
        st.markdown(message.content)

# Read user chat
prompt = st.chat_input("Tanya apa aja tentang finansial kamu...")
if not prompt:
    st.stop()

with st.chat_message("User"):
    st.markdown(prompt)

messages_history.append(HumanMessage(prompt))
response = llm.invoke(messages_history)

messages_history.append(response)

with st.chat_message("AI"):
    st.markdown(response.content)