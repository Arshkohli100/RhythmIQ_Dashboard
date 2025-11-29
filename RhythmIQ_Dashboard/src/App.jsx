import React, { useState, useEffect, useCallback } from 'react';
import { Upload, FileText, Clipboard, Activity, History, Users, Heart, X, AlertCircle, RefreshCw, Download, CheckCircle, Mail, Send } from 'lucide-react';

const API_BASE_URL = "http://127.0.0.1:8000"; 
const API_ANALYZE_URL = `${API_BASE_URL}/analyze`;
const API_HISTORY_URL = `${API_BASE_URL}/history`;
const API_EMAIL_URL = `${API_BASE_URL}/send-email`;

const VitalsCard = ({ label, value, subtext }) => (
  <div className="bg-white p-3 rounded-xl border border-slate-200 shadow-sm flex flex-col items-center justify-center text-center hover:border-blue-400 transition-colors">
    <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-1">{label}</span>
    <span className="text-lg font-extrabold text-blue-900">{value !== undefined && value !== null ? value : '-'}</span>
    {subtext && <span className="text-[10px] text-slate-500 mt-0.5">{subtext}</span>}
  </div>
);

const App = () => {
  const [currentPage, setCurrentPage] = useState('analysis'); 
  const [patient, setPatient] = useState({ name: '', id: '', age: '', gender: 'Male', email: '' });
  const [file, setFile] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [report, setReport] = useState(null);
  const [error, setError] = useState(null);
  const [historyData, setHistoryData] = useState([]);
  const [plotUrl, setPlotUrl] = useState(null);
  const [emailStatus, setEmailStatus] = useState(null); // 'sending', 'success', 'error'

  const fetchHistory = async () => {
    try {
        const res = await fetch(API_HISTORY_URL);
        if (res.ok) {
            const data = await res.json();
            setHistoryData(data);
        }
    } catch (e) { console.error("History fetch failed", e); }
  };

  useEffect(() => { fetchHistory(); }, []);

  const onDrop = useCallback((e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]);
  }, []);

  const handleReset = () => {
    setFile(null);
    setReport(null);
    setPlotUrl(null);
    setError(null);
    setPatient({ name: '', id: '', age: '', gender: 'Male', email: '' });
    setIsProcessing(false);
    setEmailStatus(null);
    fetchHistory();
  };

  const handleDownloadPDF = () => {
    if (report?.pdf_filename) {
        window.open(`${API_BASE_URL}/report/${report.pdf_filename}`, '_blank');
    } else {
        alert("PDF file not generated yet.");
    }
  };

  const handleManualEmail = async () => {
      const emailToUse = prompt("Enter email address to send report:", patient.email);
      if (!emailToUse) return;

      setEmailStatus('sending');
      try {
          const res = await fetch(API_EMAIL_URL, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({
                  email: emailToUse,
                  patient_name: report.patient_name || patient.name,
                  pdf_filename: report.pdf_filename
              })
          });
          
          if (res.ok) {
              setEmailStatus('success');
              alert("✅ SUCCESS: Email Sent! Check your inbox.");
          } else {
              const errData = await res.json();
              throw new Error(errData.detail || "Server failed to send");
          }
      } catch (e) {
          console.error(e);
          setEmailStatus('error');
          alert(`❌ EMAIL FAILED: ${e.message}\n\nCheck your App Password and Internet Connection.`);
      }
  };

  const handleAnalyze = async () => {
    if (!file) return alert("Please upload an ECG file.");
    if (!patient.name || !patient.age) return alert("Patient Name and Age are required!");

    setIsProcessing(true);
    setError(null);
    setEmailStatus(null);

    const formData = new FormData();
    formData.append("file", file);
    formData.append("patient_data", JSON.stringify(patient));

    try {
      const response = await fetch(API_ANALYZE_URL, { method: "POST", body: formData });
      if (!response.ok) {
          const errData = await response.json().catch(() => ({}));
          throw new Error(errData.detail || "Server Error");
      }
      const data = await response.json();
      setReport(data);
      if(data.plot_image) setPlotUrl(`${API_BASE_URL}/plot/${data.plot_image}?t=${Date.now()}`);
      fetchHistory();
    } catch (err) {
      console.error(err);
      setError("Analysis Failed. Ensure backend is running.");
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 font-sans text-slate-800 p-4 md:p-8">
      <div className="max-w-7xl mx-auto">
        
        {/* HEADER */}
        <header className="flex flex-col md:flex-row justify-between items-center mb-8 gap-4 bg-white p-4 rounded-2xl shadow-sm border border-slate-200">
          <div className="flex items-center space-x-3">
            <div className="bg-blue-600 p-2 rounded-lg shadow-lg shadow-blue-200">
              <Activity className="w-6 h-6 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-slate-900 tracking-tight">RhythmIQ</h1>
          </div>
          <div className="flex space-x-2 bg-slate-100 p-1 rounded-lg">
            <button onClick={() => { setCurrentPage('analysis'); }} className={`px-6 py-2 rounded-md font-semibold text-sm transition-all ${currentPage==='analysis' ? 'bg-white text-blue-600 shadow-sm' : 'text-slate-500 hover:text-slate-700'}`}>Analysis</button>
            <button onClick={() => { setCurrentPage('history'); fetchHistory(); }} className={`px-6 py-2 rounded-md font-semibold text-sm transition-all ${currentPage==='history' ? 'bg-white text-blue-600 shadow-sm' : 'text-slate-500 hover:text-slate-700'}`}>History</button>
          </div>
        </header>

        {currentPage === 'analysis' ? (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            
            {!report && (
            <div className="lg:col-span-4 space-y-6 animate-fade-in">
               <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
                 <h3 className="font-bold text-lg mb-4 flex items-center text-slate-700"><Users className="w-5 h-5 mr-2 text-blue-600"/> Patient Details</h3>
                 <div className="space-y-3">
                   <input className="w-full p-3 bg-slate-50 border border-slate-200 rounded-xl outline-none focus:ring-2 focus:ring-blue-500 transition-all" placeholder="Full Name *" value={patient.name} onChange={e=>setPatient({...patient, name: e.target.value})} />
                   <div className="relative">
                        <Mail className="absolute left-3 top-3.5 w-4 h-4 text-slate-400" />
                        <input className="w-full pl-10 p-3 bg-slate-50 border border-slate-200 rounded-xl outline-none focus:ring-2 focus:ring-blue-500 transition-all" placeholder="Email for Report (Optional)" value={patient.email} onChange={e=>setPatient({...patient, email: e.target.value})} />
                   </div>
                   <input className="w-full p-3 bg-slate-50 border border-slate-200 rounded-xl outline-none focus:ring-2 focus:ring-blue-500 transition-all" placeholder="Patient ID (Optional)" value={patient.id} onChange={e=>setPatient({...patient, id: e.target.value})} />
                   <div className="flex gap-3">
                     <input type="number" className="w-1/2 p-3 bg-slate-50 border border-slate-200 rounded-xl outline-none focus:ring-2 focus:ring-blue-500 transition-all" placeholder="Age *" value={patient.age} onChange={e=>setPatient({...patient, age: e.target.value})} />
                     <select className="w-1/2 p-3 bg-slate-50 border border-slate-200 rounded-xl outline-none focus:ring-2 focus:ring-blue-500 transition-all" value={patient.gender} onChange={e=>setPatient({...patient, gender: e.target.value})}>
                       <option>Male</option><option>Female</option>
                     </select>
                   </div>
                 </div>
               </div>
               <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-200">
                 <h3 className="font-bold text-lg mb-4 flex items-center text-slate-700"><Upload className="w-5 h-5 mr-2 text-blue-600"/> ECG Upload</h3>
                 <div onDrop={onDrop} onDragOver={e=>e.preventDefault()} className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center cursor-pointer hover:bg-blue-50 hover:border-blue-400 transition-all" onClick={()=>document.getElementById('f').click()}>
                   {!file ? (
                       <> <FileText className="w-8 h-8 text-slate-400 mx-auto mb-2"/> <p className="text-slate-500 text-sm font-medium">Click or Drag ECG Image Here</p> </>
                   ) : (
                       <div className="flex items-center justify-center text-green-600 font-bold bg-green-50 p-2 rounded-lg"> <CheckCircle className="w-5 h-5 mr-2"/> {file.name} </div>
                   )}
                   <input id="f" type="file" accept="image/*,.csv" className="hidden" onChange={e=>setFile(e.target.files[0])}/>
                 </div>
                 <button onClick={handleAnalyze} disabled={isProcessing} className={`w-full mt-4 py-3.5 rounded-xl font-bold text-white shadow-lg transition-all ${isProcessing ? 'bg-slate-400' : 'bg-blue-600 hover:bg-blue-700 shadow-blue-200'}`}>
                   {isProcessing ? (<span className="flex items-center justify-center"><RefreshCw className="w-5 h-5 animate-spin mr-2"/> Analyzing...</span>) : "Run Diagnostics"}
                 </button>
                 {error && ( <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg flex items-center text-red-700 text-sm"> <AlertCircle className="w-5 h-5 mr-2 flex-shrink-0"/> {error} </div> )}
               </div>
            </div>
            )}

            <div className={report ? "lg:col-span-12" : "lg:col-span-8"}>
              {report ? (
                <div className="bg-white rounded-2xl shadow-xl border border-slate-200 overflow-hidden animate-fade-in-up">
                  <div className="bg-slate-50 p-6 border-b border-slate-100 flex flex-col md:flex-row justify-between items-center gap-4">
                    <div>
                      <h2 className="text-2xl font-bold text-slate-800">Diagnostic Report</h2>
                      <p className="text-slate-500 text-sm mt-1">Patient: <b>{patient.name}</b> ({patient.age}y / {patient.gender})</p>
                    </div>
                    <div className="flex gap-3">
                      <button onClick={handleReset} className="px-4 py-2 bg-white border border-slate-200 rounded-lg text-slate-600 hover:text-blue-600 hover:border-blue-300 font-medium flex items-center transition-all"> <RefreshCw className="w-4 h-4 mr-2"/> New </button>
                      <button onClick={handleManualEmail} className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 font-bold flex items-center shadow-lg shadow-indigo-200 transition-all">
                          <Send className="w-4 h-4 mr-2"/> {emailStatus === 'sending' ? 'Sending...' : 'Email Report'}
                      </button>
                      <button onClick={handleDownloadPDF} className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-bold flex items-center shadow-lg shadow-blue-200 transition-all"> <Download className="w-4 h-4 mr-2"/> PDF </button>
                    </div>
                  </div>

                  <div className="p-6 grid grid-cols-1 lg:grid-cols-3 gap-8">
                    <div className="lg:col-span-2 space-y-6">
                        <div className={`p-5 rounded-xl border-l-4 flex items-center justify-between ${report.primary_rhythm?.includes('Normal') ? 'bg-green-50 border-green-500 text-green-900' : 'bg-amber-50 border-amber-500 text-amber-900'}`}>
                            <div> <p className="text-xs font-bold uppercase opacity-60 mb-1">Primary Diagnosis</p> <p className="text-2xl font-extrabold tracking-tight">{report.primary_rhythm}</p> </div>
                            <Heart className={`w-10 h-10 opacity-20 ${report.primary_rhythm?.includes('Normal') ? 'text-green-600' : 'text-amber-600'}`}/>
                        </div>

                        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                            <VitalsCard label="Heart Rate" value={report.HR_bpm} subtext="bpm" /> <VitalsCard label="PR Interval" value={report.PR_ms} subtext="ms" /> <VitalsCard label="QRS Duration" value={report.QRS_ms} subtext="ms" /> <VitalsCard label="QTc" value={report.QTc_ms} subtext="ms" /> <VitalsCard label="Axis" value={report.Axis_deg} subtext="deg" /> <VitalsCard label="RV5" value={report.rv5} subtext="mV" /> <VitalsCard label="SV1" value={report.sv1} subtext="mV" /> <VitalsCard label="Sokolow (LVH)" value={report.sokolow} subtext="mV (>3.5)" />
                        </div>

                        <div>
                            <h3 className="font-bold text-slate-800 mb-3 border-b border-slate-100 pb-2 flex items-center"> <FileText className="w-5 h-5 mr-2 text-blue-500"/> AI Findings & Interpretation </h3>
                            <ul className="space-y-2 bg-slate-50 p-4 rounded-xl border border-slate-100"> {report.features_list?.map((f,i) => ( <li key={i} className="flex items-start text-slate-700 text-sm"> <span className="w-1.5 h-1.5 bg-blue-500 rounded-full mr-3 mt-1.5 flex-shrink-0"></span> <span dangerouslySetInnerHTML={{__html: f}}/> </li> ))} </ul>
                        </div>

                        {report.hindi_summary && (
                            <div className="mt-6 bg-orange-50 p-5 rounded-xl border border-orange-200">
                                <h3 className="font-bold text-orange-900 mb-3 border-b border-orange-200 pb-2 text-lg"> हिंदी सारांश (Hindi Summary) </h3>
                                <p className="text-sm text-orange-800 font-bold mb-2"> निदान: <span className="font-normal">{report.hindi_summary.diagnosis}</span> </p>
                                <ul className="space-y-1 mb-3">
                                    {report.hindi_summary.findings.map((f, i) => (
                                        <li key={i} className="text-sm text-orange-800 flex items-start"> <span className="mr-2">•</span> {f} </li>
                                    ))}
                                </ul>
                                <p className="text-xs text-orange-700 italic border-t border-orange-200 pt-2"> नोट: {report.hindi_summary.note} </p>
                            </div>
                        )}
                         
                        {report.causes_box && Object.entries(report.causes_box).map(([k,v]) => ( <div key={k} className="bg-red-50 p-4 rounded-xl border border-red-100"> <p className="font-bold text-red-800 mb-2 text-sm flex items-center"><AlertCircle className="w-4 h-4 mr-2"/>{k}</p> <div className="flex flex-wrap gap-2"> {v.map((c,i) => ( <span key={i} className="bg-white px-3 py-1 rounded-full border border-red-100 text-xs font-medium text-red-700 shadow-sm"> {c} </span> ))} </div> </div> ))}
                    </div>

                    <div className="lg:col-span-1">
                        <div className="bg-slate-50 rounded-xl border border-slate-200 p-4 flex flex-col items-center h-full">
                            <p className="text-xs font-bold text-slate-400 uppercase mb-4 w-full text-left">Extracted Waveforms</p>
                            {plotUrl ? ( <div className="w-full bg-white p-2 rounded-lg shadow-sm border border-slate-200 flex-grow flex items-center justify-center"> <img src={plotUrl} alt="ECG Waveforms" className="w-full h-auto rounded max-h-[400px] object-contain" /> </div> ) : ( <div className="h-40 w-full bg-slate-200 rounded-lg flex items-center justify-center text-slate-400 text-xs font-medium"> Signal Extraction Visual Unavailable </div> )}
                            <p className="text-[10px] text-slate-400 mt-4 text-center leading-tight"> * Lead V5/V1 extraction visualization. </p>
                        </div>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="h-full min-h-[500px] bg-white rounded-2xl border-2 border-dashed border-slate-200 flex flex-col items-center justify-center text-center">
                   <div className="w-24 h-24 bg-blue-50 rounded-full flex items-center justify-center mb-6 animate-pulse"> <Activity className="w-10 h-10 text-blue-500"/> </div>
                   <h3 className="text-2xl font-bold text-slate-700">Awaiting ECG Data</h3>
                   <p className="text-slate-400 text-sm mt-2 max-w-xs"> Enter patient details on the left and upload an ECG image to begin the deep learning analysis. </p>
                </div>
              )}
            </div>
          </div>
        ) : (
          <div className="bg-white rounded-2xl shadow-lg border border-slate-200 p-8">
             <div className="flex items-center justify-between mb-6"> <h2 className="text-2xl font-bold text-slate-800 flex items-center"> <History className="w-6 h-6 mr-3 text-blue-600"/> Global Patient History </h2> <span className="text-xs font-bold uppercase text-slate-400 bg-slate-100 px-3 py-1 rounded-full"> {historyData.length} Records Found </span> </div>
             <div className="overflow-hidden rounded-xl border border-slate-200">
                 <table className="w-full text-left text-sm text-slate-600">
                    <thead className="bg-slate-50 text-xs uppercase font-bold text-slate-400"> <tr> <th className="p-4">Date</th> <th className="p-4">Patient Name</th> <th className="p-4">Primary Diagnosis</th> <th className="p-4 text-right">Action</th> </tr> </thead>
                    <tbody className="divide-y divide-slate-100">
                        {historyData.length === 0 ? ( <tr><td colSpan="4" className="p-8 text-center text-slate-400 italic">No history records available yet.</td></tr> ) : ( historyData.map((row, idx) => ( <tr key={row.id || idx} className="hover:bg-slate-50 transition-colors"> <td className="p-4 font-medium text-slate-500">{row.report_date}</td> <td className="p-4 font-bold text-slate-800">{row.patientName}</td> <td className="p-4"> <span className={`px-3 py-1 rounded-full text-xs font-bold ${row.primary_rhythm?.includes('Normal') ? 'bg-green-100 text-green-700' : 'bg-amber-100 text-amber-700'}`}> {row.primary_rhythm} </span> </td> <td className="p-4 text-right"> <button onClick={()=>{ setReport(row); setPatient({name: row.patientName, age: row.patient_age || 'N/A', gender: row.patient_gender || 'N/A', email: row.patient_email || ''}); if(row.plot_image) setPlotUrl(`${API_BASE_URL}/plot/${row.plot_image}`); setCurrentPage('analysis'); }} className="text-blue-600 hover:text-blue-800 font-bold text-xs border border-blue-200 hover:border-blue-600 px-3 py-1.5 rounded transition-all"> VIEW REPORT </button> </td> </tr> )) )}
                    </tbody>
                 </table>
             </div>
          </div>
        )}
      </div>
    </div>
  );
};
export default App;