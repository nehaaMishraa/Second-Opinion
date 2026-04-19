import os
import markdown2
import google.generativeai as genai
import fitz  # PyMuPDF
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

def extract_text_from_pdf(file_path):
    try:
        doc = fitz.open(file_path)
        text = ""
        for page in doc:
            text += page.get_text()
        return text
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""

def get_ai_second_opinion(past_history, current_rec, preferences="None specified", pdf_text=""):
    model = genai.GenerativeModel('gemini-2.5-flash')
    pdf_context = f"\n\n--- EXTRACTED MEDICAL PDF REPORT ---\n{pdf_text}\n-----------------------------------" if pdf_text else ""
    
    prompt = f"""
    ROLE: Senior Medical Strategy AI (2026 Edition)
    CONTEXT:
    - Historical Rejection/Diagnosis (2016): {past_history}
    - Modern Recommendation (2026): {current_rec}
    - Patient Preferences / Concerns: {preferences}{pdf_context}
    TASK:
    1. Compare historical surgical risks with 2026 medical technology based on the provided context and medical report.
    2. ADVERSARIAL REVIEW: List 3 specific technical risks of the current recommendation.
    3. ALTERNATIVE OPTIONS: Provide 3 to 4 viable alternative treatments (e.g., non-invasive, medication, physical therapy) tailored to the patient's preferences. Include Pros and Cons for each.
    4. SUMMARY: Provide a brief "Then vs Now" comparison.
    5. QUESTIONS FOR DOCTOR: Give the patient 3 highly specific, tough questions to ask their doctor based on the findings.
    Format the response in clean Markdown.
    """
    try:
        response = model.generate_content(prompt)
        return markdown2.markdown(response.text, extras=["tables", "fenced-code-blocks", "break-on-newline"])
    except Exception as e:
        return f"<p>AI Analysis Error: {str(e)}</p>"

# NEW: Function to handle follow-up chats
def get_followup_response(case, chat_history_objects, new_question):
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    # 1. Build the chat history string so the AI remembers context
    history_text = ""
    for msg in chat_history_objects:
        role_name = "PATIENT" if msg.role == 'user' else "AI DOCTOR"
        history_text += f"{role_name}: {msg.content}\n\n"
        
    # 2. Formulate the conversational prompt
    prompt = f"""
    ROLE: Senior Medical Strategy AI
    
    ORIGINAL CASE CONTEXT:
    - History: {case.past_history}
    - Current Recommendation: {case.current_recommendation}
    
    PREVIOUS CHAT HISTORY:
    {history_text}
    
    PATIENT'S NEW QUESTION:
    {new_question}
    
    TASK: Answer the patient's follow-up question objectively and empathetically based on the context above.
    Keep the tone professional. Format using Markdown. Do not repeat the original report.
    """
    
    try:
        response = model.generate_content(prompt)
        return markdown2.markdown(response.text, extras=["tables", "break-on-newline"])
    except Exception as e:
        return f"<p>Error generating follow-up: {str(e)}</p>"