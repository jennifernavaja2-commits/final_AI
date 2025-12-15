import streamlit as st
import snowflake.connector
import pandas as pd

# ------------------------------
# Snowflake connection
# ------------------------------
def create_connection():
    return snowflake.connector.connect(
        user="YOUR_USER",
        password="YOUR_PASSWORD",
        account="YOUR_ACCOUNT",
        warehouse="YOUR_WAREHOUSE",
        database="CHATBOT_DB",
        schema="CHATBOT_SCHEMA"
    )

# Safe query function
def run_sql(query):
    try:
        conn = create_connection()
        cur = conn.cursor()
        cur.execute(query)
        columns = [desc[0] for desc in cur.description]
        data = cur.fetchall()
        cur.close()
        conn.close()
        return pd.DataFrame(data, columns=columns)
    except Exception as e:
        return pd.DataFrame([str(e)], columns=["Error"])

# ------------------------------
# Column mapping for natural questions
# ------------------------------
COLUMN_MAP = {
    "gender": "Gender",
    "age": "Age",
    "city": "City",
    "profession": "Profession",
    "academic pressure": "Academic_Pressure",
    "work pressure": "Work_Pressure",
    "cgpa": "CGPA",
    "study satisfaction": "Study_Satisfaction",
    "job satisfaction": "Job_Satisfaction",
    "sleep duration": "Sleep_Duration",
    "dietary habits": "Dietary_Habits",
    "degree": "Degree",
    "suicidal thoughts": "Suicidal_Thoughts",
    "have you ever had suicidal thoughts": "Suicidal_Thoughts",
    "work/study hours": "Work_Study_Hours",
    "work study hours": "Work_Study_Hours",
    "financial stress": "Financial_Stress",
    "family history of mental illness": "Family_History_Mental_Illness",
    "depression": "Depression"
}

# ------------------------------
# Generate SQL from user input
# ------------------------------
def generate_sql(user_input):
    user_input = user_input.lower()

    # General questions
    if "column" in user_input:
        return "SHOW COLUMNS IN STUDENT_DEPRESSION;"
    if "row" in user_input or "entries" in user_input:
        return "SELECT COUNT(*) AS total_rows FROM STUDENT_DEPRESSION;"
    if "sample" in user_input:
        return "SELECT * FROM STUDENT_DEPRESSION LIMIT 5;"

    # Column-specific questions
    for phrase, col in COLUMN_MAP.items():
        if phrase in user_input:

            # Unique values
            if "unique" in user_input:
                return f"SELECT DISTINCT {col} FROM STUDENT_DEPRESSION;"

            # Average / numeric
            if "average" in user_input or "mean" in user_input:
                return f"SELECT AVG(TRY_TO_NUMERIC({col})) AS average_value FROM STUDENT_DEPRESSION;"

            # Count / how many
            if "how many" in user_input or "count" in user_input:
                return f"SELECT {col}, COUNT(*) AS total FROM STUDENT_DEPRESSION GROUP BY {col};"

            # Distribution
            if "distribution" in user_input:
                return f"SELECT {col}, COUNT(*) AS total FROM STUDENT_DEPRESSION GROUP BY {col};"

            # Default: show column values
            return f"SELECT {col} FROM STUDENT_DEPRESSION;"

    return None

# ------------------------------
# Streamlit UI
# ------------------------------
st.set_page_config(page_title="Student Depression Chatbot", layout="centered")
st.title("🧠 Student Depression Dataset Chatbot")
st.write("Ask questions about your dataset. Only dataset-related questions are supported.")

user_input = st.text_input("Enter your question:")

if st.button("Ask"):
    if not user_input.strip():
        st.warning("Please enter a question.")
    else:
        sql = generate_sql(user_input)

        if sql is None:
            st.error("❌ I cannot answer that. Please ask dataset-related questions only.")
        else:
            df = run_sql(sql)
            st.success("✔ Query executed:")
            st.code(sql)
            st.dataframe(df)
