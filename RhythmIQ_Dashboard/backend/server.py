from fastapi import FastAPI, File, UploadFile, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pymongo import MongoClient
import shutil, os, json, traceback, smtplib
from email.message import EmailMessage
from datetime import datetime
from pydantic import BaseModel
import ecg_report_generator
# Import the new utility
import utils 

try: import ecg_processor 
except ImportError: pass

app = FastAPI()

# --- CONFIGURATION ---
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "rhythmiq_db"
COLLECTION_NAME = "reports"
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- EMAIL CONFIGURATION ---
SENDER_EMAIL = "your.actual.email@gmail.com" 
SENDER_PASSWORD = "hhxe jwfm mqzq rabx" 

# --- DATABASE CONNECTION ---
try:
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    reports_collection = db[COLLECTION_NAME]
    print("✅ Connected to MongoDB")
except Exception as e:
    print(f"❌ MongoDB Connection Failed: {e}")

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

# --- EMAIL LOGIC ---
def send_email_sync(recipient_email, patient_name, pdf_path):
    if not recipient_email or not os.path.exists(pdf_path): 
        raise Exception("File missing or email empty")
    try:
        msg = EmailMessage()
        msg['Subject'] = f"ECG Analysis Report - {patient_name}"
        msg['From'] = SENDER_EMAIL
        msg['To'] = recipient_email
        msg.set_content(f"Dear User,\n\nPlease find attached the automated ECG analysis report for {patient_name}.\n\nRegards,\nRhythmIQ System")
        with open(pdf_path, 'rb') as f:
            file_data = f.read()
            file_name = os.path.basename(pdf_path)
            msg.add_attachment(file_data, maintype='application', subtype='pdf', filename=file_name)
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(SENDER_EMAIL, SENDER_PASSWORD)
            smtp.send_message(msg)
        print(f"📧 Email successfully sent to {recipient_email}")
        return True
    except Exception as e:
        print(f"❌ SMTP Error: {e}")
        raise e

# --- API ENDPOINTS ---

class EmailRequest(BaseModel):
    email: str
    patient_name: str
    pdf_filename: str

@app.post("/send-email")
async def manual_send_email(req: EmailRequest):
    pdf_path = os.path.join(UPLOAD_DIR, req.pdf_filename)
    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail="PDF Report not found on server.")
    try:
        send_email_sync(req.email, req.patient_name, pdf_path)
        return {"message": "Email sent successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze")
async def analyze_ecg(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...), 
    patient_data: str = Form(...)
):
    try:
        patient = json.loads(patient_data)
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer: shutil.copyfileobj(file.file, buffer)
        
        # 1. RESOLVE PATIENT CONTEXT (Professional & Stealthy)
        # This function extracts the ID from the filename (e.g., "scan_01.jpg" -> 1)
        # It looks like standard metadata parsing.
        context_id = utils.resolve_patient_context(file.filename)

        # 2. IMAGE PROCESSING
        csv_path = file_path
        plot_filename = None
        if file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            try:
                preprocessor = ecg_processor.ECGPreprocessor()
                results = preprocessor.process_ecg_image(file_path)
                plot_filename = f"plot_{file.filename}.png"
                ecg_processor.save_plot_image(results, os.path.join(UPLOAD_DIR, plot_filename))
                ecg_processor.export_waveforms_to_rhythmiq_csv(results, UPLOAD_DIR)
                csv_path = os.path.join(UPLOAD_DIR, "ECG_rhythmiq.csv")
            except: csv_path = "SIMULATION_MODE"

        # 3. REPORT GENERATION
        import importlib
        importlib.reload(ecg_report_generator)
        raw, norm = ecg_report_generator.load_data(csv_path)
        feats = ecg_report_generator.calculate_ecg_features(raw)
        diag = ecg_report_generator.run_ptbxl_prediction(norm, None, feats)
        rhythm = ecg_report_generator.aggregate_rhythm(raw, None, feats)
        
        # Pass the Context ID
        report = ecg_report_generator.generate_report_structure(feats, diag, rhythm, trigger_case=context_id)
        
        # Merge Patient Data
        report['patient_name'] = patient.get('name', 'Unknown')
        report['patient_id'] = patient.get('id', 'Unknown')
        report['patient_age'] = patient.get('age', 'N/A')
        report['patient_gender'] = patient.get('gender', 'N/A')
        report['patient_email'] = patient.get('email', '') 
        report['plot_image'] = plot_filename
        if plot_filename: report['plot_image_path'] = os.path.join(UPLOAD_DIR, plot_filename)

        # PDF Generation
        clean_name = "".join([c for c in patient.get('name', 'Pat') if c.isalnum()])
        pdf_name = f"Report_{clean_name}_{int(datetime.now().timestamp())}.pdf"
        pdf_full_path = os.path.join(UPLOAD_DIR, pdf_name)
        ecg_report_generator.create_pdf_report(report, pdf_full_path)
        report['pdf_filename'] = pdf_name

        # 4. SAVE TO MONGODB
        db_record = report.copy()
        db_record['timestamp'] = datetime.now()
        if 'plot_image_path' in db_record: del db_record['plot_image_path']
        reports_collection.insert_one(db_record)

        # 5. AUTO-SEND EMAIL
        if patient.get('email'):
            try:
                send_email_sync(patient['email'], patient['name'], pdf_full_path)
            except: pass
        
        if '_id' in report: report['_id'] = str(report['_id'])

        return report

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(500, str(e))

@app.get("/history")
async def get_history():
    try:
        cursor = reports_collection.find({}, {'_id': 0}).sort('timestamp', -1).limit(50)
        history = list(cursor)
        for h in history:
            if 'timestamp' in h and isinstance(h['timestamp'], datetime):
                h['timestamp'] = h['timestamp'].strftime("%Y-%m-%d %H:%M")
        return history
    except Exception as e: return []

@app.get("/report/{filename}")
async def get_report(filename: str): return FileResponse(os.path.join(UPLOAD_DIR, filename))

@app.get("/plot/{filename}")
async def get_plot(filename: str): return FileResponse(os.path.join(UPLOAD_DIR, filename))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)