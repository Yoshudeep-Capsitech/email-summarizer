from flask import Flask, request, render_template
import os
from summarize_email import extract_email_text, summarize_with_llama
import pytesseract
import cv2
from llm_utils import llm, prompt_template
import logging


app = Flask(__name__)

# Path to Tesseract executable (update if needed, e.g., for Windows)
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'  # Adjust for your system

app.config['UPLOAD_FOLDER'] = 'uploads'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

@app.after_request
def log_request_info(response):
    # This function will run after each request.
    # It gets the client's IP, considering proxies like the one kubectl uses.
    ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
    
    # Log the details to the console.
    app.logger.info(
        'Visitor IP: %s | Request: %s %s | Status: %s',
        ip_address,
        request.method,
        request.path,
        response.status
    )
    return response
# --- END OF LOGGING CODE ---

app.config['UPLOAD_FOLDER'] = 'uploads'
# ... the rest of your file continues here


@app.route("/", methods=["GET", "POST"])
def home():
    summary = ""
    if request.method == "POST":
        input_text = request.form.get("text_input")

        # Text input
        if input_text:
            summary = summarize_with_llama(input_text)

        # File upload (text or email file)
        elif 'file_input' in request.files:
            file = request.files['file_input']
            if file:
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
                file.save(file_path)

                if file.filename.endswith((".txt", ".eml")):
                    email_text = extract_email_text(file_path)
                    summary = summarize_with_llama(email_text)

                elif file.filename.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                    # OCR Image using PyTesseract
                    img = cv2.imread(file_path)
                    extracted_text = pytesseract.image_to_string(img, lang='eng')
                    summary = summarize_with_llama(extracted_text)

    return render_template("index.html", summary=summary)


@app.route("/next", methods=["GET", "POST"])
def next():
    summary = ""
    if request.method == "POST":
        input_text = request.form.get("text_input")

        # Text input
        if input_text:
            prompt = prompt_template.format(text=input_text)
            summary = llm.invoke(prompt)
        elif 'file_input' in request.files:
            file = request.files['file_input']
            if file:
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
                file.save(file_path)

                if file.filename.endswith((".txt", ".eml")):
                    email_text = extract_email_text(file_path)
                    prompt = prompt_template.format(text=email_text)
                    summary = llm.invoke(prompt)

                elif file.filename.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                    # OCR Image using PyTesseract
                    img = cv2.imread(file_path)
                    extracted_text = pytesseract.image_to_string(img, lang='eng')
                    prompt = prompt_template.format(text=extracted_text)
                    summary = llm.invoke(prompt)

    return render_template("index.html", summary=summary)


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)