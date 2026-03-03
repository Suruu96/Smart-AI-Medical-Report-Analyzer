import streamlit as st
import joblib
import pandas as pd
import pytesseract
from PIL import Image
import re

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

st.set_page_config(page_title="MedAnalytics — Blood AI", layout="wide", initial_sidebar_state="collapsed")

# ══════════════════════════════════════════════════════════════
#  GLOBAL STYLE INJECTION
#  NOTE: NO inline <svg> tags used anywhere in st.markdown calls
#        because Streamlit strips them. ECG is done via CSS
#        background-image data-URI which Streamlit does NOT strip.
# ══════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
    background-color: #0B1622 !important;
    color: #E8F4FD !important;
}
.stApp {
    background: linear-gradient(135deg,#08111C 0%,#0B1622 50%,#0D1F31 100%) !important;
}
.stApp::before {
    content:'';position:fixed;inset:0;pointer-events:none;z-index:0;
    background-image:radial-gradient(rgba(0,212,184,.1) 1px,transparent 1px);
    background-size:30px 30px;
    animation:bgpulse 7s ease-in-out infinite;
}
@keyframes bgpulse{0%,100%{opacity:.35}50%{opacity:.9}}

/* ── Expander ─────────────────────────── */
[data-testid="stExpander"] summary {
    background:#0F2235!important;border:1px solid rgba(0,212,184,.22)!important;
    border-radius:14px!important;
    font-family:'DM Sans',sans-serif!important;font-weight:600!important;
    font-size:.96rem!important;padding:1rem 1.4rem!important;
    transition:all .25s ease!important;
    color:#E8F4FD!important;
}
/* Force all child text inside header to be always visible */
[data-testid="stExpander"] summary *,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary div {
    color:#E8F4FD!important;
}
/* Chevron arrow color */
[data-testid="stExpander"] summary svg {
    fill:#00D4B8!important;stroke:#00D4B8!important;
}
/* Hover state */
[data-testid="stExpander"] summary:hover {
    background:#142A40!important;border-color:rgba(0,212,184,.5)!important;
    box-shadow:0 0 18px rgba(0,212,184,.15)!important;
    color:#ffffff!important;
}
[data-testid="stExpander"] summary:hover *,
[data-testid="stExpander"] summary:hover span,
[data-testid="stExpander"] summary:hover div {
    color:#ffffff!important;
}
/* Expanded body */
[data-testid="stExpanderDetails"] {
    background:#0F2235!important;border:1px solid rgba(0,212,184,.15)!important;
    border-top:none!important;border-radius:0 0 14px 14px!important;
    padding:1.4rem!important;
}

/* ── Inputs ───────────────────────────── */
input[type=number]{background:#081523!important;border:1px solid rgba(0,212,184,.2)!important;
border-radius:10px!important;color:#E8F4FD!important;font-family:'DM Mono',monospace!important;}
input[type=number]:focus{border-color:#00D4B8!important;box-shadow:0 0 0 3px rgba(0,212,184,.12)!important;}

[data-testid="stSelectbox"]>div>div{background:#081523!important;
border:1px solid rgba(0,212,184,.2)!important;border-radius:10px!important;color:#E8F4FD!important;}

label,.stNumberInput label,.stSelectbox label{color:#8BAFC8!important;font-size:.75rem!important;
font-weight:600!important;letter-spacing:.08em!important;text-transform:uppercase!important;}

/* ── Submit Button ─────────────────────── */
[data-testid="stFormSubmitButton"] button,.stFormSubmitButton button{
    background:linear-gradient(135deg,#00D4B8,#29B6F6)!important;color:#081523!important;
    font-family:'DM Sans',sans-serif!important;font-weight:700!important;font-size:.95rem!important;
    letter-spacing:.08em!important;text-transform:uppercase!important;border:none!important;
    border-radius:50px!important;padding:.8rem 2.5rem!important;width:100%!important;
    transition:all .3s ease!important;box-shadow:0 4px 20px rgba(0,212,184,.3)!important;
    margin-top:1.2rem!important;
}
[data-testid="stFormSubmitButton"] button:hover,.stFormSubmitButton button:hover{
    transform:translateY(-2px)!important;box-shadow:0 8px 28px rgba(0,212,184,.45)!important;
}

/* ── File uploader ─────────────────────── */
[data-testid="stFileUploader"]>div{background:#081523!important;
border:2px dashed rgba(0,212,184,.3)!important;border-radius:12px!important;}

/* ── Scrollbar ─────────────────────────── */
::-webkit-scrollbar{width:5px}
::-webkit-scrollbar-track{background:#0B1622}
::-webkit-scrollbar-thumb{background:rgba(0,212,184,.3);border-radius:3px}

/* ── Streamlit chrome ──────────────────── */
#MainMenu,footer,header{visibility:hidden!important}
.stDeployButton{display:none!important}

/* ── Animations (used in inline style strings) ─────── */
@keyframes fadeDown{from{opacity:0;transform:translateY(-16px)}to{opacity:1;transform:translateY(0)}}
@keyframes fadeUp  {from{opacity:0;transform:translateY(16px)} to{opacity:1;transform:translateY(0)}}
@keyframes fadein  {from{opacity:0}to{opacity:1}}
@keyframes blink   {0%,100%{opacity:1;transform:scale(1)}50%{opacity:.3;transform:scale(.6)}}
@keyframes popIn   {from{opacity:0;transform:scale(.88)}to{opacity:1;transform:scale(1)}}

/* ECG scrolling bar — uses background-image so Streamlit won't strip it */
@keyframes ecgScroll{0%{background-position:0 0}100%{background-position:-290px 0}}
.ecg-track{
    width:100%;max-width:580px;margin:1.1rem auto;height:48px;
    border-radius:6px;overflow:hidden;
    background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='290' height='48'%3E%3Cpolyline points='0,24 35,24 44,24 52,3 61,45 69,11 78,24 115,24 124,24 132,3 141,45 149,11 158,24 195,24 204,24 212,3 221,45 229,11 238,24 290,24' fill='none' stroke='%2300D4B8' stroke-width='2.2'/%3E%3C/svg%3E");
    background-repeat:repeat-x;
    background-size:290px 48px;
    background-position:0 0;
    animation:ecgScroll 1.8s linear infinite;
    filter:drop-shadow(0 0 5px rgba(0,212,184,.6));
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  DATA TABLES
# ══════════════════════════════════════════════════════════════
parameter_patterns = {
    "Hemoglobin": r"Hemoglobin\s*[:\-]?\s*(\d+[\.,]?\d*)",
    "WBC":        r"WBC\s*[:\-]?\s*(\d+[\.,]?\d*)",
    "Platelet":   r"Platelets?\s*(Count)?\s*[:\-]?\s*(\d+[\.,]?\d*)",
    "Bilirubin":  r"Bilirubin\s*[:\-]?\s*(\d+[\.,]?\d*)",
    "CD4":        r"CD4\s*(Count)?\s*[:\-]?\s*(\d+[\.,]?\d*)"
}
normal_ranges = {
    "Hemoglobin":(12,16),"WBC":(4000,11000),
    "Platelet":(150000,400000),"Bilirubin":(0.1,1.2),"CD4":(500,1600)
}
disease_guidance = {
    "HIV":      "CD4 count indicates a compromised immune system. Immediate consultation with an Infectious Disease Specialist is essential. Antiretroviral therapy (ART) is highly effective when initiated early.",
    "Dengue":   "Low platelet and WBC count suggests possible Dengue fever. Monitor vitals closely, ensure adequate hydration, and seek immediate haematological evaluation.",
    "Hepatitis":"Elevated bilirubin and positive HBsAg markers indicate significant liver involvement. A Hepatologist should be consulted urgently for antiviral assessment.",
    "Anemia":   "Haemoglobin below normal range points to anaemia. Investigate underlying causes — iron deficiency, B12 deficiency, or chronic disease. Consult a Haematologist.",
    "Healthy":  "All parameters are within normal reference ranges. Continue maintaining a balanced diet, regular exercise, and schedule annual blood screenings."
}
recommended_specialists = {
    "HIV":[
        {"name":"Dr. Ramesh Kumar","type":"Infectious Disease Specialist","phone":"+91 98400 12345","avail":"Mon–Sat  9am–5pm"},
        {"name":"Dr. Priya Sharma","type":"Infectious Disease Specialist","phone":"+91 99400 67890","avail":"Tue–Sun  10am–6pm"},
    ],
    "Dengue":[
        {"name":"Dr. Sanjay Gupta","type":"Haematologist","phone":"+91 98800 11223","avail":"Mon–Fri  8am–4pm"},
        {"name":"Dr. Meena Rao",   "type":"Haematologist","phone":"+91 97300 44556","avail":"Mon–Sat  9am–5pm"},
    ],
    "Hepatitis":[
        {"name":"Dr. Kiran Shah", "type":"Hepatologist","phone":"+91 98200 78901","avail":"Mon–Sat  8am–6pm"},
        {"name":"Dr. Neha Prasad","type":"Hepatologist","phone":"+91 99100 23456","avail":"Tue–Sun  11am–7pm"},
    ],
    "Anemia":[
        {"name":"Dr. Sanjay Gupta","type":"Haematologist","phone":"+91 98800 11223","avail":"Mon–Fri  8am–4pm"},
        {"name":"Dr. Vivek Singh", "type":"Haematologist","phone":"+91 96700 34567","avail":"Mon–Sat  9am–5pm"},
    ],
    "Healthy":[
        {"name":"Dr. Anita Menon","type":"General Physician","phone":"+91 98500 55678","avail":"Mon–Sat  9am–6pm"},
    ]
}
disease_icons={"HIV":"🔬","Dengue":"🦟","Hepatitis":"🫀","Anemia":"🩸","Healthy":"✅"}
spec_avatars={"Infectious Disease Specialist":"🧬","Haematologist":"🩺","Hepatologist":"🫁","General Physician":"⚕️"}


# ══════════════════════════════════════════════════════════════
#  HELPER FUNCTIONS
# ══════════════════════════════════════════════════════════════
def extract_all_values(text):
    vals={}
    for k,p in parameter_patterns.items():
        m=re.search(p,text,re.IGNORECASE)
        vals[k]=float(m.group(len(m.groups())).replace(",","")) if m else 0.0
    return vals

def classify(param,val):
    lo,hi=normal_ranges[param]
    return "low" if val<lo else "high" if val>hi else "normal"

def metric_card(param,val):
    s=classify(param,val)
    c={"normal":"#00E676","low":"#FFB300","high":"#FF5C6A"}[s]
    lbl={"normal":"Normal ✓","low":"Below Range ↓","high":"Above Range ↑"}[s]
    return (
        f'<div style="background:#081523;border:1px solid rgba(0,212,184,.18);'
        f'border-left:3px solid {c};border-radius:12px;padding:.9rem 1.1rem;">'
        f'<div style="font-size:.66rem;text-transform:uppercase;letter-spacing:.12em;'
        f'color:#4A6880;font-weight:700;margin-bottom:.28rem;">{param}</div>'
        f'<div style="font-family:DM Mono,monospace;font-size:1.28rem;color:#E8F4FD;line-height:1;">{val:g}</div>'
        f'<div style="font-size:.68rem;font-weight:700;text-transform:uppercase;'
        f'letter-spacing:.08em;margin-top:.28rem;color:{c};">{lbl}</div>'
        f'</div>'
    )

def metric_grid(vd, extra=""):
    h=f'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:.82rem;{extra}">'
    for p,v in vd.items(): h+=metric_card(p,v)
    return h+"</div>"

def spec_card(sp):
    av=spec_avatars.get(sp["type"],"👨‍⚕️")
    return (
        f'<div style="background:#081523;border:1px solid rgba(0,212,184,.18);'
        f'border-radius:14px;padding:1.2rem 1.35rem;">'
        f'<div style="width:40px;height:40px;border-radius:50%;'
        f'background:linear-gradient(135deg,#00D4B8,#29B6F6);'
        f'display:flex;align-items:center;justify-content:center;'
        f'font-size:1.1rem;margin-bottom:.7rem;'
        f'box-shadow:0 3px 10px rgba(0,212,184,.28);">{av}</div>'
        f'<div style="font-weight:700;font-size:.95rem;color:#E8F4FD;margin-bottom:.1rem;">{sp["name"]}</div>'
        f'<div style="font-size:.67rem;text-transform:uppercase;letter-spacing:.1em;'
        f'color:#00D4B8;margin-bottom:.55rem;font-weight:600;">{sp["type"]}</div>'
        f'<div style="font-family:DM Mono,monospace;font-size:.81rem;'
        f'color:#8BAFC8;margin-bottom:.25rem;">&#128222; &nbsp;{sp["phone"]}</div>'
        f'<div style="font-size:.7rem;color:#00E676;">'
        f'&#9679; &nbsp;{sp["avail"]}</div>'
        f'</div>'
    )

def spec_grid(lst):
    h='<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(235px,1fr));gap:.88rem;margin-top:.5rem;">'
    for sp in lst: h+=spec_card(sp)
    return h+"</div>"


# ══════════════════════════════════════════════════════════════
#  HERO  — uses only <div> tags + inline styles (100% safe in st.markdown)
#           ECG done via CSS background-image class (defined in <style>)
# ══════════════════════════════════════════════════════════════
st.markdown("""
<div style="text-align:center;padding:2.6rem 1rem .6rem;position:relative;z-index:1;">

  <div style="font-family:'DM Mono',monospace;font-size:.71rem;letter-spacing:.3em;
    text-transform:uppercase;color:#00D4B8;margin-bottom:.85rem;
    animation:fadeDown .7s ease both;">
    &#9877; &nbsp; Advanced Diagnostic Intelligence Platform
  </div>

  <div style="font-family:'Playfair Display',serif;font-size:clamp(2rem,5vw,3.4rem);
    font-weight:900;line-height:1.1;margin:0;
    background:linear-gradient(135deg,#E8F4FD 0%,#00D4B8 55%,#29B6F6 100%);
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
    filter:drop-shadow(0 0 32px rgba(0,212,184,.38));
    animation:fadeUp .9s ease .1s both;">
    Medical Report Analyzer
  </div>

  <div style="display:inline-flex;align-items:center;gap:9px;
    margin:.85rem auto 0;padding:.4rem 1.1rem;
    background:rgba(0,212,184,.1);border:1px solid #00D4B8;border-radius:50px;
    animation:fadeUp 1s ease .3s both;">
    <span style="width:8px;height:8px;border-radius:50%;background:#00E676;
      box-shadow:0 0 8px #00E676;display:inline-block;
      animation:blink 1.4s ease-in-out infinite;flex-shrink:0;"></span>
    <span style="font-family:'DM Mono',monospace;font-size:.75rem;
      color:#00D4B8;letter-spacing:.05em;">
      AI-Powered &nbsp;&middot;&nbsp; Real-Time Analysis &nbsp;&middot;&nbsp; Blood Panel Diagnostics
    </span>
  </div>

  <!-- ECG scrolling bar — rendered via CSS class, NOT an svg tag -->
  <div class="ecg-track" style="animation:fadein 1s ease .5s both;"></div>

  <!-- Stats row -->
  <div style="display:flex;justify-content:center;align-items:center;gap:1.7rem;
    flex-wrap:wrap;margin-top:.6rem;padding-bottom:.4rem;
    animation:fadeUp 1s ease .7s both;">
    <div style="text-align:center;">
      <div style="font-family:'Playfair Display',serif;font-size:1.6rem;font-weight:700;color:#00D4B8;line-height:1;">5+</div>
      <div style="font-size:.62rem;letter-spacing:.14em;text-transform:uppercase;color:#4A6880;margin-top:.14rem;">Blood Parameters</div>
    </div>
    <div style="width:1px;height:30px;background:rgba(0,212,184,.2);"></div>
    <div style="text-align:center;">
      <div style="font-family:'Playfair Display',serif;font-size:1.6rem;font-weight:700;color:#00D4B8;line-height:1;">5</div>
      <div style="font-size:.62rem;letter-spacing:.14em;text-transform:uppercase;color:#4A6880;margin-top:.14rem;">Disease Classes</div>
    </div>
    <div style="width:1px;height:30px;background:rgba(0,212,184,.2);"></div>
    <div style="text-align:center;">
      <div style="font-family:'Playfair Display',serif;font-size:1.6rem;font-weight:700;color:#00D4B8;line-height:1;">AI</div>
      <div style="font-size:.62rem;letter-spacing:.14em;text-transform:uppercase;color:#4A6880;margin-top:.14rem;">ML Powered</div>
    </div>
    <div style="width:1px;height:30px;background:rgba(0,212,184,.2);"></div>
    <div style="text-align:center;">
      <div style="font-family:'Playfair Display',serif;font-size:1.6rem;font-weight:700;color:#00D4B8;line-height:1;">OCR</div>
      <div style="font-size:.62rem;letter-spacing:.14em;text-transform:uppercase;color:#4A6880;margin-top:.14rem;">Report Scanning</div>
    </div>
  </div>

</div>
<div style="height:1px;background:linear-gradient(90deg,transparent,rgba(0,212,184,.28),transparent);margin:1.4rem 0 1rem;"></div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  LOAD MODEL
# ══════════════════════════════════════════════════════════════
@st.cache_resource
def load_model():
    return joblib.load("blood_disease_model.pkl"), joblib.load("label_encoder.pkl")

try:
    model, label_encoder = load_model()
except Exception:
    st.warning("⚠️  Model files not found — running in demo mode.")
    model = label_encoder = None


# ══════════════════════════════════════════════════════════════
#  SECTION 1 — UPLOAD
# ══════════════════════════════════════════════════════════════
hemoglobin = wbc = platelet = bilirubin = cd4 = 0.0

with st.expander("📷   Step 1 — Upload Blood Report Image", expanded=False):
    st.markdown('<p style="font-size:.81rem;color:#8BAFC8;line-height:1.65;margin-bottom:.75rem;">'
                'Upload a scanned or photographed blood report. Our OCR engine will '
                'auto-extract parameters and pre-fill the form below.</p>',
                unsafe_allow_html=True)

    uploaded = st.file_uploader("Drop your report here (JPG / PNG)",
                                type=["jpg","jpeg","png"], label_visibility="collapsed")

    if uploaded:
        c_img, c_txt = st.columns([1,1], gap="large")
        with c_img:
            img = Image.open(uploaded)
            st.image(img, caption="Uploaded Report", use_container_width=True)
        with c_txt:
            with st.spinner("🔍 Running OCR..."):
                raw_text = pytesseract.image_to_string(img)
            vals = extract_all_values(raw_text)
            hemoglobin,wbc,platelet,bilirubin,cd4 = (
                vals["Hemoglobin"],vals["WBC"],vals["Platelet"],vals["Bilirubin"],vals["CD4"]
            )
            st.markdown('<div style="font-size:.7rem;font-weight:700;letter-spacing:.12em;'
                        'text-transform:uppercase;color:#8BAFC8;margin-bottom:.65rem;">'
                        'Extracted Parameters</div>', unsafe_allow_html=True)
            st.markdown(metric_grid(vals), unsafe_allow_html=True)
            with st.expander("🔤 Raw OCR Text"):
                st.code(raw_text or "(nothing detected)", language=None)


# ══════════════════════════════════════════════════════════════
#  SECTION 2 — MANUAL INPUT
# ══════════════════════════════════════════════════════════════
with st.expander("✍   Step 2 — Enter / Confirm Blood Values", expanded=True):
    st.markdown('<p style="font-size:.81rem;color:#8BAFC8;line-height:1.65;margin-bottom:.9rem;">'
                'Values are auto-filled if a report was uploaded. Adjust as needed '
                'and enter serological markers manually.</p>', unsafe_allow_html=True)

    with st.form("prediction_form"):
        col1, col2, col3 = st.columns(3, gap="medium")

        with col1:
            st.markdown('<div style="font-size:.67rem;text-transform:uppercase;letter-spacing:.14em;'
                        'color:#4A6880;font-weight:700;margin-bottom:.35rem;padding-bottom:.35rem;'
                        'border-bottom:1px solid rgba(0,212,184,.14);">&#129704; Haematology</div>',
                        unsafe_allow_html=True)
            hemoglobin_m = st.number_input("Hemoglobin (g/dL)",       min_value=0.0, value=float(hemoglobin), format="%.2f")
            wbc_m        = st.number_input("WBC Count (cells/µL)",     min_value=0.0, value=float(wbc),        format="%.2f")
            platelet_m   = st.number_input("Platelet Count (×10³/µL)", min_value=0.0, value=float(platelet),   format="%.2f")

        with col2:
            st.markdown('<div style="font-size:.67rem;text-transform:uppercase;letter-spacing:.14em;'
                        'color:#4A6880;font-weight:700;margin-bottom:.35rem;padding-bottom:.35rem;'
                        'border-bottom:1px solid rgba(0,212,184,.14);">&#129504; Biochemistry</div>',
                        unsafe_allow_html=True)
            bilirubin_m = st.number_input("Bilirubin (mg/dL)",        min_value=0.0, value=float(bilirubin),  format="%.2f")
            cd4_m       = st.number_input("CD4 Count (cells/µL)",      min_value=0.0, value=float(cd4),        format="%.2f")

        with col3:
            st.markdown('<div style="font-size:.67rem;text-transform:uppercase;letter-spacing:.14em;'
                        'color:#4A6880;font-weight:700;margin-bottom:.35rem;padding-bottom:.35rem;'
                        'border-bottom:1px solid rgba(0,212,184,.14);">&#129514; Serology</div>',
                        unsafe_allow_html=True)
            hiv   = st.selectbox("HIV Antigen / Antibody",[0,1], format_func=lambda x:"Reactive (+)" if x else "Non-Reactive (−)")
            hbsag = st.selectbox("HBsAg (Hepatitis B)",   [0,1], format_func=lambda x:"Reactive (+)" if x else "Non-Reactive (−)")
            hcv   = st.selectbox("HCV Antibody",           [0,1], format_func=lambda x:"Reactive (+)" if x else "Non-Reactive (−)")

        submitted = st.form_submit_button("🔬  Run AI Diagnostic Analysis")


# ══════════════════════════════════════════════════════════════
#  SECTION 3 — RESULTS
# ══════════════════════════════════════════════════════════════
if submitted:
    df = pd.DataFrame(
        [[float(hemoglobin_m),float(wbc_m),float(platelet_m),
          float(bilirubin_m),float(cd4_m),int(hiv),int(hbsag),int(hcv)]],
        columns=["Hemoglobin","WBC","Platelet","Bilirubin","CD4","HIV","HBsAg","HCV"]
    )
    disease = label_encoder.inverse_transform(model.predict(df))[0] if model else "Anemia"

    icon       = disease_icons.get(disease,"🔬")
    is_healthy = disease == "Healthy"
    bg  = "rgba(0,230,118,.07)"          if is_healthy else "rgba(255,92,106,.07)"
    bdr = "rgba(0,230,118,.35)"          if is_healthy else "rgba(255,92,106,.35)"
    clr = "#00E676"                      if is_healthy else "#FF5C6A"
    shd = "0 0 26px rgba(0,230,118,.4)" if is_healthy else "0 0 26px rgba(255,92,106,.4)"

    # Result banner
    with st.expander("🧾   Diagnostic Result", expanded=True):
        st.markdown(
            f'<div style="background:{bg};border:1px solid {bdr};border-radius:18px;'
            f'padding:1.75rem;text-align:center;">'
            f'<div style="font-size:2.1rem;margin-bottom:.32rem;">{icon}</div>'
            f'<div style="font-size:.67rem;text-transform:uppercase;letter-spacing:.2em;'
            f'color:#4A6880;margin-bottom:.38rem;">AI Diagnostic Prediction</div>'
            f'<div style="font-family:Playfair Display,serif;font-size:2.25rem;font-weight:900;'
            f'color:{clr};text-shadow:{shd};line-height:1;">{disease}</div>'
            f'</div>',
            unsafe_allow_html=True
        )
        params = {"Hemoglobin":hemoglobin_m,"WBC":wbc_m,"Platelet":platelet_m,
                  "Bilirubin":bilirubin_m,"CD4":cd4_m}
        st.markdown(metric_grid(params,"margin-top:1.35rem;"), unsafe_allow_html=True)

    # Clinical guidance
    with st.expander("ℹ️   Clinical Guidance", expanded=True):
        st.markdown(
            f'<div style="background:rgba(41,182,246,.06);border:1px solid rgba(41,182,246,.22);'
            f'border-left:4px solid #29B6F6;border-radius:12px;padding:1.05rem 1.35rem;'
            f'font-size:.89rem;line-height:1.7;color:#8BAFC8;">'
            f'<strong style="color:#E8F4FD;display:block;margin-bottom:.32rem;">Clinical Assessment</strong>'
            f'{disease_guidance[disease]}</div>',
            unsafe_allow_html=True
        )

    # Specialists
    with st.expander("👩‍⚕️   Recommended Specialists & Contact", expanded=True):
        st.markdown('<p style="font-size:.8rem;color:#8BAFC8;margin-bottom:.15rem;">'
                    'Based on your diagnosis, the following verified specialists are recommended.</p>',
                    unsafe_allow_html=True)
        st.markdown(spec_grid(recommended_specialists[disease]), unsafe_allow_html=True)

    # Disclaimer
    st.markdown(
        '<div style="background:rgba(255,179,0,.06);border:1px solid rgba(255,179,0,.25);'
        'border-radius:12px;padding:.88rem 1.25rem;margin-top:1.1rem;'
        'font-size:.77rem;color:#FFB300;line-height:1.6;">'
        '<strong>&#9888; Medical Disclaimer:</strong> This AI-generated analysis is for informational '
        'purposes only and does not constitute a medical diagnosis. Always consult a qualified '
        'healthcare professional for clinical decisions.</div>',
        unsafe_allow_html=True
    )


# ══════════════════════════════════════════════════════════════
#  FOOTER
# ══════════════════════════════════════════════════════════════
st.markdown(
    '<div style="text-align:center;padding:1.8rem 1rem;margin-top:2rem;color:#4A6880;'
    'font-size:.7rem;border-top:1px solid rgba(0,212,184,.12);letter-spacing:.05em;">'
    'MedAnalytics AI &nbsp;&middot;&nbsp; Blood Disease Predictor &nbsp;|&nbsp; '
    'Built with Streamlit &amp; Machine Learning &nbsp;|&nbsp; '
    'For educational &amp; research use only</div>',
    unsafe_allow_html=True
)
