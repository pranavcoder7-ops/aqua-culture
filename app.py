from flask import Flask, render_template, request
import sqlite3
import google.generativeai as genai

app = Flask(__name__)


# ================= GEMINI CONFIGURATION =================

genai.configure(
    api_key="AQ.Ab8RN6LjIMo2p88TzMtW6m_5jxZxL0kOe5BYZLD9pfxA7_bGMA"
)


model = genai.GenerativeModel(
    "gemini-2.0-flash"
)



# ================= DATABASE =================

def create_database():

    conn = sqlite3.connect("aquasmart.db")

    cursor = conn.cursor()


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS water_quality(

        id INTEGER PRIMARY KEY AUTOINCREMENT,
        temperature REAL,
        ph REAL,
        oxygen REAL

    )
    """)


    conn.commit()
    conn.close()



create_database()



# ================= HOME =================

@app.route("/")
def home():

    return render_template("index.html")



# ================= DASHBOARD =================

@app.route("/dashboard")
def dashboard():


    conn = sqlite3.connect("aquasmart.db")

    cursor = conn.cursor()


    cursor.execute(
        "SELECT * FROM water_quality ORDER BY id DESC"
    )


    records = cursor.fetchall()


    conn.close()


    return render_template(
        "dashboard.html",
        records=records
    )



# ================= WATER QUALITY =================

@app.route("/water-quality", methods=["GET","POST"])
def water_quality():

    message = ""
    ai_result = None



    if request.method == "POST":


        temperature = float(
            request.form["temperature"]
        )


        ph = float(
            request.form["ph"]
        )


        oxygen = float(
            request.form["oxygen"]
        )



        conn = sqlite3.connect("aquasmart.db")

        cursor = conn.cursor()



        cursor.execute(
            """
            INSERT INTO water_quality
            (temperature, ph, oxygen)
            VALUES(?,?,?)
            """,
            (
                temperature,
                ph,
                oxygen
            )
        )


        conn.commit()
        conn.close()



        message = "✅ Data Saved Successfully"



        # AI Rule Based Recommendation


        if ph < 6.5:

            ai_result = "⚠ Water is Acidic. Increase pH level."


        elif ph > 8:

            ai_result = "⚠ Water is Alkaline. Reduce pH."


        elif oxygen < 5:

            ai_result = "⚠ Oxygen level is low. Use aerator."


        elif temperature > 32:

            ai_result = "⚠ Water temperature is high."


        else:

            ai_result = (
                "✅ Water Quality is Good. "
                "Fish are Healthy."
            )



    return render_template(
        "water_quality.html",
        message=message,
        ai_result=ai_result
    )



# ================= FISH HEALTH =================

@app.route("/fish-health")
def fish_health():

    return render_template(
        "fish_health.html"
    )



# ================= GEMINI AI ASSISTANT =================

@app.route(
    "/ai-assistant",
    methods=["GET","POST"]
)
def ai_assistant():


    answer = None



    if request.method == "POST":


        question = request.form.get(
            "question"
        )


        prompt = f"""

You are AquaSmart AI Assistant.

You are an expert in:
- Fish farming
- Aquaculture
- Water quality
- Fish diseases
- Feeding management


Answer user questions in simple language.

User Question:

{question}

Provide practical advice.

"""



        try:


            response = model.generate_content(
                prompt
            )


            answer = response.text



        except Exception as e:


            answer = (
                "❌ Gemini AI Error\n\n"
                + str(e)
            )



    return render_template(
        "ai_assistant.html",
        answer=answer
    )



# ================= RUN =================

if __name__ == "__main__":

    app.run(
        debug=True
    )