import os
from flask import Flask, render_template, request, jsonify
from google import genai
from google.genai import types

app = Flask(__name__)

# API key ko environment variable se read karein (GitHub ke liye safe)
API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable set nahi hai.")

client = genai.Client(api_key=API_KEY)

# college_info.txt file read karna
with open("college_info.txt", "r", encoding="utf-8") as f:
    college_data = f.read()

SYSTEM_PROMPT = f"""
You are a helpful college assistant chatbot.
Answer the user's questions ONLY using the information provided below.
If the answer is not in the provided information, politely say: "Sorry, mujhe is bare mein info nahi hai."

College Information:
{college_data}
"""

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "").strip()
    if not user_message:
        return jsonify({"response": "Please type a message."})

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT
            ),
        )
        return jsonify({"response": response.text})
    except Exception as e:
        return jsonify({"response": f"Error: {str(e)}"})

if __name__ == "__main__":
    app.run(debug=True)
