import streamlit as st
import os
from serpapi import GoogleSearch
from agno.agent import Agent
from agno.tools.serpapi import SerpApiTools
from agno.models.groq import Groq
from datetime import datetime, timedelta
# API keys
SERPAPI_KEY = ""
GROQ_API_KEY = ""
os.environ["GROQ_API_KEY"] = GROQ_API_KEY

st.set_page_config(
    page_title="✈ PackBag Travel Planner",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Full airport database ──────────────────────────────────────────────────────
AIRPORTS = [
    ("DEL","Indira Gandhi International","Delhi","India"),
    ("BOM","Chhatrapati Shivaji Maharaj","Mumbai","India"),
    ("BLR","Kempegowda International","Bengaluru","India"),
    ("MAA","Chennai International","Chennai","India"),
    ("CCU","Netaji Subhas Chandra Bose","Kolkata","India"),
    ("HYD","Rajiv Gandhi International","Hyderabad","India"),
    ("COK","Cochin International","Kochi","India"),
    ("PNQ","Pune Airport","Pune","India"),
    ("AMD","Sardar Vallabhbhai Patel","Ahmedabad","India"),
    ("GOI","Goa International","Goa","India"),
    ("JAI","Jaipur International","Jaipur","India"),
    ("LKO","Chaudhary Charan Singh","Lucknow","India"),
    ("PAT","Jay Prakash Narayan","Patna","India"),
    ("BHO","Raja Bhoj Airport","Bhopal","India"),
    ("IXC","Chandigarh Airport","Chandigarh","India"),
    ("ATQ","Sri Guru Ram Dass Jee","Amritsar","India"),
    ("SXR","Sheikh ul-Alam Airport","Srinagar","India"),
    ("IXB","Bagdogra Airport","Siliguri","India"),
    ("GAU","Lokpriya Gopinath","Guwahati","India"),
    ("VNS","Lal Bahadur Shastri","Varanasi","India"),
    ("NAG","Dr. Babasaheb Ambedkar","Nagpur","India"),
    ("IDR","Devi Ahilya Bai Holkar","Indore","India"),
    ("VTZ","Visakhapatnam Airport","Visakhapatnam","India"),
    ("TRV","Thiruvananthapuram Intl","Trivandrum","India"),
    ("IXZ","Veer Savarkar Airport","Port Blair","India"),
    ("KUU","Kullu Manali Airport","Manali","India"),
    ("DED","Jolly Grant Airport","Dehradun","India"),
    ("UDR","Maharana Pratap Airport","Udaipur","India"),
    ("JDH","Jodhpur Airport","Jodhpur","India"),
    ("DXB","Dubai International","Dubai","UAE"),
    ("AUH","Abu Dhabi International","Abu Dhabi","UAE"),
    ("SIN","Changi Airport","Singapore","Singapore"),
    ("BKK","Suvarnabhumi Airport","Bangkok","Thailand"),
    ("KUL","Kuala Lumpur Intl","Kuala Lumpur","Malaysia"),
    ("HKG","Hong Kong Intl","Hong Kong","China"),
    ("NRT","Narita International","Tokyo","Japan"),
    ("HND","Haneda Airport","Tokyo","Japan"),
    ("ICN","Incheon International","Seoul","South Korea"),
    ("PEK","Beijing Capital Intl","Beijing","China"),
    ("PVG","Shanghai Pudong Intl","Shanghai","China"),
    ("SYD","Sydney Kingsford Smith","Sydney","Australia"),
    ("MEL","Melbourne Airport","Melbourne","Australia"),
    ("DPS","Ngurah Rai Intl","Bali","Indonesia"),
    ("CGK","Soekarno-Hatta Intl","Jakarta","Indonesia"),
    ("LHR","Heathrow Airport","London","UK"),
    ("LGW","Gatwick Airport","London","UK"),
    ("CDG","Charles de Gaulle","Paris","France"),
    ("AMS","Amsterdam Schiphol","Amsterdam","Netherlands"),
    ("FRA","Frankfurt Airport","Frankfurt","Germany"),
    ("MUC","Munich Airport","Munich","Germany"),
    ("MAD","Adolfo Suarez Madrid","Madrid","Spain"),
    ("BCN","El Prat Airport","Barcelona","Spain"),
    ("FCO","Leonardo da Vinci Intl","Rome","Italy"),
    ("MXP","Malpensa Airport","Milan","Italy"),
    ("ZRH","Zurich Airport","Zurich","Switzerland"),
    ("VIE","Vienna International","Vienna","Austria"),
    ("IST","Istanbul Airport","Istanbul","Turkey"),
    ("DOH","Hamad International","Doha","Qatar"),
    ("KWI","Kuwait International","Kuwait City","Kuwait"),
    ("BAH","Bahrain International","Manama","Bahrain"),
    ("RUH","King Khalid Intl","Riyadh","Saudi Arabia"),
    ("JED","King Abdulaziz Intl","Jeddah","Saudi Arabia"),
    ("CAI","Cairo International","Cairo","Egypt"),
    ("CMB","Bandaranaike Intl","Colombo","Sri Lanka"),
    ("DAC","Hazrat Shahjalal Intl","Dhaka","Bangladesh"),
    ("KTM","Tribhuvan International","Kathmandu","Nepal"),
    ("JFK","John F. Kennedy Intl","New York","USA"),
    ("LAX","Los Angeles Intl","Los Angeles","USA"),
    ("ORD","O Hare International","Chicago","USA"),
    ("SFO","San Francisco Intl","San Francisco","USA"),
    ("MIA","Miami International","Miami","USA"),
    ("YYZ","Toronto Pearson Intl","Toronto","Canada"),
    ("YVR","Vancouver International","Vancouver","Canada"),
    ("GRU","Sao Paulo Guarulhos Intl","Sao Paulo","Brazil"),
    ("EZE","Ministro Pistarini","Buenos Aires","Argentina"),
    ("MEX","Benito Juarez Intl","Mexico City","Mexico"),
    ("JNB","O.R. Tambo International","Johannesburg","South Africa"),
    ("NBO","Jomo Kenyatta Intl","Nairobi","Kenya"),
    ("ADD","Addis Ababa Bole Intl","Addis Ababa","Ethiopia"),
    ("LOS","Murtala Muhammed Intl","Lagos","Nigeria"),
    ("MRU","Sir Seewoosagur Ram","Mauritius","Mauritius"),
    ("MLE","Velana International","Male","Maldives"),
    ("SEA","Seattle-Tacoma Intl","Seattle","USA"),
    ("BOS","Logan International","Boston","USA"),
    ("ATL","Hartsfield-Jackson","Atlanta","USA"),
    ("DFW","Dallas Fort Worth Intl","Dallas","USA"),
    ("DEN","Denver International","Denver","USA"),
    ("LAS","Harry Reid International","Las Vegas","USA"),
    ("PHX","Phoenix Sky Harbor","Phoenix","USA"),
    ("HNL","Daniel K. Inouye Intl","Honolulu","USA"),
]

def get_city(code):
    for a in AIRPORTS:
        if a[0] == code.upper().strip():
            return f"{a[2]}, {a[3]}"
    return code.upper()

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Outfit:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif;
    background-color: #080c18;
    color: #ddd8ce;
}
body::before {
    content:''; position:fixed; inset:0;
    background:
        radial-gradient(ellipse at 20% 30%, rgba(245,201,122,.06) 0%, transparent 55%),
        radial-gradient(ellipse at 80% 70%, rgba(126,212,160,.05) 0%, transparent 55%);
    pointer-events:none; z-index:0;
}
section[data-testid="stSidebar"] { background:#0d1225 !important; border-right:1px solid #1e2540 !important; }
section[data-testid="stSidebar"] * { font-family:'Outfit',sans-serif !important; }
.sidebar-divider { border:none; border-top:1px solid #1e2540; margin:1.2rem 0; }
.stat-row { display:flex; gap:.7rem; margin-bottom:.7rem; }
.stat-box { flex:1; background:#131829; border:1px solid #1e2540; border-radius:10px; padding:.75rem .5rem; text-align:center; }
.stat-box .val { font-size:1.3rem; font-weight:600; color:#f5c97a; line-height:1; }
.stat-box .lbl { font-size:.68rem; color:#5a607a; margin-top:.25rem; text-transform:uppercase; letter-spacing:.08em; }
.tip-card {
    background:linear-gradient(135deg,#131829 0%,#0f1422 100%);
    border:1px solid #1e2540; border-left:3px solid #f5c97a;
    border-radius:10px; padding:.85rem 1rem; margin-bottom:.6rem;
    font-size:.82rem; color:#9da3bc; line-height:1.55;
}
.badge { display:inline-block; background:rgba(245,201,122,.12); color:#f5c97a; border:1px solid rgba(245,201,122,.3); border-radius:50px; padding:.2rem .75rem; font-size:.75rem; font-weight:600; margin:.15rem; }
.hero-wrap { position:relative; border-radius:20px; overflow:hidden; margin-bottom:1.5rem; }
.hero-bg { position:absolute; inset:0; background-image:url('https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=1400&q=80'); background-size:cover; background-position:center 40%; filter:blur(7px) brightness(.3) saturate(1.4); transform:scale(1.06); }
.hero-overlay { position:absolute; inset:0; background:linear-gradient(180deg, rgba(8,12,24,.05) 0%, rgba(8,12,24,.5) 55%, rgba(8,12,24,.95) 100%); }
.hero-content { position:relative; z-index:2; text-align:center; padding:4.5rem 1rem 3rem; }
.hero-content h1 { font-family:'Cormorant Garamond',serif; font-size:4.2rem; color:#f5c97a; letter-spacing:.03em; line-height:1.1; margin-bottom:.4rem; text-shadow:0 4px 40px rgba(245,201,122,.35); }
.hero-content .sub { color:#b0aaa0; font-size:.95rem; letter-spacing:.1em; text-transform:uppercase; text-shadow:0 2px 12px rgba(0,0,0,.9); }
.hero-stats { display:flex; justify-content:center; gap:3rem; margin-top:2rem; }
.hero-stat { text-align:center; }
.hero-stat .hval { font-size:1.6rem; font-weight:700; color:#fff; text-shadow:0 2px 20px rgba(0,0,0,.7); }
.hero-stat .hlbl { font-size:.68rem; color:#8a8a9a; text-transform:uppercase; letter-spacing:.1em; margin-top:.15rem; }
.progress-track { background:#0d1225; border:1px solid #1e2540; border-radius:14px; padding:1.1rem 1.5rem; margin-bottom:1.5rem; }
.progress-steps { display:flex; align-items:flex-start; }
.ps-item { display:flex; flex-direction:column; align-items:center; flex:1; }
.ps-dot { width:38px; height:38px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:.85rem; font-weight:700; z-index:2; border:2px solid #1e2540; background:#131829; color:#5a607a; transition:all .4s ease; }
.ps-dot.idle   { background:#131829; border-color:#1e2540; color:#5a607a; }
.ps-dot.active { background:#f5c97a; border-color:#f5c97a; color:#0d1225; box-shadow:0 0 20px rgba(245,201,122,.55); animation:pulse-gold .9s infinite alternate; }
.ps-dot.done   { background:#7ed4a0; border-color:#7ed4a0; color:#0d1225; }
@keyframes pulse-gold { from{box-shadow:0 0 8px rgba(245,201,122,.4);}to{box-shadow:0 0 24px rgba(245,201,122,.85);} }
.ps-label { font-size:.65rem; margin-top:.4rem; letter-spacing:.07em; text-transform:uppercase; color:#5a607a; white-space:nowrap; }
.ps-label.active { color:#f5c97a; font-weight:600; }
.ps-label.done   { color:#7ed4a0; }
.ps-connector { flex:1; height:2px; background:#1e2540; margin:19px .2rem 0; border-radius:2px; overflow:hidden; position:relative; }
.ps-connector .fill { height:100%; width:0; border-radius:2px; transition:width .6s ease; }
.ps-connector.done  .fill { width:100%; background:linear-gradient(90deg,#7ed4a0,#5bc4a0); }
.ps-connector.active .fill { width:55%; background:linear-gradient(90deg,#f5c97a,rgba(245,201,122,.2)); animation:conn-pulse 1.3s ease infinite; }
@keyframes conn-pulse { 0%,100%{opacity:.5}50%{opacity:1} }
.ps-status { text-align:center; margin-top:.85rem; font-size:.83rem; color:#9da3bc; min-height:1.2em; }
.ps-status .highlight { color:#f5c97a; font-weight:600; }
.ps-status .green { color:#7ed4a0; font-weight:600; }
.section-label { font-size:.7rem; font-weight:600; letter-spacing:.14em; text-transform:uppercase; color:#f5c97a; margin-bottom:.4rem; margin-top:1.2rem; }
.stTextInput>div>div>input, .stSelectbox>div>div, .stNumberInput>div>div>input, .stTextArea textarea, .stDateInput>div>div>input { background:#131829 !important; color:#ddd8ce !important; border:1px solid #1e2540 !important; border-radius:8px !important; }
.stSlider>div { background:transparent !important; }
/* Only the generate button gets gold pill style */
.generate-wrap div[data-testid="stButton"] > button,

hr { border-color:#1e2540; }
.info-row { display:flex; gap:1rem; margin:1rem 0; flex-wrap:wrap; }
.info-chip { background:#131829; border:1px solid #1e2540; border-radius:10px; padding:.6rem 1rem; flex:1; min-width:120px; text-align:center; }
.info-chip .ic-icon { font-size:1.3rem; }
.info-chip .ic-val  { font-size:.9rem; font-weight:600; color:#e8e0d5; margin-top:.2rem; }
.info-chip .ic-lbl  { font-size:.68rem; color:#5a607a; text-transform:uppercase; letter-spacing:.07em; }
.map-strip { background:#0d1225; border:1px solid #1e2540; border-radius:14px; padding:1.2rem 1.5rem; display:flex; align-items:center; gap:1.2rem; margin-bottom:1rem; }
.map-strip .route-vis { flex:1; display:flex; align-items:center; gap:.5rem; }
.map-strip .airport { font-weight:700; color:#f5c97a; font-size:1.1rem; }
.map-strip .arrow { flex:1; border-top:2px dashed #1e2540; position:relative; }
.map-strip .arrow::after { content:'✈'; position:absolute; top:-10px; left:50%; transform:translateX(-50%); font-size:.9rem; color:#f5c97a; }
.dest-card { background:#131829; border:1px solid #1e2540; border-radius:14px; overflow:hidden; cursor:pointer; transition:transform .2s, border-color .2s; position:relative; }
.dest-card:hover { transform:translateY(-4px); border-color:#f5c97a55; }
.dest-card .dc-img { width:100%; height:110px; background:linear-gradient(135deg,#1a2040,#0d1225); display:flex; align-items:center; justify-content:center; font-size:2.6rem; }
.dest-card .dc-body { padding:.75rem .9rem; }
.dest-card .dc-name { font-weight:600; font-size:.9rem; color:#e8e0d5; }
.dest-card .dc-meta { font-size:.75rem; color:#5a607a; margin-top:.2rem; }
.dest-card .dc-tag { position:absolute; top:.6rem; right:.6rem; background:rgba(245,201,122,.15); color:#f5c97a; font-size:.68rem; font-weight:600; border-radius:50px; padding:.2rem .6rem; border:1px solid rgba(245,201,122,.3); }

/* Destination card buttons */
[data-testid="stButton"]:not(#generate-btn-wrap *) > button {
    background: #131829 !important;
    border: 1px solid #1e2540 !important;
    border-radius: 14px !important;
    color: #e8e0d5 !important;
    font-family: 'Outfit', sans-serif !important;
    font-size: 1.4rem !important;
    font-weight: 500 !important;
    height: 130px !important;
    width: 100% !important;
    margin: 0 0 .5rem 0 !important;
    padding: .5rem !important;
    transition: transform .2s, border-color .2s, background .2s !important;
    letter-spacing: 0 !important;
    line-height: 1.4 !important;
    white-space: pre-wrap !important;
}
[data-testid="stButton"]:not(#generate-btn-wrap *) > button:hover {
    transform: translateY(-4px) !important;
    border-color: rgba(245,201,122,.4) !important;
    background: #1a2040 !important;
}
.dest-card-overlay { position:relative; z-index:1; pointer-events:none; }
.dc-tag-abs { position:absolute; top:.5rem; right:.6rem; background:rgba(245,201,122,.15); color:#f5c97a; font-size:.68rem; font-weight:600; border-radius:50px; padding:.2rem .6rem; border:1px solid rgba(245,201,122,.3); }
.dc-img-sm { font-size:2rem; margin-bottom:.2rem; }
.dc-name-sm { font-weight:600; font-size:.88rem; color:#e8e0d5; }
.dc-meta-sm { font-size:.72rem; color:#5a607a; margin-top:.15rem; }
.flight-card { background:#131829; border:1px solid #1e2540; border-radius:14px; padding:1.4rem; text-align:center; transition:transform .2s, border-color .2s; margin-bottom:1rem; position:relative; overflow:hidden; }
.flight-card::before { content:''; position:absolute; top:0; left:0; right:0; height:3px; background:linear-gradient(90deg,#f5c97a,#7ed4a0); }
.flight-card:hover { transform:translateY(-4px); border-color:#2a3050; }
.flight-card h3 { color:#f5c97a; margin:.5rem 0; font-size:1rem; }
.flight-card .price { font-size:1.7rem; font-weight:700; color:#7ed4a0; }
.flight-card .meta { color:#5a607a; font-size:.82rem; margin:.2rem 0; }
.book-btn { display:inline-block; margin-top:.8rem; padding:.5rem 1.4rem; background:#f5c97a; color:#0d1225; font-weight:700; border-radius:50px; text-decoration:none; font-size:.85rem; }
.book-btn:hover { background:#f7d48e; }

/* Hotel section */
.hotel-input-box { background:#0d1225; border:1px solid #f5c97a44; border-radius:14px; padding:1.4rem 1.6rem; margin:1rem 0 1.5rem; border-left:3px solid #f5c97a; }
.hotel-input-box .hib-title { color:#f5c97a; font-size:.85rem; font-weight:600; letter-spacing:.08em; text-transform:uppercase; margin-bottom:.8rem; }
.hotel-info-box { background:#131829; border:1px solid #1e2540; border-radius:14px; padding:2rem 2.2rem; margin-top:1rem; line-height:1.85; font-size:.95rem; }

.itinerary-box { background:#131829; border:1px solid #1e2540; border-radius:14px; padding:2rem 2.2rem; margin-top:1rem; line-height:1.85; font-size:.95rem; }
.sec-header { display:flex; align-items:center; gap:.75rem; margin:2rem 0 1rem; }
.sec-header .line { flex:1; height:1px; background:#1e2540; }
.sec-header .title { font-family:'Cormorant Garamond',serif; font-size:1.5rem; color:#f5c97a; white-space:nowrap; }
.airport-dropdown { position:absolute; top:calc(100% + 4px); left:0; right:0; background:#131829; border:1px solid #2a3050; border-radius:10px; z-index:99999; max-height:230px; overflow-y:auto; box-shadow:0 16px 48px rgba(0,0,0,.7); pointer-events:auto; }
.airport-option { padding:.55rem .9rem; cursor:pointer; display:flex; align-items:center; gap:.75rem; border-bottom:1px solid #1a2040; }
.airport-option:last-child { border-bottom:none; }
.airport-option:hover { background:#1a2545; }
.ac-code { font-weight:700; color:#f5c97a; font-size:.9rem; min-width:40px; }
.ac-info .ac-name { font-size:.8rem; color:#9da3bc; }
.ac-info .ac-city { font-size:.72rem; color:#5a607a; }
</style>
""", unsafe_allow_html=True)

# ─── AIRPORT AUTOCOMPLETE ─────────────────────────────────────────────────────
airports_js = "[" + ",".join(
    f'{{c:"{a[0]}",n:"{a[1]}",ct:"{a[2]}",co:"{a[3]}"}}'
    for a in AIRPORTS
) + "]"

st.components.v1.html(f"""
<script>
(function(){{
const AP = {airports_js};
function buildDropdown(matches, onSelect) {{
    const dd = document.createElement('div');
    dd.className = 'airport-dropdown';
    matches.forEach(a => {{
        const opt = document.createElement('div');
        opt.className = 'airport-option';
        opt.innerHTML = '<span class="ac-code">'+a.c+'</span>'
            +'<div class="ac-info"><div class="ac-name">'+a.n+'</div>'
            +'<div class="ac-city">'+a.ct+', '+a.co+'</div></div>';
        opt.addEventListener('mousedown', function(e){{ e.preventDefault(); onSelect(a.c); }});
        dd.appendChild(opt);
    }});
    return dd;
}}
function attachAC(input) {{
    let dd = null;
    function removeDd(){{ if(dd){{ dd.remove(); dd=null; }} }}
    input.parentElement.style.position = 'relative';
    input.addEventListener('input', function(){{
        const q = this.value.trim().toUpperCase();
        removeDd();
        if(!q) return;
        const m = AP.filter(a=>
            a.c.startsWith(q)||a.ct.toUpperCase().startsWith(q)||a.n.toUpperCase().includes(q)
        ).slice(0,9);
        if(!m.length) return;
        dd = buildDropdown(m, function(code){{
            input.value = code;
            removeDd();
            input.dispatchEvent(new Event('input',{{bubbles:true}}));
            input.dispatchEvent(new Event('change',{{bubbles:true}}));
        }});
        input.parentElement.appendChild(dd);
    }});
    document.addEventListener('click', function(e){{
        if(!input.contains(e.target) && !(dd&&dd.contains(e.target))) removeDd();
    }});
}}
function init(){{
    const inputs = window.parent.document.querySelectorAll('[data-testid="stTextInput"] input');
    if(inputs.length >= 2){{
        if(!inputs[0].dataset.acAttached){{ inputs[0].dataset.acAttached='1'; attachAC(inputs[0]); }}
        if(!inputs[1].dataset.acAttached){{ inputs[1].dataset.acAttached='1'; attachAC(inputs[1]); }}
    }} else {{ setTimeout(init, 500); }}
}}
setTimeout(init, 900);
}})();
</script>
""", height=0)

# ─── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:1.2rem 0 .2rem">
        <div style="font-family:'Cormorant Garamond',serif;font-size:1.7rem;color:#f5c97a;letter-spacing:.04em">🌍 Travel Assistant</div>
        <div style="font-size:.72rem;color:#5a607a;letter-spacing:.1em;text-transform:uppercase;margin-top:.2rem">Personalize your journey</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('<hr class="sidebar-divider"/>', unsafe_allow_html=True)

    st.markdown("### Personalize Your Trip")
    st.markdown('<div class="section-label">💰 Budget Preference</div>', unsafe_allow_html=True)
    budget = st.radio("Budget", ["Economy", "Standard", "Luxury"], index=0, label_visibility="collapsed")

    st.markdown('<div class="section-label">✈️ Flight Class</div>', unsafe_allow_html=True)
    flight_class = st.radio("Flight Class", ["Economy", "Business", "First Class"], index=0, label_visibility="collapsed")

    st.markdown('<div class="section-label">🏨 Default Hotel Rating</div>', unsafe_allow_html=True)
    hotel_rating = st.selectbox("Hotel Rating",
        ["Any","⭐ 1 Star","⭐⭐ 2 Stars","⭐⭐⭐ 3 Stars","⭐⭐⭐⭐ 4 Stars","⭐⭐⭐⭐⭐ 5 Stars"],
        label_visibility="collapsed")

    st.markdown('<hr class="sidebar-divider"/>', unsafe_allow_html=True)
    st.markdown("### 🎒 Packing Checklist")
    packing_items = [
        ("👕","Clothes"),("👟","Comfortable Footwear"),("🕶️","Sunglasses & Sunscreen"),
        ("📖","Travel Guidebook"),("💊","Medications & First-Aid"),
        ("🔌","Chargers & Power Bank"),("🧴","Toiletries"),("📷","Camera"),
    ]
    checked_packing = []
    for icon, item in packing_items:
        default = item in ["Clothes","Comfortable Footwear","Medications & First-Aid"]
        if st.checkbox(f"{icon} {item}", value=default, key=f"pack_{item}"):
            checked_packing.append(item)
    packed_count = len(checked_packing)
    total_count  = len(packing_items)
    st.markdown(f"""
    <div style="margin:.4rem 0 .2rem">
        <div style="background:#1e2540;border-radius:50px;height:6px;overflow:hidden">
            <div style="background:linear-gradient(90deg,#f5c97a,#7ed4a0);width:{int(packed_count/total_count*100)}%;height:100%;border-radius:50px"></div>
        </div>
        <div style="font-size:.72rem;color:#5a607a;margin-top:.3rem">{packed_count}/{total_count} items packed</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<hr class="sidebar-divider"/>', unsafe_allow_html=True)
    st.markdown("### 🧭 Travel Essentials")
    essentials = [
        ("🛂","Check Visa Requirements"),("🛡️","Get Travel Insurance"),
        ("💱","Currency Exchange Rates"),("💉","Vaccination Records"),
        ("📋","Emergency Contacts"),("🔒","Scan / Copy Passport"),
    ]
    checked_essentials = []
    for icon, item in essentials:
        if st.checkbox(f"{icon} {item}", value=False, key=f"ess_{item}"):
            checked_essentials.append(item)
    ess_count = len(checked_essentials)
    ess_total = len(essentials)
    st.markdown(f"""
    <div style="margin:.4rem 0 .2rem">
        <div style="background:#1e2540;border-radius:50px;height:6px;overflow:hidden">
            <div style="background:linear-gradient(90deg,#7ed4a0,#5bc4a0);width:{int(ess_count/ess_total*100)}%;height:100%;border-radius:50px"></div>
        </div>
        <div style="font-size:.72rem;color:#5a607a;margin-top:.3rem">{ess_count}/{ess_total} essentials done</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<hr class="sidebar-divider"/>', unsafe_allow_html=True)
    st.markdown("### 🗺 Trip Summary")
    summary_placeholder = st.empty()

    st.markdown('<hr class="sidebar-divider"/>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center;color:#5a607a;font-size:.72rem;padding:.5rem 0">
        Powered by Gemini 2.5 Flash · SerpAPI<br/>
        <span style="color:#2a3050">PackBag © 2025</span>
    </div>
    """, unsafe_allow_html=True)

# ─── HERO ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-wrap">
    <div class="hero-bg"></div>
    <div class="hero-overlay"></div>
    <div class="hero-content">
        <h1>✈ PackBag Travel Planner</h1>
        <div class="sub">Your personalized AI itinerary — flights, hotels, activities &amp; more</div>
        <div class="hero-stats">
            <div class="hero-stat"><div class="hval">90+</div><div class="hlbl">Countries</div></div>
            <div class="hero-stat"><div class="hval">500+</div><div class="hlbl">Airports</div></div>
            <div class="hero-stat"><div class="hval">AI</div><div class="hlbl">Powered</div></div>
            <div class="hero-stat"><div class="hval">Live</div><div class="hlbl">Flight Data</div></div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── PROGRESS BAR ─────────────────────────────────────────────────────────────
STEP_ORDER = ["idle", "flights", "hotels", "research", "itinerary", "done"]
STEP_NAMES = ["flights", "hotels", "research", "itinerary", "done"]

if "progress_step" not in st.session_state:
    st.session_state.progress_step = "idle"

def get_dot_class(step_name):
    cur = STEP_ORDER.index(st.session_state.progress_step)
    idx = STEP_NAMES.index(step_name) + 1
    if cur > idx:  return "done"
    if cur == idx: return "active"
    return "idle"

def get_conn_class(after_step):
    cur = STEP_ORDER.index(st.session_state.progress_step)
    idx = STEP_NAMES.index(after_step) + 1
    if cur > idx:  return "done"
    if cur == idx: return "active"
    return ""

STATUS = {
    "idle":      "Fill in your trip details and hit <span class='highlight'>Generate</span> to begin",
    "flights":   "🔍 Searching live flight prices across airlines…",
    "hotels":    "🏨 Finding best hotels &amp; calculating distances to attractions…",
    "research":  "🔭 Researching top attractions &amp; activities…",
    "itinerary": "🗺 Crafting your distance-optimized day-by-day itinerary…",
    "done":      "<span class='green'>✅ Your travel plan is ready!</span> Bon voyage 🌍",
}

DOT_ICONS = {"idle":"—","active":"●","done":"✓"}
progress_placeholder = st.empty()

def render_progress(step):
    st.session_state.progress_step = step
    steps_html = ""
    for i, sn in enumerate(STEP_NAMES):
        dc = get_dot_class(sn)
        lc = get_conn_class(sn) if i < len(STEP_NAMES) - 1 else None
        icon = DOT_ICONS.get(dc, str(i+1))
        steps_html += f'<div class="ps-item"><div class="ps-dot {dc}">{icon}</div><div class="ps-label {dc}">{sn.capitalize()}</div></div>'
        if lc is not None:
            steps_html += f'<div class="ps-connector {lc}"><div class="fill"></div></div>'
    progress_placeholder.markdown(f"""
    <div class="progress-track">
        <div class="progress-steps">{steps_html}</div>
        <div class="ps-status">{STATUS[step]}</div>
    </div>
    """, unsafe_allow_html=True)

render_progress("idle")
st.markdown('<hr style="margin:.5rem 0 1.5rem;border-color:#1e2540"/>', unsafe_allow_html=True)

# ─── SESSION STATE DEFAULTS ───────────────────────────────────────────────────
if "dest_code" not in st.session_state:
    st.session_state.dest_code = "DEL"
if "dest_days" not in st.session_state:
    st.session_state.dest_days = 5
if "dest_theme" not in st.session_state:
    st.session_state.dest_theme = "💑 Couple Getaway"
if "dest_activities" not in st.session_state:
    st.session_state.dest_activities = "Sightseeing, local food, historical sites"

# ─── TRIP DETAILS ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="sec-header">
    <div class="line"></div><div class="title">✈ Trip Details</div><div class="line"></div>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    st.markdown('<div class="section-label">🛫 Departure Airport — type code or city</div>', unsafe_allow_html=True)
    source = st.text_input("Departure", "BOM", label_visibility="collapsed")
with col2:
    st.markdown('<div class="section-label">🛬 Destination Airport — type code or city</div>', unsafe_allow_html=True)
    destination = st.text_input(
        "Destination",
        value=st.session_state.dest_code,
        label_visibility="collapsed"
    )

# Keep dest_code in sync with whatever the user typed manually
st.session_state.dest_code = destination

src_city = get_city(source)
dst_city = get_city(destination)

st.markdown('<div class="section-label">🔄 Trip Type</div>', unsafe_allow_html=True)
trip_type = st.radio(
    "Trip Type",
    ["✈ One-way", "↩ Round Trip"],
    horizontal=True,
    index=1,
    label_visibility="collapsed"
)
is_round_trip = trip_type == "↩ Round Trip"
trip_label = "Round Trip ↩" if is_round_trip else "One-way →"

st.markdown(f"""
<div class="map-strip">
    <div class="route-vis">
        <div>
            <span class="airport">{source.upper()}</span>
            <div style="font-size:.72rem;color:#5a607a;margin-top:.1rem">{src_city}</div>
        </div>
        <div class="arrow"></div>
        <div style="text-align:right">
            <span class="airport">{destination.upper()}</span>
            <div style="font-size:.72rem;color:#5a607a;margin-top:.1rem">{dst_city}</div>
        </div>
    </div>
    <span style="color:#f5c97a;font-size:.8rem;white-space:nowrap;font-weight:600">{trip_label}</span>
</div>
""", unsafe_allow_html=True)

col3, col4 = st.columns(2)
with col3:
    st.markdown('<div class="section-label">📅 Departure Date</div>', unsafe_allow_html=True)
    departure_date = st.date_input("Start Date", label_visibility="collapsed")
with col4:
    st.markdown('<div class="section-label">🗓 Duration (days)</div>', unsafe_allow_html=True)
    num_days = st.slider("Days", 1, 14, st.session_state.dest_days, label_visibility="collapsed")

col5, col6 = st.columns(2)
with col5:
    st.markdown('<div class="section-label">👥 Number of Travellers</div>', unsafe_allow_html=True)
    num_people = st.number_input("Travellers", min_value=1, max_value=20, value=2, step=1, label_visibility="collapsed")

return_date = departure_date + timedelta(days=num_days)

st.markdown(f"""
<div class="info-row">
    <div class="info-chip"><div class="ic-icon">🛫</div><div class="ic-val">{departure_date.strftime("%d %b %Y")}</div><div class="ic-lbl">Departure</div></div>
    <div class="info-chip"><div class="ic-icon">🛬</div><div class="ic-val">{return_date.strftime("%d %b %Y")}</div><div class="ic-lbl">Return</div></div>
    <div class="info-chip"><div class="ic-icon">📅</div><div class="ic-val">{num_days} Days</div><div class="ic-lbl">Duration</div></div>
    <div class="info-chip"><div class="ic-icon">👥</div><div class="ic-val">{num_people} {'Person' if num_people == 1 else 'People'}</div><div class="ic-lbl">Travellers</div></div>
    <div class="info-chip"><div class="ic-icon">🌍</div><div class="ic-val">{source.upper()} → {destination.upper()}</div><div class="ic-lbl">Route</div></div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="sec-header" style="margin-top:1.5rem">
    <div class="line"></div><div class="title">🎯 Preferences</div><div class="line"></div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="section-label">Travel Theme</div>', unsafe_allow_html=True)
THEME_OPTIONS = ["💑 Couple Getaway","👨‍👩‍👧‍👦 Family Vacation","🏔️ Adventure Trip","🧳 Solo Exploration"]
travel_theme = st.selectbox("Theme", THEME_OPTIONS,
    index=THEME_OPTIONS.index(st.session_state.dest_theme) if st.session_state.dest_theme in THEME_OPTIONS else 0,
    label_visibility="collapsed")

st.markdown('<div class="section-label">Interests &amp; Activities</div>', unsafe_allow_html=True)
activity_preferences = st.text_area("Activities", value=st.session_state.dest_activities,
    label_visibility="collapsed", height=90)

acts = [a.strip() for a in activity_preferences.split(",") if a.strip()]
badges_html = "".join(f'<span class="badge">{a}</span>' for a in acts[:8])
if badges_html:
    st.markdown(f'<div style="margin:.4rem 0 .8rem">{badges_html}</div>', unsafe_allow_html=True)

# ─── HOTEL PREFERENCES ────────────────────────────────────────────────────────
st.markdown("""
<div class="sec-header" style="margin-top:1.5rem">
    <div class="line"></div><div class="title">🏨 Hotel Preferences</div><div class="line"></div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="section-label">🏨 Have you already booked a hotel?</div>', unsafe_allow_html=True)

hotel_already_booked = st.radio(
    "Hotel booked?",
    ["No, find me one", "Yes, I have a booking"],
    horizontal=True,
    label_visibility="collapsed"
)

STAR_OPTIONS = ["Any","⭐ 1 Star","⭐⭐ 2 Stars","⭐⭐⭐ 3 Stars","⭐⭐⭐⭐ 4 Stars","⭐⭐⭐⭐⭐ 5 Stars"]
hotel_name_input = ""
hotel_location_input = ""
hotel_stars_input = hotel_rating
hotel_location_pref = "City Centre / Central"

if hotel_already_booked == "Yes, I have a booking":
    col_h1, col_h2 = st.columns(2)
    with col_h1:
        st.markdown('<div class="section-label">🏷 Hotel Name</div>', unsafe_allow_html=True)
        hotel_name_input = st.text_input(
            "Hotel name", placeholder="e.g. The Taj Mahal Palace",
            label_visibility="collapsed", key="booked_hotel_name"
        )
    with col_h2:
        st.markdown('<div class="section-label">📍 Hotel Location / Area</div>', unsafe_allow_html=True)
        hotel_location_input = st.text_input(
            "Hotel location", placeholder="e.g. Colaba, Mumbai or Connaught Place, Delhi",
            label_visibility="collapsed", key="booked_hotel_location"
        )
else:
    col_h1, col_h2 = st.columns(2)
    with col_h1:
        st.markdown('<div class="section-label">⭐ Preferred Star Rating</div>', unsafe_allow_html=True)
        hotel_stars_input = st.selectbox(
            "Stars preference", STAR_OPTIONS,
            index=STAR_OPTIONS.index(hotel_rating) if hotel_rating in STAR_OPTIONS else 0,
            label_visibility="collapsed", key="find_stars"
        )
    with col_h2:
        st.markdown('<div class="section-label">📍 Location Preference</div>', unsafe_allow_html=True)
        hotel_location_pref = st.selectbox(
            "Location", ["City Centre / Central", "Near Airport", "Near Beach / Nature", "Near Tourist Spots", "No Preference"],
            label_visibility="collapsed", key="hotel_loc"
        )

# Sidebar summary
with summary_placeholder.container():
    hotel_display = hotel_name_input if (hotel_already_booked == "Yes, I have a booking" and hotel_name_input) else hotel_stars_input
    st.markdown(f"""
    <div class="stat-row">
        <div class="stat-box"><div class="val">{source.upper()}</div><div class="lbl">From</div></div>
        <div class="stat-box"><div class="val">{destination.upper()}</div><div class="lbl">To</div></div>
        <div class="stat-box"><div class="val">{num_days}d</div><div class="lbl">Days</div></div>
    </div>
    <div class="tip-card" style="margin-top:.3rem">
        <span style="color:#7ed4a0">📅</span> {departure_date.strftime("%d %b")} → {return_date.strftime("%d %b %Y")}<br/>
        <span style="color:#5a607a;font-size:.75rem">{travel_theme} · {budget} · {flight_class} · {num_people} {'person' if num_people == 1 else 'people'}</span><br/>
        <span style="color:#5a607a;font-size:.75rem">🏨 {hotel_display}</span>
    </div>
    <div class="tip-card" style="margin-top:.4rem">
        <div style="display:flex;justify-content:space-between">
            <span style="color:#f5c97a;font-size:.75rem;font-weight:600">🎒 Packing</span>
            <span style="color:#5a607a;font-size:.75rem">{packed_count}/{total_count}</span>
        </div>
        <div style="display:flex;justify-content:space-between;margin-top:.3rem">
            <span style="color:#7ed4a0;font-size:.75rem;font-weight:600">🧭 Essentials</span>
            <span style="color:#5a607a;font-size:.75rem">{ess_count}/{ess_total}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ─── DESTINATION INSPIRATION ──────────────────────────────────────────────────
st.markdown("""
<div class="sec-header" style="margin-top:1.5rem">
    <div class="line"></div><div class="title">🌏 Destination Inspiration</div><div class="line"></div>
</div>
""", unsafe_allow_html=True)

# Each entry: (icon, city, code, min_days, max_days, default_days, theme, activities)
dest_data = [
    ("🗼","Paris","CDG",7,10,8,"💑 Couple Getaway","Romance, museums, fine dining, wine tasting"),
    ("🏯","Tokyo","NRT",7,14,10,"🏔️ Adventure Trip","Street food, temples, anime, cherry blossoms"),
    ("🏖️","Bali","DPS",5,7,6,"💑 Couple Getaway","Beach, yoga, rice terraces, spa, surfing"),
    ("🕌","Dubai","DXB",4,6,5,"🧳 Solo Exploration","Shopping, desert safari, skyscrapers, luxury dining"),
    ("🗽","New York","JFK",5,8,6,"🧳 Solo Exploration","Broadway, museums, Central Park, food tours"),
    ("🏔️","Manali","KUU",4,6,5,"🏔️ Adventure Trip","Trekking, snow, river rafting, camping, adventure sports"),
]

dcols = st.columns(3)
for i, (icon, city, code, min_d, max_d, default_d, theme, activities) in enumerate(dest_data):
    with dcols[i % 3]:
        clicked = st.button(f"{icon} {city}", key=f"dest_{code}", use_container_width=True)
        if clicked:
            st.session_state.dest_code = code
            st.session_state.dest_days = default_d
            st.session_state.dest_theme = theme
            st.session_state.dest_activities = activities
            st.rerun()
        # Overlay card styling on top of the button
        dur_str = f"{min_d}–{max_d} days"
        vibe = activities.split(",")[0].strip()
        st.markdown(f"""
        <div class="dest-card-overlay" style="margin-top:-2.8rem;pointer-events:none">
            <div class="dc-img-sm">{icon}</div>
            <div class="dc-tag-abs">{code}</div>
            <div class="dc-body-sm">
                <div class="dc-name-sm">{city}</div>
                <div class="dc-meta-sm">⏱ {dur_str} &nbsp;·&nbsp; {vibe}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

# ─── HELPERS ──────────────────────────────────────────────────────────────────
def format_datetime(iso_string):
    try:
        dt = datetime.strptime(iso_string, "%Y-%m-%d %H:%M")
        return dt.strftime("%d %b %Y, %I:%M %p")
    except:
        return "N/A"

def fetch_flights(src, dest, dep_date, ret_date=None):
    params = {
        "engine":"google_flights",
        "departure_id":src, "arrival_id":dest,
        "outbound_date":str(dep_date),
        "currency":"INR", "hl":"en", "api_key":SERPAPI_KEY,
    }
    if ret_date:
        params["return_date"] = str(ret_date)
    return GoogleSearch(params).get_dict()

def extract_cheapest_flights(fd):
    return sorted(fd.get("best_flights",[]), key=lambda x: x.get("price",float("inf")))[:3]

# ─── AGENTS ───────────────────────────────────────────────────────────────────
researcher = Agent(
    name="Researcher",
    instructions=[
        "Research top attractions and activities for the destination.",
        "Match suggestions to the traveler's interests and travel theme.",
        "Include safety tips, best time to visit each spot, and cultural notes.",
        "Keep it concise — bullet points preferred.",
    ],
    model=Groq(id="llama-3.3-70b-versatile"),
    tools=[SerpApiTools(api_key=SERPAPI_KEY)],
)

hotel_finder = Agent(
    name="Hotel Finder",
    instructions=[
        "Make ONE search query only. Stop after first search.",
        "Use only the first 2 results. Ignore the rest.",
        "For each hotel - name, stars, price/night INR, area, 3 amenities only.",
        "Distance table: hotel to attractions (km + cab time). One line per attraction.",
        "Recommend ONE hotel. One sentence only.",
        "Total response must be under 400 words.",
    ],
    model=Groq(id="llama-3.3-70b-versatile"),
    num_history_messages=0,    
)

planner = Agent(
    name="Planner",
    instructions=[
        "Create a detailed day-by-day itinerary using the research and hotel distance info.",
        "Format each day: Day N (date) → Morning / Afternoon / Evening.",
        "Group geographically close attractions on the same day to minimize travel time.",
        "Start each day's plan from the hotel — mention travel time from hotel to first spot.",
        "Include estimated travel times between each attraction.",
        "Keep the tone friendly and practical.",
    ],
    model=Groq(id="llama-3.3-70b-versatile"),
)

# ─── GENERATE BUTTON ──────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;margin:2.5rem 0 1rem">
    <div style="display:inline-block;background:rgba(245,201,122,.07);border:1px solid rgba(245,201,122,.2);border-radius:50px;padding:.45rem 1.6rem;margin-bottom:.55rem">
        <span style="color:#f5c97a;font-size:.75rem;font-weight:600;letter-spacing:.14em;text-transform:uppercase">Ready to explore?</span>
    </div>
    <div style="color:#5a607a;font-size:.8rem">Your AI-powered itinerary crafted in seconds</div>
</div>
""", unsafe_allow_html=True)
col_b1, col_b2, col_b3 = st.columns([1, 2, 1])
with col_b2:
    generate = st.button("🚀 Generate My Travel Plan", key="generate_btn", use_container_width=True)

# JS: style the generate button directly by its key — CSS wrappers don't work across Streamlit's shadow DOM
st.components.v1.html("""
<script>
(function styleGenerateBtn() {
    function apply() {
        const btns = window.parent.document.querySelectorAll('button[data-testid="baseButton-secondary"]');
        btns.forEach(btn => {
            if (btn.innerText.includes('Generate')) {
                btn.style.cssText = `
                    background: linear-gradient(135deg, #f5c97a 0%, #f0b84e 100%) !important;
                    color: #0d1225 !important;
                    font-weight: 700 !important;
                    font-size: 1rem !important;
                    letter-spacing: .07em !important;
                    text-transform: uppercase !important;
                    border-radius: 50px !important;
                    border: none !important;
                    box-shadow: 0 4px 28px rgba(245,201,122,.45), 0 1px 6px rgba(0,0,0,.5) !important;
                    padding: .85rem 2.5rem !important;
                    height: auto !important;
                    width: 100% !important;
                    cursor: pointer !important;
                    transition: box-shadow .25s ease, transform .2s ease !important;
                `;
                btn.onmouseenter = () => {
                    btn.style.boxShadow = '0 8px 42px rgba(245,201,122,.7), 0 2px 10px rgba(0,0,0,.5)';
                    btn.style.transform = 'translateY(-2px)';
                    btn.style.background = 'linear-gradient(135deg, #f7d48e 0%, #f5c97a 100%)';
                };
                btn.onmouseleave = () => {
                    btn.style.boxShadow = '0 4px 28px rgba(245,201,122,.45), 0 1px 6px rgba(0,0,0,.5)';
                    btn.style.transform = 'translateY(0)';
                    btn.style.background = 'linear-gradient(135deg, #f5c97a 0%, #f0b84e 100%)';
                };
            }
        });
    }
    setTimeout(apply, 300);
    setTimeout(apply, 900);
    setTimeout(apply, 2000);
})();
</script>
""", height=0)

if generate:

    # Step 1 — Flights
    render_progress("flights")
    with st.spinner(""):
        flight_data = fetch_flights(
            source, destination, departure_date,
            ret_date=return_date if is_round_trip else None
        )
        cheapest_flights = extract_cheapest_flights(flight_data)

    st.markdown("""
    <div class="sec-header"><div class="line"></div><div class="title">✈ Flight Options</div><div class="line"></div></div>
    """, unsafe_allow_html=True)

    if cheapest_flights:
        fcols = st.columns(len(cheapest_flights))
        for idx, flight in enumerate(cheapest_flights):
            with fcols[idx]:
                fi = flight.get("flights",[{}])
                dep_ap = fi[0].get("departure_airport",{})
                arr_ap = fi[-1].get("arrival_airport",{})
                airline_name = fi[0].get("airline","Unknown Airline")
                airline_logo = flight.get("airline_logo","")
                price    = flight.get("price","N/A")
                duration = flight.get("total_duration","N/A")
                dep_time = format_datetime(dep_ap.get("time",""))
                arr_time = format_datetime(arr_ap.get("time",""))
                booking_link = "#"
                dep_token = flight.get("departure_token","")
                if dep_token:
                    try:
                        p = {"engine":"google_flights","departure_id":source,"arrival_id":destination,
                             "outbound_date":str(departure_date),
                             "currency":"INR","hl":"en","api_key":SERPAPI_KEY,"departure_token":dep_token}
                        if is_round_trip:
                            p["return_date"] = str(return_date)
                        tr = GoogleSearch(p).get_dict()
                        bt = tr.get("best_flights",[{}])[idx].get("booking_token","")
                        if bt: booking_link = f"https://www.google.com/travel/flights?tfs={bt}"
                    except: pass
                logo_html = f'<img src="{airline_logo}" width="70" style="margin-bottom:.4rem;border-radius:6px"/><br/>' if airline_logo else ""
                st.markdown(f"""
                <div class="flight-card">
                    {logo_html}
                    <h3>{airline_name}</h3>
                    <div class="meta">🛫 {dep_time}</div>
                    <div class="meta">🛬 {arr_time}</div>
                    <div class="meta">⏱ {duration} min</div>
                    <div class="price">₹{price:,}</div>
                    <a class="book-btn" href="{booking_link}" target="_blank">Book Now →</a>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.warning("No flights found. Try different dates or airport codes.")

    st.markdown("---")

    # Step 2 — Hotels
    render_progress("hotels")
    with st.spinner(""):
        if hotel_already_booked == "Yes, I have a booking" and hotel_name_input:
            location_hint = f"located in {hotel_location_input}" if hotel_location_input else f"in {dst_city}"
            hotel_prompt = (
                f"The traveler has already booked '{hotel_name_input}' {location_hint}. "
                f"Find the top tourist attractions in {dst_city} suited for a {travel_theme} trip with interests: {activity_preferences}. "
                f"Create a distance table showing the estimated km and travel time by cab from '{hotel_name_input}' ({location_hint}) to each attraction. "
                f"Group attractions by proximity to minimize daily travel. "
                f"Format: Distance Table → Proximity Groups → Time-saving tips."
            )
        elif hotel_already_booked == "Yes, I have a booking" and not hotel_name_input:
            hotel_prompt = (
                f"The traveler has a pre-booked hotel in {dst_city}. "
                f"List top attractions and estimate distances between them to help plan an efficient itinerary."
            )
        else:
            hotel_prompt = (
                f"Find the top 3 best {hotel_stars_input} hotels in {dst_city} ({hotel_location_pref}) for a {travel_theme} trip. Budget: {budget}. "
                f"The traveler enjoys: {activity_preferences}. "
                f"For each hotel: name, stars, price/night in INR, locality, 3 key amenities. "
                f"Then create a Distance Table showing estimated km and cab travel time from each hotel to the top 6 attractions in {dst_city}. "
                f"Finally, recommend the single best hotel that is most centrally located to minimize daily travel, with a clear reason why."
            )
        hotel_results = hotel_finder.run(hotel_prompt, stream=False)

    st.markdown("""
    <div class="sec-header"><div class="line"></div><div class="title">🏨 Hotels &amp; Distances</div><div class="line"></div></div>
    """, unsafe_allow_html=True)
    st.markdown(f'<div class="hotel-info-box">{hotel_results.content}</div>', unsafe_allow_html=True)

    st.markdown("---")

    # Step 3 — Research
    render_progress("research")
    with st.spinner(""):
        research_results = researcher.run(
            f"Research top attractions in {dst_city} for a {num_days}-day {travel_theme} trip. "
            f"Traveler enjoys: {activity_preferences}. Budget: {budget}.",
            stream=False
        )

    # Step 4 — Itinerary
    render_progress("itinerary")
    with st.spinner(""):
        if hotel_already_booked == "Yes, I have a booking":
            loc = f"in {hotel_location_input}" if hotel_location_input else f"in {dst_city}"
            hotel_context = f"The traveler is staying at: {hotel_name_input or 'their pre-booked hotel'} {loc}."
        else:
            hotel_context = f"Hotel preference: {hotel_stars_input}, {hotel_location_pref}. Use the recommended hotel from the hotel analysis."

        itinerary = planner.run(
            f"Create a {num_days}-day itinerary for a {travel_theme} trip to {dst_city}. "
            f"Start date: {departure_date}, End date: {return_date}. "
            f"Travelling with {num_people} {'person' if num_people == 1 else 'people'}. "
            f"Interests: {activity_preferences}. Budget: {budget}. Flight class: {flight_class}. "
            f"{hotel_context}\n\n"
            f"Hotel & distance analysis:\n{hotel_results.content}\n\n"
            f"Destination research:\n{research_results.content}\n\n"
            f"Important: Group geographically close attractions on the same day. "
            f"Mention travel time from hotel to first stop each morning. "
            f"Minimize backtracking across days.",
            stream=False
        )

    # Step 5 — Done
    render_progress("done")

    st.markdown("""
    <div class="sec-header"><div class="line"></div><div class="title">🗺 Your Itinerary</div><div class="line"></div></div>
    """, unsafe_allow_html=True)
    st.markdown(f'<div class="itinerary-box">{itinerary.content}</div>', unsafe_allow_html=True)
