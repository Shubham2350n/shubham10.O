import os
from flask import Flask, request, jsonify, render_template
from openai import OpenAI

# --- 1. INITIALIZATION ---
app = Flask(__name__)

API_KEY = os.environ.get("OPENROUTER_API_KEY")

if not API_KEY:
    print("WARNING: API Key is not set.")
    client = None
else:
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=API_KEY
    )
    print("OpenRouter client initialized successfully.")

# --- 2. KNOWLEDGE BASE ---
ADMISSIONS_INFO = """
### Admissions at CU
To get admitted, you'll need to take the **CUCET entrance test**. Apply online, get your score, and then participate in online counseling to choose your course.
"""
LIBRARY_INFO = """
### The Library
The main **Central Library is in Block D6**. It's open from 8 AM to 8 PM on weekdays and has over 140,000 books.
"""
HOSTEL_INFO = """
### Complete Hostel Information
Here is a comprehensive guide to hostel life at CU:

#### Girls' Hostels
*   **Hostels:** Tagore, Sukhna, Shivalik, and Govind hostels are available.
*   **Facilities:** Tagore Hostel has a tuck shop with printing facilities.
*   **Rules:** The main gate for girls' hostels closes at 8:00 PM (11:00 PM during events). Attendance in Tagore is 8:00-8:15 PM; in Shivalik, it's 8:00-8:30 PM.

#### Boys' Hostels & Facilities
*   **Hostels:** Major hostels include Nek Chand (NC) and Zakir.
*   **Shops:** NC 3 has a grocery shop; NC 4 has a stationery shop.
*   **Laundry:** Available in NC 6 for ₹70 per kg (5 kg minimum).

#### Important Rules (All Hostels)
*   **Boys' Attendance:** Taken from 7:30 PM to 8:30 PM. Being late can result in a call to your parents.
*   **Out-Pass System:** You must generate a day pass or night pass from your warden's office to leave campus.

#### Mess Timings
*   **Weekdays:** Breakfast (7:30-9:00), Lunch (12:00-1:45), Snacks (4:30-5:15), Dinner (7:30-9:00).
*   **Weekends:** Breakfast (8:00-9:30), Lunch (12:30-2:00), Snacks (4:30-5:15), Dinner (7:30-9:00).
"""
PLACEMENTS_INFO = """
### Placements at CU
CU has a strong placement record, with companies like Microsoft, Google, and Amazon recruiting from campus.
"""
DSW_INFO = """
### Department of Student Welfare (DSW)
For any official information, you can contact the DSW.
*   **Location:** Block C-4, near the Student Plaza.
*   **Contact:** General helpline: 0172-350-1200.
*   **Hours:** Open from 9 AM to 5 PM on weekdays.
"""
CREATOR_INFO = "I was created by Shubham, Aditya, Suhani, and Ruhani, with the great contribution of Shubham."

# --- 3. THE GENERAL AI FUNCTION ---
def ask_general_ai(user_query):
    if not client:
        return "Chatbot is not configured. The API key is missing."
    try:
        response = client.chat.completions.create(
            model="mistralai/mistral-7b-instruct:free",
            messages=[
                {"role": "system", "content": "You are a friendly, helpful assistant."},
                {"role": "user", "content": user_query}
            ],
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"An error occurred with the OpenRouter API: {e}")
        return "I'm having a bit of trouble connecting to my knowledge circuits right now. Please try again."

# --- 4. THE HYBRID BRAIN: API AND FRONTEND ---
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"response": "Please enter a message."})

    user_message_lower = user_message.lower()
    
    # Define all keywords
    creator_keywords = ["who made you", "creator", "developer", "who created you"]
    admissions_keywords = ["admission", "apply", "cucet", "get into cu"]
    library_keywords = ["library", "books"]
    hostel_keywords = ["hostel", "mess", "laundry", "accommodation", "tagore", "shivalik", "sukhna", "govind", "gate time", "nc", "nek chand", "zakir", "attendance", "out pass"]
    placements_keywords = ["placement", "jobs", "career", "salary"]
    dsw_keywords = ["dsw", "student welfare", "official contact"]
    
    response = ""
    # Check for specific campus-related keywords first
    if any(keyword in user_message_lower for keyword in creator_keywords):
        response = CREATOR_INFO
    elif any(keyword in user_message_lower for keyword in admissions_keywords):
        response = ADMISSIONS_INFO
    elif any(keyword in user_message_lower for keyword in library_keywords):
        response = LIBRARY_INFO
    elif any(keyword in user_message_lower for keyword in hostel_keywords):
        response = HOSTEL_INFO
    elif any(keyword in user_message_lower for keyword in placements_keywords):
        response = PLACEMENTS_INFO
    elif any(keyword in user_message_lower for keyword in dsw_keywords):
        response = DSW_INFO
    else:
        # If no specific keywords match, use the general AI
        response = ask_general_ai(user_message)
        
    return jsonify({"response": response})

if __name__ == '__main__':
    app.run(debug=True)
