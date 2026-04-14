import streamlit as st
import numpy as np
import easyocr
from PIL import Image
import requests

# --- CONFIGURATION ---
st.set_page_config(page_title="NutriHealthAI", page_icon="🥗", layout="wide")

# --- PREMIUM CSS ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800&family=DM+Sans:wght@300;400;500;600&display=swap');

    :root {
        --green-deep:   #1a4731;
        --green-mid:    #2d7a4f;
        --green-light:  #52b788;
        --green-pale:   #d8f3dc;
        --cream:        #fefae0;
        --accent-gold:  #e9c46a;
        --red-soft:     #e63946;
        --yellow-soft:  #f4a261;
        --card-shadow:  0 8px 32px rgba(26,71,49,0.12);
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background: radial-gradient(ellipse at top left, #b7e4c7 0%, #d8f3dc 40%, #fefae0 100%);
        min-height: 100vh;
    }

    /* ── Animated Hero ── */
    .hero-wrap {
        text-align: center;
        padding: 2.5rem 0 0.5rem;
        animation: fadeSlideDown 0.8s ease both;
    }
    @keyframes fadeSlideDown {
        from { opacity:0; transform:translateY(-24px); }
        to   { opacity:1; transform:translateY(0); }
    }
    @keyframes fadeSlideUp {
        from { opacity:0; transform:translateY(24px); }
        to   { opacity:1; transform:translateY(0); }
    }
    @keyframes pulse-glow {
        0%, 100% { box-shadow: 0 0 0 0 rgba(45,122,79,0.4); }
        50%       { box-shadow: 0 0 0 14px rgba(45,122,79,0); }
    }
    @keyframes shimmer {
        0%   { background-position: -200% center; }
        100% { background-position: 200% center; }
    }
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50%       { transform: translateY(-8px); }
    }
    @keyframes spin-slow {
        from { transform: rotate(0deg); }
        to   { transform: rotate(360deg); }
    }
    @keyframes bounce-in {
        0%   { transform:scale(0.3); opacity:0; }
        50%  { transform:scale(1.08); }
        70%  { transform:scale(0.95); }
        100% { transform:scale(1); opacity:1; }
    }
    @keyframes ripple {
        0%   { transform:scale(1); opacity:0.7; }
        100% { transform:scale(2.5); opacity:0; }
    }

    .hero-badge {
        display: inline-block;
        background: var(--green-deep);
        color: var(--accent-gold);
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.18em;
        text-transform: uppercase;
        padding: 5px 18px;
        border-radius: 100px;
        margin-bottom: 14px;
        animation: pulse-glow 2.5s infinite;
    }
    .hero-title {
        font-family: 'Playfair Display', serif;
        font-size: clamp(2.8rem, 6vw, 5rem);
        font-weight: 800;
        color: var(--green-deep);
        line-height: 1.05;
        margin: 0 0 10px;
        letter-spacing: -1px;
        background: linear-gradient(90deg, #1a4731, #2d7a4f, #52b788, #1a4731);
        background-size: 200% auto;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: shimmer 4s linear infinite;
    }
    .hero-sub {
        color: #4a7c59;
        font-size: 1.1rem;
        font-weight: 400;
        animation: fadeSlideUp 1s ease 0.3s both;
    }

    /* ── Floating food emojis ── */
    .emoji-float {
        display: inline-block;
        font-size: 2rem;
        animation: float 3s ease-in-out infinite;
        margin: 0 8px;
    }
    .emoji-float:nth-child(2) { animation-delay:0.4s; }
    .emoji-float:nth-child(3) { animation-delay:0.8s; }
    .emoji-float:nth-child(4) { animation-delay:1.2s; }
    .emoji-float:nth-child(5) { animation-delay:1.6s; }
    .emoji-float:nth-child(6) { animation-delay:2.0s; }

    /* ── FIXED Stats Cards ── */
    .stat-card {
        background: white;
        border-radius: 18px;
        padding: 18px 12px;
        text-align: center;
        box-shadow: var(--card-shadow);
        border: 1.5px solid #b7e4c7;
        animation: bounce-in 0.6s cubic-bezier(.36,.07,.19,.97) both;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .stat-card:hover {
        transform: translateY(-5px) scale(1.04);
        box-shadow: 0 16px 40px rgba(26,71,49,0.18);
    }
    .stat-card:nth-child(1) { animation-delay:0.1s; }
    .stat-card:nth-child(2) { animation-delay:0.2s; }
    .stat-card:nth-child(3) { animation-delay:0.3s; }
    .stat-icon { font-size: 1.8rem; margin-bottom: 6px; }
    .stat-value {
        font-family: 'Playfair Display', serif;
        font-size: 1.8rem;
        font-weight: 800;
        color: var(--green-deep);
        line-height: 1;
    }
    .stat-label {
        font-size: 0.72rem;
        font-weight: 600;
        color: var(--green-mid);
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-top: 4px;
    }

    /* ── Upload Card ── */
    .upload-card {
        background: white;
        border-radius: 22px;
        padding: 28px;
        border: 1.5px solid #b7e4c7;
        box-shadow: var(--card-shadow);
        animation: fadeSlideUp 0.8s ease 0.2s both;
    }

    /* ── Scan Animation ── */
    .scan-ready {
        text-align:center;
        padding:60px 20px;
        background:white;
        border-radius:20px;
        border:2px dashed #b7e4c7;
        animation: fadeSlideUp 0.7s ease both;
    }
    .scan-icon {
        font-size:5rem;
        animation: float 2.5s ease-in-out infinite;
        display: block;
    }
    .scan-ripple {
        position: relative;
        display: inline-block;
    }
    .scan-ripple::before, .scan-ripple::after {
        content:'';
        position:absolute;
        inset:-10px;
        border-radius:50%;
        border:2px solid var(--green-light);
        animation: ripple 2s linear infinite;
    }
    .scan-ripple::after { animation-delay:1s; }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, var(--green-mid) 0%, var(--green-deep) 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 50px !important;
        font-family: 'DM Sans', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        padding: 0.65rem 2rem !important;
        letter-spacing: 0.04em !important;
        transition: all 0.25s ease !important;
        box-shadow: 0 4px 18px rgba(45,122,79,0.35) !important;
        width: 100%;
        animation: pulse-glow 3s infinite;
    }
    .stButton > button:hover {
        transform: translateY(-3px) scale(1.02) !important;
        box-shadow: 0 10px 32px rgba(45,122,79,0.5) !important;
    }

    /* ── Score Banner ── */
    .score-banner {
        background: linear-gradient(135deg, var(--green-deep), var(--green-mid));
        border-radius: 20px;
        padding: 28px 36px;
        color: white;
        text-align: center;
        box-shadow: var(--card-shadow);
        margin-bottom: 22px;
        animation: bounce-in 0.7s cubic-bezier(.36,.07,.19,.97) both;
    }
    .score-banner .score-num {
        font-family: 'Playfair Display', serif;
        font-size: 4.5rem;
        font-weight: 800;
        line-height: 1;
        color: var(--accent-gold);
        text-shadow: 0 4px 20px rgba(233,196,106,0.4);
    }
    .score-banner .score-label {
        font-size: 0.85rem;
        letter-spacing: 0.15em;
        text-transform: uppercase;
        opacity: 0.85;
        margin-top: 6px;
    }

    /* ── Result summary cards ── */
    .result-stat {
        background: white;
        border-radius: 16px;
        padding: 18px 12px;
        text-align: center;
        box-shadow: var(--card-shadow);
        animation: bounce-in 0.5s ease both;
    }
    .result-stat-val {
        font-family: 'Playfair Display', serif;
        font-size: 2.2rem;
        font-weight: 800;
        line-height: 1;
    }
    .result-stat-lbl {
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-top: 4px;
        color: #666;
    }

    /* ── Progress Bar ── */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, var(--green-light), var(--accent-gold)) !important;
        border-radius: 100px !important;
        transition: width 1.5s ease !important;
    }
    .stProgress > div > div {
        background: #d8f3dc !important;
        border-radius: 100px !important;
        height: 16px !important;
    }

    /* ── Ingredient Cards ── */
    .ingr-card {
        border-radius: 16px;
        padding: 16px 20px;
        margin-bottom: 10px;
        display: flex;
        align-items: flex-start;
        gap: 14px;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
        animation: fadeSlideUp 0.4s ease both;
    }
    .ingr-card:hover {
        transform: translateX(6px) scale(1.01);
        box-shadow: 0 6px 24px rgba(0,0,0,0.1);
    }
    .ingr-dot {
        width:14px; height:14px;
        border-radius:50%;
        margin-top:4px;
        flex-shrink:0;
        animation: pulse-glow 2s infinite;
    }
    .ingr-name {
        font-weight:700; font-size:1rem;
        color:#1a2e22; margin-bottom:3px;
    }
    .ingr-desc { font-size:0.85rem; color:#445; line-height:1.45; }
    .ingr-tag {
        display:inline-block;
        font-size:0.68rem; font-weight:700;
        letter-spacing:0.12em; text-transform:uppercase;
        padding:2px 10px; border-radius:100px;
        margin-left:8px; vertical-align:middle;
    }

    /* ── Fruit strip ── */
    .fruit-strip img {
        border-radius:18px; object-fit:cover;
        width:100%; height:140px;
        filter:saturate(1.1);
        transition:transform 0.3s ease, box-shadow 0.3s ease;
    }
    .fruit-strip img:hover {
        transform:translateY(-6px) scale(1.04);
        box-shadow:var(--card-shadow);
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] { background:var(--green-deep) !important; }
    [data-testid="stSidebar"] * { color:#d8f3dc !important; }
    [data-testid="stSidebar"] .stTextInput > div > div > input,
    [data-testid="stSidebar"] .stNumberInput > div > div > input,
    [data-testid="stSidebar"] .stSelectbox > div > div {
        background:rgba(255,255,255,0.1) !important;
        border:1px solid rgba(255,255,255,0.2) !important;
        border-radius:10px !important; color:white !important;
    }
    [data-testid="stSidebar"] .stButton > button {
        background:var(--accent-gold) !important;
        color:var(--green-deep) !important;
        box-shadow:none !important;
    }
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2 {
        color:var(--accent-gold) !important;
        font-family:'Playfair Display',serif !important;
    }

    hr { border-color:#b7e4c7 !important; margin:2rem 0 !important; }

    .section-heading {
        font-family:'Playfair Display',serif;
        font-size:1.6rem; font-weight:700;
        color:var(--green-deep); margin-bottom:16px;
    }

    [data-testid="stMetric"] {
        background:var(--green-pale);
        border-radius:14px; padding:14px 20px;
    }

    /* Loading spinner enhancement */
    .stSpinner > div { border-top-color: var(--green-mid) !important; }
    </style>
""", unsafe_allow_html=True)

# --- UTILITIES ---
@st.cache_resource
def load_ocr_reader():
    return easyocr.Reader(['en'])

# ════════════════════════════════════════════════
#  EXPANDED INGREDIENT DATABASE (100+)
# ════════════════════════════════════════════════
INGREDIENT_DB = {
    # ══ RED — Harmful ══════════════════════════════════════════════
    "refined flour":              {"impact":"Red",    "desc":"Maida: stripped of fiber, spikes blood sugar rapidly.",        "hindi":"मैदा: फाइबर रहित, ब्लड शुगर बढ़ाता है।",           "bad_for":["Diabetes","PCOS","PCOD"]},
    "maida":                      {"impact":"Red",    "desc":"High-GI refined flour, harmful to gut and metabolism.",        "hindi":"मैदा: उच्च जीआई, पाचन के लिए खराब।",               "bad_for":["Diabetes","PCOS","PCOD"]},
    "sugar":                      {"impact":"Red",    "desc":"Causes insulin spikes, weight gain, and inflammation.",        "hindi":"चीनी: इंसुलिन और वजन बढ़ाता है।",                  "bad_for":["Diabetes","PCOS","PCOD"]},
    "white sugar":                {"impact":"Red",    "desc":"Refined sugar with zero nutrients; empty calories.",           "hindi":"सफेद चीनी: खाली कैलोरी।",                          "bad_for":["Diabetes","PCOS"]},
    "brown sugar":                {"impact":"Red",    "desc":"Slightly less refined but still spikes blood glucose.",        "hindi":"ब्राउन शुगर: फिर भी ब्लड ग्लूकोज बढ़ाती है।",    "bad_for":["Diabetes"]},
    "invert sugar syrup":         {"impact":"Red",    "desc":"Liquid sugar entering bloodstream almost instantly.",          "hindi":"इनवर्ट शुगर सिरप: तुरंत शुगर बढ़ाता है।",          "bad_for":["Diabetes"]},
    "high fructose corn syrup":   {"impact":"Red",    "desc":"Highly processed sweetener strongly linked to obesity.",       "hindi":"हाई फ्रुक्टोज कॉर्न सिरप: मोटापे से जुड़ा।",      "bad_for":["Diabetes","PCOS"]},
    "glucose syrup":              {"impact":"Red",    "desc":"Concentrated sugar; very high glycemic index.",                "hindi":"ग्लूकोज सिरप: बहुत अधिक जीआई।",                   "bad_for":["Diabetes"]},
    "corn syrup":                 {"impact":"Red",    "desc":"Processed sweetener; drives fat storage.",                     "hindi":"कॉर्न सिरप: वसा संग्रहण बढ़ाता है।",              "bad_for":["Diabetes","PCOS"]},
    "palm oil":                   {"impact":"Red",    "desc":"High in saturated fats; raises LDL cholesterol.",              "hindi":"पाम तेल: संतृप्त वसा में उच्च।",                    "bad_for":[]},
    "partially hydrogenated oil": {"impact":"Red",    "desc":"Primary source of harmful trans fats.",                        "hindi":"आंशिक रूप से हाइड्रोजनेटेड तेल: ट्रांस फैट।",     "bad_for":["Diabetes"]},
    "hydrogenated oil":           {"impact":"Red",    "desc":"Contains harmful trans fats damaging to arteries.",            "hindi":"हाइड्रोजनेटेड तेल: हानिकारक ट्रांस फैट।",         "bad_for":["Diabetes"]},
    "vanaspati":                  {"impact":"Red",    "desc":"Partially hydrogenated; rich in artery-clogging trans fats.", "hindi":"वनस्पति घी: ट्रांस फैट से भरपूर।",                "bad_for":["Diabetes","PCOS"]},
    "trans fat":                  {"impact":"Red",    "desc":"Worst type of fat; dramatically raises bad cholesterol.",      "hindi":"ट्रांस फैट: सबसे खराब वसा।",                       "bad_for":["Diabetes","PCOS"]},
    "caffeine":                   {"impact":"Red",    "desc":"Stimulant; can hinder iron absorption and disrupt sleep.",     "hindi":"कैफीन: आयरन अवशोषण को रोक सकता है।",              "bad_for":["Anemia","PCOS"]},
    "phosphoric acid":            {"impact":"Red",    "desc":"Used in colas; weakens bones and tooth enamel.",               "hindi":"फास्फोरिक एसिड: हड्डियों को कमजोर करता है।",      "bad_for":["Anemia"]},
    "monosodium glutamate":       {"impact":"Red",    "desc":"MSG: flavor enhancer linked to headaches and metabolic issues.","hindi":"एमएसजी: सिरदर्द पैदा कर सकता है।",               "bad_for":["Thyroid"]},
    "msg":                        {"impact":"Red",    "desc":"Hidden glutamate; linked to metabolic and neurological issues.","hindi":"स्वाद बढ़ाने वाला एमएसजी।",                       "bad_for":["Thyroid"]},
    "hydrolyzed vegetable protein":{"impact":"Red",   "desc":"Hidden source of free glutamate (MSG equivalent).",            "hindi":"एमएसजी का छिपा स्रोत।",                            "bad_for":["Thyroid"]},
    "yeast extract":              {"impact":"Red",    "desc":"Contains free glutamates; can trigger sensitivities.",         "hindi":"यीस्ट एक्सट्रेक्ट: ग्लूटामेट का स्रोत।",          "bad_for":["Thyroid"]},
    "artificial flavor":          {"impact":"Red",    "desc":"Synthetic chemical additives to mimic natural taste.",         "hindi":"कृत्रिम स्वाद: रासायनिक योजक।",                    "bad_for":[]},
    "artificial colour":          {"impact":"Red",    "desc":"Synthetic dyes linked to hyperactivity and allergy.",          "hindi":"कृत्रिम रंग: अतिसक्रियता से जुड़े।",               "bad_for":[]},
    "artificial color":           {"impact":"Red",    "desc":"Synthetic dyes linked to hyperactivity and allergy.",          "hindi":"कृत्रिम रंग: एलर्जी का कारण।",                    "bad_for":[]},
    "sodium benzoate":            {"impact":"Red",    "desc":"Preservative E211; inflammatory and may harm DNA.",            "hindi":"सोडियम बेंजोएट: सूजन पैदा करने वाला।",            "bad_for":["PCOS"]},
    "potassium sorbate":          {"impact":"Red",    "desc":"Preservative; can cause skin and immune reactions.",           "hindi":"पोटेशियम सोर्बेट: प्रतिरक्षा प्रतिक्रिया।",        "bad_for":[]},
    "sodium nitrate":             {"impact":"Red",    "desc":"Meat preservative; forms carcinogenic nitrosamines.",          "hindi":"सोडियम नाइट्रेट: कार्सिनोजेनिक हो सकता है।",      "bad_for":[]},
    "sodium nitrite":             {"impact":"Red",    "desc":"Curing agent in processed meats; linked to cancer risk.",     "hindi":"सोडियम नाइट्राइट: कैंसर जोखिम।",                  "bad_for":[]},
    "nitrate":                    {"impact":"Red",    "desc":"Preservative that can form carcinogenic compounds.",           "hindi":"नाइट्रेट: कार्सिनोजेनिक हो सकता है।",             "bad_for":[]},
    "nitrite":                    {"impact":"Red",    "desc":"Curing salt in processed meats; cancer risk concern.",         "hindi":"नाइट्राइट: प्रोसेस्ड मांस में।",                   "bad_for":[]},
    "caramel color":              {"impact":"Red",    "desc":"Class III/IV caramel contains potentially carcinogenic 4-MEI.","hindi":"कैरमल कलर: संभावित कार्सिनोजेन।",                 "bad_for":[]},
    "bha":                        {"impact":"Red",    "desc":"Butylated hydroxyanisole; suspected carcinogen.",              "hindi":"बीएचए: संदिग्ध कार्सिनोजेन।",                      "bad_for":[]},
    "bht":                        {"impact":"Red",    "desc":"Synthetic antioxidant; possible hormone disruptor.",           "hindi":"बीएचटी: हार्मोन को प्रभावित कर सकता है।",          "bad_for":["PCOS","Thyroid"]},
    "potassium bromate":          {"impact":"Red",    "desc":"Banned in many countries; potentially carcinogenic bread additive.","hindi":"पोटेशियम ब्रोमेट: कई देशों में प्रतिबंधित।", "bad_for":[]},
    "saccharin":                  {"impact":"Red",    "desc":"Oldest artificial sweetener; controversial cancer concerns.",  "hindi":"सैकरीन: कृत्रिम मिठास।",                           "bad_for":["Diabetes"]},
    "aspartame":                  {"impact":"Red",    "desc":"Artificial sweetener; linked to neurological and metabolic issues.","hindi":"एस्पार्टेम: न्यूरोलॉजिकल समस्याओं से जुड़ा।","bad_for":["Thyroid"]},
    "acesulfame":                 {"impact":"Red",    "desc":"Artificial sweetener; may disrupt insulin response.",          "hindi":"एसेसल्फेम: इंसुलिन प्रतिक्रिया बाधित।",           "bad_for":["Diabetes"]},
    "sucralose":                  {"impact":"Red",    "desc":"Chlorinated sweetener; may alter gut microbiome.",             "hindi":"सुक्रालोज़: आंत के बैक्टीरिया को बदल सकता है।",  "bad_for":["Diabetes"]},
    "cyclamate":                  {"impact":"Red",    "desc":"Banned artificial sweetener in many countries.",               "hindi":"साइक्लामेट: कई देशों में प्रतिबंधित।",            "bad_for":["Diabetes"]},
    "tbhq":                       {"impact":"Red",    "desc":"Preservative linked to immune and neurological effects.",      "hindi":"टीबीएचक्यू: प्रतिरक्षा और न्यूरोलॉजिकल प्रभाव।","bad_for":[]},
    "propylene glycol":           {"impact":"Red",    "desc":"Food-grade antifreeze; can cause toxicity in large doses.",    "hindi":"प्रोपलीन ग्लाइकोल: बड़ी मात्रा में विषाक्त।",    "bad_for":[]},
    "red 40":                     {"impact":"Red",    "desc":"Synthetic red dye; linked to ADHD in children.",              "hindi":"रेड 40: एडीएचडी से जुड़ा सिंथेटिक डाई।",         "bad_for":[]},
    "yellow 5":                   {"impact":"Red",    "desc":"Tartrazine dye; causes hypersensitivity in some people.",      "hindi":"येलो 5: अतिसंवेदनशीलता का कारण।",                "bad_for":[]},
    "yellow 6":                   {"impact":"Red",    "desc":"Synthetic dye with suspected carcinogenic metabolites.",       "hindi":"येलो 6: संदिग्ध कार्सिनोजेनिक मेटाबोलाइट्स।",   "bad_for":[]},
    "blue 1":                     {"impact":"Red",    "desc":"Brilliant blue dye; potential allergen.",                      "hindi":"ब्लू 1: संभावित एलर्जेन।",                         "bad_for":[]},
    "erythrosine":                {"impact":"Red",    "desc":"Red dye E127; may affect thyroid function.",                   "hindi":"एरिथ्रोसिन: थायराइड को प्रभावित कर सकता है।",    "bad_for":["Thyroid"]},
    "sunset yellow":              {"impact":"Red",    "desc":"Synthetic yellow dye linked to hyperactivity.",                "hindi":"सनसेट येलो: अतिसक्रियता से जुड़ा।",               "bad_for":[]},
    "allura red":                 {"impact":"Red",    "desc":"Red food dye E129; linked to behavioral issues in children.", "hindi":"अल्लुरा रेड: बच्चों में व्यवहार संबंधी समस्याएं।","bad_for":[]},

    # ══ YELLOW — Moderate ══════════════════════════════════════════
    "vegetable oil":              {"impact":"Yellow", "desc":"Refined oils; omega-6 heavy; can promote inflammation.",       "hindi":"वनस्पति तेल: सूजन का कारण बन सकते हैं।",          "bad_for":["PCOS"]},
    "sunflower oil":              {"impact":"Yellow", "desc":"High in omega-6; inflammatory when used in excess.",           "hindi":"सूरजमुखी तेल: अधिक मात्रा में सूजन।",             "bad_for":["PCOS"]},
    "soybean oil":                {"impact":"Yellow", "desc":"Highly processed; high omega-6 to omega-3 ratio.",            "hindi":"सोयाबीन तेल: उच्च ओमेगा-6 अनुपात।",              "bad_for":["PCOS","Thyroid"]},
    "canola oil":                 {"impact":"Yellow", "desc":"Often GMO; processed at high heat, may oxidize.",             "hindi":"कैनोला तेल: अत्यधिक प्रोसेस्ड।",                  "bad_for":[]},
    "milk solids":                {"impact":"Yellow", "desc":"Dairy extract; can trigger hormones and acne in some.",       "hindi":"मिल्क सॉलिड्स: हार्मोन और मुंहासे बढ़ा सकता है।","bad_for":["PCOS","PCOD"]},
    "salt":                       {"impact":"Yellow", "desc":"High sodium intake raises blood pressure and water retention.","hindi":"नमक: उच्च सोडियम; रक्तचाप बढ़ाता है।",           "bad_for":["Thyroid"]},
    "iodized salt":               {"impact":"Yellow", "desc":"Provides iodine but excess sodium is harmful.",               "hindi":"आयोडीन युक्त नमक: अधिक सोडियम हानिकारक।",         "bad_for":["Thyroid"]},
    "leavening agents":           {"impact":"Yellow", "desc":"Baking soda/ammonium bicarbonate; processed rising agents.",  "hindi":"लीवनिंग एजेंट: प्रोसेस्ड सामग्री।",               "bad_for":[]},
    "baking soda":                {"impact":"Yellow", "desc":"Sodium bicarbonate; used for fluffiness.",                    "hindi":"बेकिंग सोडा: सोडियम बाइकार्बोनेट।",               "bad_for":["Thyroid"]},
    "baking powder":              {"impact":"Yellow", "desc":"Contains sodium and aluminum compounds.",                     "hindi":"बेकिंग पाउडर: सोडियम और एल्यूमीनियम।",           "bad_for":[]},
    "ammonium bicarbonate":       {"impact":"Yellow", "desc":"Raising agent used in biscuits and crackers.",                "hindi":"अमोनियम बाइकार्बोनेट: राइजिंग एजेंट।",            "bad_for":[]},
    "emulsifier":                 {"impact":"Yellow", "desc":"Keeps oil/water mixed; some affect gut flora balance.",       "hindi":"इमल्सीफायर: आंत के बैक्टीरिया को प्रभावित।",      "bad_for":[]},
    "soy lecithin":               {"impact":"Yellow", "desc":"Common emulsifier from soy; may affect thyroid/hormones.",   "hindi":"सोया से इमल्सीफायर: थायराइड पर असर।",            "bad_for":["Thyroid"]},
    "sunflower lecithin":         {"impact":"Yellow", "desc":"Better emulsifier option than soy; still processed.",        "hindi":"सूरजमुखी लेसिथिन: सोया से बेहतर विकल्प।",        "bad_for":[]},
    "citric acid":                {"impact":"Yellow", "desc":"Acidity regulator; can erode enamel and cause sensitivity.",  "hindi":"साइट्रिक एसिड: दांत के इनेमल को प्रभावित।",       "bad_for":[]},
    "acidity regulator":          {"impact":"Yellow", "desc":"Chemicals used to maintain pH; often phosphates.",           "hindi":"पीएच नियामक रसायन।",                               "bad_for":[]},
    "starch":                     {"impact":"Yellow", "desc":"Added carbohydrate used as filler or thickener.",             "hindi":"अतिरिक्त कार्बोहाइड्रेट/फिलर।",                   "bad_for":["Diabetes"]},
    "modified starch":            {"impact":"Yellow", "desc":"Chemically altered starch; may cause bloating.",             "hindi":"मॉडिफाइड स्टार्च: पेट फूलने का कारण।",           "bad_for":["Diabetes"]},
    "corn starch":                {"impact":"Yellow", "desc":"Refined carb with very high glycemic load.",                  "hindi":"कॉर्न स्टार्च: उच्च ग्लाइसेमिक लोड।",            "bad_for":["Diabetes"]},
    "tapioca starch":             {"impact":"Yellow", "desc":"Very high GI starch; little nutritional value.",             "hindi":"टैपिओका स्टार्च: उच्च जीआई।",                     "bad_for":["Diabetes"]},
    "dextrose":                   {"impact":"Yellow", "desc":"Simple sugar derived from corn; absorbed rapidly.",           "hindi":"डेक्स्ट्रोज: मकई से साधारण शर्करा।",              "bad_for":["Diabetes"]},
    "maltodextrin":               {"impact":"Yellow", "desc":"Processed carb with one of the highest glycemic indexes.",   "hindi":"माल्टोडेक्सट्रिन: उच्च जीआई प्रोसेस्ड कार्ब।",  "bad_for":["Diabetes"]},
    "fructose":                   {"impact":"Yellow", "desc":"Fruit sugar in excess causes liver fat accumulation.",        "hindi":"फ्रुक्टोज: अधिक मात्रा में यकृत वसा बढ़ाता है।", "bad_for":["Diabetes","PCOS"]},
    "cream":                      {"impact":"Yellow", "desc":"High in saturated fat; consume in moderation.",              "hindi":"क्रीम: संतृप्त वसा में उच्च।",                     "bad_for":["PCOS"]},
    "butter":                     {"impact":"Yellow", "desc":"Saturated fat; acceptable in strict moderation.",            "hindi":"बटर: संतृप्त वसा; सीमित ठीक।",                    "bad_for":[]},
    "carbonated water":           {"impact":"Yellow", "desc":"Fizzy water; may cause bloating and acid reflux.",           "hindi":"कार्बोनेटेड पानी: पेट फूलने का कारण।",            "bad_for":[]},
    "juice":                      {"impact":"Yellow", "desc":"May contain added sugar; lacks beneficial fiber.",            "hindi":"जूस: चीनी और फाइबर की कमी।",                      "bad_for":["Diabetes"]},
    "flavoring agents":           {"impact":"Yellow", "desc":"Processed agents to artificially enhance smell and taste.",   "hindi":"गंध और स्वाद बढ़ाने वाले एजेंट।",                 "bad_for":[]},
    "glazing agent":              {"impact":"Yellow", "desc":"Provides shiny coating; often petroleum-based wax.",         "hindi":"चमकदार कोटिंग देने वाला एजेंट।",                  "bad_for":[]},
    "anticaking agent":           {"impact":"Yellow", "desc":"Prevents clumping; often silica compounds.",                  "hindi":"एंटीकेकिंग एजेंट: सिलिका यौगिक।",                "bad_for":[]},
    "humectant":                  {"impact":"Yellow", "desc":"Retains moisture in food; usually glycerol-based.",           "hindi":"ह्यूमेक्टेंट: ग्लिसरॉल आधारित।",                  "bad_for":[]},
    "soy":                        {"impact":"Yellow", "desc":"Plant protein; may affect thyroid and hormonal balance.",     "hindi":"सोया: थायराइड/हार्मोन को प्रभावित।",              "bad_for":["Thyroid","PCOS"]},
    "condensed milk":             {"impact":"Yellow", "desc":"Very high sugar and saturated fat content.",                  "hindi":"कंडेंस्ड मिल्क: अत्यधिक चीनी और वसा।",           "bad_for":["Diabetes","PCOS"]},
    "cocoa powder":               {"impact":"Yellow", "desc":"Healthy antioxidants but often contains added sugar.",        "hindi":"कोको पाउडर: एंटीऑक्सीडेंट लेकिन चीनी भी।",      "bad_for":[]},
    "wheat starch":               {"impact":"Yellow", "desc":"Refined starch with moderate glycemic impact.",              "hindi":"गेहूं स्टार्च: मध्यम ग्लाइसेमिक प्रभाव।",        "bad_for":["Diabetes"]},
    "whey":                       {"impact":"Yellow", "desc":"Dairy protein; can spike insulin despite low glycemic index.","hindi":"व्हे: इंसुलिन स्पाइक कर सकता है।",              "bad_for":["PCOS"]},
    "casein":                     {"impact":"Yellow", "desc":"Slow-digesting dairy protein; may aggravate acne.",          "hindi":"केसीन: मुंहासे बढ़ा सकता है।",                    "bad_for":["PCOS","PCOD"]},

    # ══ GREEN — Healthy ════════════════════════════════════════════
    "wheat flour":                {"impact":"Green",  "desc":"Whole wheat is high in fiber and B vitamins.",                "hindi":"गेहूं का आटा: फाइबर और बी विटामिन।",              "bad_for":[]},
    "whole wheat":                {"impact":"Green",  "desc":"High dietary fiber; supports digestive and heart health.",    "hindi":"साबुत गेहूं: उच्च फाइबर, पाचन अच्छा।",           "bad_for":[]},
    "whole grain":                {"impact":"Green",  "desc":"Intact grain with bran and germ; nutrient-dense.",           "hindi":"साबुत अनाज: पोषक तत्वों से भरपूर।",              "bad_for":[]},
    "oats":                       {"impact":"Green",  "desc":"Beta-glucan fiber; excellent for heart and blood sugar.",     "hindi":"जई: हृदय और रक्त शर्करा के लिए उत्तम।",           "bad_for":[]},
    "rolled oats":                {"impact":"Green",  "desc":"Minimally processed oats; high beta-glucan fiber.",          "hindi":"रोल्ड ओट्स: उच्च बीटा-ग्लूकन फाइबर।",           "bad_for":[]},
    "quinoa":                     {"impact":"Green",  "desc":"Complete protein with all amino acids; gluten-free.",        "hindi":"क्विनोआ: सभी अमीनो एसिड के साथ पूर्ण प्रोटीन।", "bad_for":[]},
    "brown rice":                 {"impact":"Green",  "desc":"Whole grain rice with fiber; better than white rice.",       "hindi":"ब्राउन राइस: सफेद चावल से बेहतर।",              "bad_for":[]},
    "water":                      {"impact":"Green",  "desc":"Essential for all bodily functions and hydration.",          "hindi":"पानी: हाइड्रेशन के लिए आवश्यक।",                  "bad_for":[]},
    "fruit pulp":                 {"impact":"Green",  "desc":"Natural source of vitamins, minerals and dietary fiber.",    "hindi":"फलों का गूदा: विटामिन और फाइबर।",                 "bad_for":[]},
    "pulp":                       {"impact":"Green",  "desc":"Natural fruit pulp; retains nutrients and fiber.",           "hindi":"फलों का गूदा।",                                     "bad_for":[]},
    "ascorbic acid":              {"impact":"Green",  "desc":"Vitamin C; boosts immunity and enhances iron absorption.",   "hindi":"विटामिन सी: प्रतिरक्षा और आयरन अवशोषण।",         "bad_for":[]},
    "vitamin c":                  {"impact":"Green",  "desc":"Powerful antioxidant; essential for immune function.",       "hindi":"विटामिन सी: एंटीऑक्सीडेंट।",                      "bad_for":[]},
    "vitamin e":                  {"impact":"Green",  "desc":"Fat-soluble antioxidant; protects cell membranes.",          "hindi":"विटामिन ई: कोशिका झिल्ली की रक्षा।",             "bad_for":[]},
    "vitamin d":                  {"impact":"Green",  "desc":"Vital for bone health, immunity and mood regulation.",       "hindi":"विटामिन डी: हड्डी, प्रतिरक्षा और मूड के लिए।",  "bad_for":[]},
    "vitamin b12":                {"impact":"Green",  "desc":"Essential for nerve function and red blood cell formation.",  "hindi":"विटामिन बी12: नसों और रक्त कोशिकाओं के लिए।",   "bad_for":[]},
    "folic acid":                 {"impact":"Green",  "desc":"B-vitamin essential for cell growth and DNA synthesis.",     "hindi":"फोलिक एसिड: कोशिका वृद्धि के लिए आवश्यक।",      "bad_for":[]},
    "spices":                     {"impact":"Green",  "desc":"Natural flavors with anti-inflammatory and digestive benefits.","hindi":"मसाले: पाचन और सूजन-रोधी।",                   "bad_for":[]},
    "cocoa solids":               {"impact":"Green",  "desc":"Rich in flavonoids; supports heart and brain health.",       "hindi":"कोको सॉलिड्स: हृदय और मस्तिष्क के लिए।",        "bad_for":[]},
    "cocoa butter":               {"impact":"Green",  "desc":"Natural fat from cacao; rich in stearic acid.",              "hindi":"कोको बटर: प्राकृतिक स्वस्थ वसा।",                "bad_for":[]},
    "dark chocolate":             {"impact":"Green",  "desc":"70%+ dark chocolate; rich in antioxidants and minerals.",    "hindi":"डार्क चॉकलेट: एंटीऑक्सीडेंट और खनिज।",         "bad_for":[]},
    "potatoes":                   {"impact":"Green",  "desc":"Natural vegetable; good source of potassium and fiber.",     "hindi":"आलू: पोटेशियम का स्रोत।",                          "bad_for":[]},
    "natural flavor":             {"impact":"Green",  "desc":"Extracted from real food sources; safer than artificial.",   "hindi":"प्राकृतिक स्वाद: असली भोजन से।",                 "bad_for":[]},
    "olive oil":                  {"impact":"Green",  "desc":"Rich in healthy monounsaturated fats and polyphenols.",      "hindi":"जैतून का तेल: स्वस्थ वसा और पॉलीफेनॉल।",        "bad_for":[]},
    "coconut oil":                {"impact":"Green",  "desc":"Medium-chain triglycerides; better than refined oils.",      "hindi":"नारियल तेल: मध्यम-श्रृंखला ट्राइग्लिसराइड्स।",  "bad_for":[]},
    "nuts":                       {"impact":"Green",  "desc":"Healthy fats, protein, fiber and essential minerals.",       "hindi":"मेवे: स्वस्थ वसा, प्रोटीन और फाइबर।",            "bad_for":[]},
    "almonds":                    {"impact":"Green",  "desc":"Rich in Vitamin E, magnesium, calcium and healthy fats.",    "hindi":"बादाम: विटामिन ई और मैग्नीशियम।",                "bad_for":[]},
    "walnuts":                    {"impact":"Green",  "desc":"Highest omega-3 among nuts; great for brain health.",        "hindi":"अखरोट: ओमेगा-3 और मस्तिष्क स्वास्थ्य।",         "bad_for":[]},
    "cashews":                    {"impact":"Green",  "desc":"Rich in zinc, magnesium and healthy monounsaturated fats.",  "hindi":"काजू: जिंक और मैग्नीशियम से भरपूर।",             "bad_for":[]},
    "seeds":                      {"impact":"Green",  "desc":"Nutrient-dense; good source of omega-3 and minerals.",      "hindi":"बीज: ओमेगा-3 और खनिजों से भरपूर।",              "bad_for":[]},
    "flaxseed":                   {"impact":"Green",  "desc":"Richest plant source of omega-3 ALA; high in fiber.",        "hindi":"अलसी: ओमेगा-3 का सबसे अच्छा पौधा स्रोत।",      "bad_for":[]},
    "chia seeds":                 {"impact":"Green",  "desc":"High fiber, omega-3 and complete amino acid profile.",       "hindi":"चिया सीड्स: फाइबर और ओमेगा-3।",                 "bad_for":[]},
    "sunflower seeds":            {"impact":"Green",  "desc":"Rich in Vitamin E, selenium and healthy fats.",              "hindi":"सूरजमुखी के बीज: विटामिन ई और सेलेनियम।",       "bad_for":[]},
    "honey":                      {"impact":"Green",  "desc":"Natural sweetener with antioxidants and antimicrobial properties.","hindi":"शहद: एंटीऑक्सीडेंट और जीवाणुरोधी।",       "bad_for":["Diabetes"]},
    "turmeric":                   {"impact":"Green",  "desc":"Curcumin: potent anti-inflammatory and antioxidant spice.",  "hindi":"हल्दी: करक्यूमिन, सूजन-रोधी।",                   "bad_for":[]},
    "ginger":                     {"impact":"Green",  "desc":"Gingerol: anti-nausea, anti-inflammatory, aids digestion.",  "hindi":"अदरक: पाचन और सूजन-रोधी।",                       "bad_for":[]},
    "cinnamon":                   {"impact":"Green",  "desc":"Helps regulate blood sugar; antibacterial properties.",      "hindi":"दालचीनी: ब्लड शुगर नियंत्रण में मदद।",           "bad_for":[]},
    "cardamom":                   {"impact":"Green",  "desc":"Rich in antioxidants; aids digestion and freshens breath.",  "hindi":"इलायची: पाचन और एंटीऑक्सीडेंट।",                "bad_for":[]},
    "tomato":                     {"impact":"Green",  "desc":"Rich in lycopene; excellent for heart and prostate health.", "hindi":"टमाटर: लाइकोपीन; हृदय के लिए अच्छा।",            "bad_for":[]},
    "onion":                      {"impact":"Green",  "desc":"Quercetin antioxidant; supports immunity and heart health.", "hindi":"प्याज: क्वेरसेटिन एंटीऑक्सीडेंट।",              "bad_for":[]},
    "garlic":                     {"impact":"Green",  "desc":"Allicin: natural antibiotic; lowers cholesterol.",           "hindi":"लहसुन: एलिसिन; प्राकृतिक एंटीबायोटिक।",         "bad_for":[]},
    "milk":                       {"impact":"Green",  "desc":"Good source of calcium, protein and B vitamins.",            "hindi":"दूध: कैल्शियम और प्रोटीन।",                       "bad_for":["PCOS"]},
    "yogurt":                     {"impact":"Green",  "desc":"Probiotics for gut health; good calcium source.",            "hindi":"दही: प्रोबायोटिक्स और कैल्शियम।",                "bad_for":[]},
    "iron":                       {"impact":"Green",  "desc":"Essential mineral; prevents iron-deficiency anemia.",        "hindi":"आयरन: एनीमिया से बचाता है।",                      "bad_for":[]},
    "calcium":                    {"impact":"Green",  "desc":"Essential for strong bones, teeth and muscle function.",     "hindi":"कैल्शियम: हड्डियों की मजबूती।",                   "bad_for":[]},
    "magnesium":                  {"impact":"Green",  "desc":"Involved in 300+ enzyme reactions; reduces fatigue.",        "hindi":"मैग्नीशियम: 300+ एंजाइम प्रतिक्रियाओं में।",   "bad_for":[]},
    "zinc":                       {"impact":"Green",  "desc":"Immunity booster; essential for wound healing.",             "hindi":"जिंक: प्रतिरक्षा और घाव भरने के लिए।",           "bad_for":[]},
    "potassium":                  {"impact":"Green",  "desc":"Regulates blood pressure and heart rhythm.",                  "hindi":"पोटेशियम: रक्तचाप और हृदय लय नियंत्रण।",        "bad_for":[]},
    "protein":                    {"impact":"Green",  "desc":"Essential macronutrient for muscle growth and repair.",       "hindi":"प्रोटीन: मांसपेशियों के लिए जरूरी।",             "bad_for":[]},
    "fiber":                      {"impact":"Green",  "desc":"Dietary fiber; supports gut health and blood sugar control.", "hindi":"फाइबर: पाचन और रक्त शर्करा नियंत्रण।",          "bad_for":[]},
    "peas":                       {"impact":"Green",  "desc":"Plant protein with fiber; low glycemic index vegetable.",     "hindi":"मटर: पौधा प्रोटीन और फाइबर।",                    "bad_for":[]},
    "lentils":                    {"impact":"Green",  "desc":"Excellent plant protein and fiber; supports blood sugar.",   "hindi":"दाल: पौधा प्रोटीन और फाइबर।",                    "bad_for":[]},
    "chickpeas":                  {"impact":"Green",  "desc":"High protein and fiber; great for diabetes management.",     "hindi":"चने: प्रोटीन और फाइबर का उत्तम स्रोत।",         "bad_for":[]},
    "spinach":                    {"impact":"Green",  "desc":"Rich in iron, folate and lutein for eye health.",            "hindi":"पालक: आयरन, फोलेट और लुटेन।",                    "bad_for":[]},
    "carrot":                     {"impact":"Green",  "desc":"Rich in beta-carotene; excellent for vision and immunity.",  "hindi":"गाजर: बीटा-कैरोटीन; दृष्टि के लिए अच्छा।",     "bad_for":[]},
    "beetroot":                   {"impact":"Green",  "desc":"Natural nitrates; improves blood flow and exercise performance.","hindi":"चुकंदर: रक्त प्रवाह सुधारता है।",           "bad_for":[]},
    "banana":                     {"impact":"Green",  "desc":"Rich in potassium, B6 and natural energy.",                  "hindi":"केला: पोटेशियम और प्राकृतिक ऊर्जा।",            "bad_for":[]},
    "apple":                      {"impact":"Green",  "desc":"High in quercetin and pectin fiber; gut health booster.",   "hindi":"सेब: क्वेरसेटिन और पेक्टिन फाइबर।",             "bad_for":[]},
    "blueberries":                {"impact":"Green",  "desc":"Highest antioxidant fruit; great for brain and heart.",      "hindi":"ब्लूबेरी: उच्चतम एंटीऑक्सीडेंट।",               "bad_for":[]},
    "green tea extract":          {"impact":"Green",  "desc":"EGCG catechins; powerful antioxidant and metabolism booster.","hindi":"ग्रीन टी एक्सट्रैक्ट: शक्तिशाली एंटीऑक्सीडेंट।","bad_for":[]},
    "amla":                       {"impact":"Green",  "desc":"Indian gooseberry; highest natural Vitamin C source.",       "hindi":"आंवला: विटामिन सी का सर्वोच्च प्राकृतिक स्रोत।", "bad_for":[]},
    "moringa":                    {"impact":"Green",  "desc":"Superfood with 90+ nutrients and powerful anti-inflammatory.","hindi":"मोरिंगा: 90+ पोषक तत्व।",                        "bad_for":[]},
}

# ════════════════════════════════════════════════
#  TEXT LOCALIZATION
# ════════════════════════════════════════════════
TEXT = {
    "English": {
        "title": "NutriHealth", "title2": "AI",
        "tagline": "Scan your food label. Know what you're really eating.",
        "upload": "Upload Food Label Image",
        "analyze": "🔍 Analyse Ingredients",
        "score": "Health Score",
        "scanning": "Reading label with AI...",
        "no_ing": "No known ingredients detected. Try a clearer image.",
        "found": "Ingredients Found",
        "red_warn": "⚠️  Red ingredients are especially harmful for your selected condition.",
        "db_size": "Ingredient DB",
        "languages": "Languages",
        "ocr": "AI OCR",
    },
    "Hindi": {
        "title": "न्यूट्रिहेल्थ", "title2": "एआई",
        "tagline": "अपना फूड लेबल स्कैन करें। जानें आप वास्तव में क्या खा रहे हैं।",
        "upload": "फूड लेबल की फोटो अपलोड करें",
        "analyze": "🔍 सामग्री विश्लेषण",
        "score": "स्वास्थ्य स्कोर",
        "scanning": "AI से लेबल पढ़ा जा रहा है...",
        "no_ing": "कोई ज्ञात सामग्री नहीं मिली। स्पष्ट छवि आज़माएं।",
        "found": "मिली सामग्री",
        "red_warn": "⚠️  लाल सामग्री आपकी बीमारी के लिए विशेष रूप से हानिकारक है।",
        "db_size": "सामग्री डेटाबेस",
        "languages": "भाषाएँ",
        "ocr": "AI OCR",
    }
}

# ════════════════════════════════════════════════
#  SIDEBAR
# ════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 👤 User Profile")
    with st.expander("Update Personal Details", expanded=True):
        name  = st.text_input("Name", placeholder="Your name")
        age   = st.number_input("Age", min_value=1, max_value=120, value=21)
        email = st.text_input("Email ID", placeholder="example@health.com")
        if st.button("Update Profile"):
            st.success(f"✅ Profile updated for {name}!")
    st.divider()
    st.markdown("## ⚙️ Settings")
    lang    = st.radio("Language / भाषा", ["English", "Hindi"])
    disease = st.selectbox(
        "Lifestyle Condition",
        ["None", "Diabetes", "HyperThyroid", "PCOS", "PCOD", "Anemia"]
    )

t = TEXT[lang]

# ════════════════════════════════════════════════
#  HERO SECTION
# ════════════════════════════════════════════════
st.markdown(f"""
<div class="hero-wrap">
    <div class="hero-badge">🌿 AI-Powered Nutrition Scanner</div>
    <h1 class="hero-title">{t['title']} <span>{t['title2']}</span></h1>
    <p class="hero-sub">{t['tagline']}</p>
    <div style="margin-top:18px;">
        <span class="emoji-float">🍎</span>
        <span class="emoji-float">🥦</span>
        <span class="emoji-float">🫐</span>
        <span class="emoji-float">🥕</span>
        <span class="emoji-float">🍋</span>
        <span class="emoji-float">🥑</span>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── FIXED Stats Cards ──
db_size = len(INGREDIENT_DB)
st.markdown(f"""
<div style="display:grid; grid-template-columns:repeat(3,1fr); gap:16px; margin-bottom:24px;">
    <div class="stat-card">
        <div class="stat-icon">🗄️</div>
        <div class="stat-value">{db_size}+</div>
        <div class="stat-label">{t['db_size']}</div>
    </div>
    <div class="stat-card">
        <div class="stat-icon">🌐</div>
        <div class="stat-value">2</div>
        <div class="stat-label">{t['languages']}</div>
    </div>
    <div class="stat-card">
        <div class="stat-icon">⚡</div>
        <div class="stat-value">Live</div>
        <div class="stat-label">{t['ocr']}</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Decorative fruit strip ──
fruit_data = [
    ("https://images.unsplash.com/photo-1610832958506-aa56368176cf?w=400&h=200&fit=crop", "Fruits"),
    ("https://images.unsplash.com/photo-1550258987-190a2d41a8ba?w=400&h=200&fit=crop", "Veggies"),
    ("https://images.unsplash.com/photo-1490885578174-acda8905c2c6?w=400&h=200&fit=crop", "Nuts"),
    ("https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&h=200&fit=crop", "Berries"),
    ("https://images.unsplash.com/photo-1488459716781-31db52582fe9?w=400&h=200&fit=crop", "Greens"),
]
fcols = st.columns(5)
for i, (url, cap) in enumerate(fruit_data):
    with fcols[i]:
        st.image(url, use_container_width=True, caption=cap)

st.markdown("<hr>", unsafe_allow_html=True)

# ════════════════════════════════════════════════
#  MAIN SECTION
# ════════════════════════════════════════════════
col1, col2 = st.columns([1, 1.3], gap="large")

with col1:
    st.markdown("""
    <div class="scan-ready">
        <div class="scan-ripple" style="display:inline-block;">
            <span class="scan-icon">🥗</span>
        </div>
        <p style="color:#2d7a4f; font-weight:600; margin-top:20px; font-size:1.1rem;">
            Nutrition Scanner Ready
        </p>
        <p style="color:#4a7c59; font-size:0.85rem; margin-top:6px;">
            Upload a food label to get started
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Animated tip cards ──
    tips = [
        ("💡", "Clear, well-lit photos give the best OCR results"),
        ("📋", f"Database covers {db_size}+ real-world food ingredients"),
        ("🏥", "Results are personalised to your health condition"),
    ]
    for icon, tip in tips:
        st.markdown(f"""
        <div style="background:white; border-radius:14px; padding:12px 16px;
                    margin-bottom:10px; display:flex; gap:12px; align-items:center;
                    border-left:4px solid var(--green-light);
                    box-shadow:0 2px 10px rgba(0,0,0,0.06);
                    animation:fadeSlideUp 0.5s ease both;">
            <span style="font-size:1.4rem;">{icon}</span>
            <span style="font-size:0.88rem; color:#334; font-weight:500;">{tip}</span>
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.markdown('<p class="section-heading">📸 Scan Your Label</p>', unsafe_allow_html=True)
    img_file    = st.file_uploader(t['upload'], type=['jpg','png','jpeg'])
    camera_file = st.camera_input("📷 Or Take a Photo")

input_file = img_file if img_file else camera_file

# ════════════════════════════════════════════════
#  ANALYSIS ENGINE
# ════════════════════════════════════════════════
if input_file:
    image = Image.open(input_file)
    st.image(image, caption="Uploaded Label", width=380)
    st.markdown("<br>", unsafe_allow_html=True)

    if st.button(t['analyze']):
        with st.spinner(t['scanning']):
            reader   = load_ocr_reader()
            results  = reader.readtext(np.array(image))
            raw_text = " ".join([res[1].lower() for res in results])

            found = []
            score = 10

            for key, info in INGREDIENT_DB.items():
                if key in raw_text:
                    impact = info['impact']
                    if disease in info.get('bad_for', []):
                        impact = "Red"  # escalate for user's condition
                    desc = info['hindi'] if lang == "Hindi" else info['desc']
                    found.append({"name": key.title(), "impact": impact, "desc": desc})
                    if impact == "Red":      score -= 2
                    elif impact == "Yellow": score -= 1

        score = max(0, score)

        st.markdown("<hr>", unsafe_allow_html=True)

        # ── Score Banner ──
        emoji   = "😊" if score >= 7 else "😐" if score >= 4 else "😟"
        verdict = ("Healthy Choice" if score >= 7
                   else "Moderate — Consume Carefully" if score >= 4
                   else "Unhealthy — Avoid!")
        verdict_hi = ("स्वस्थ विकल्प" if score >= 7
                      else "सीमित मात्रा में लें" if score >= 4
                      else "अस्वास्थ्यकर — बचें!")

        st.markdown(f"""
        <div class="score-banner">
            <div class="score-num">{score}<span style="font-size:2rem;opacity:0.6">/10</span></div>
            <div class="score-label">
                {t['score']} &nbsp;{emoji}&nbsp;
                {verdict if lang == 'English' else verdict_hi}
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.progress(score * 10)
        st.markdown("<br>", unsafe_allow_html=True)

        if not found:
            st.warning(t['no_ing'])
        else:
            red_ct    = sum(1 for x in found if x['impact'] == "Red")
            yellow_ct = sum(1 for x in found if x['impact'] == "Yellow")
            green_ct  = sum(1 for x in found if x['impact'] == "Green")

            # ── Animated result summary ──
            st.markdown(f"""
            <div style="display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin-bottom:20px;">
                <div class="result-stat" style="border-top:4px solid #e63946;">
                    <div class="result-stat-val" style="color:#e63946;">{red_ct}</div>
                    <div class="result-stat-lbl">🔴 Harmful</div>
                </div>
                <div class="result-stat" style="border-top:4px solid #f4a261;">
                    <div class="result-stat-val" style="color:#f4a261;">{yellow_ct}</div>
                    <div class="result-stat-lbl">🟡 Moderate</div>
                </div>
                <div class="result-stat" style="border-top:4px solid #52b788;">
                    <div class="result-stat-val" style="color:#52b788;">{green_ct}</div>
                    <div class="result-stat-lbl">🟢 Healthy</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if disease != "None" and red_ct > 0:
                st.error(t['red_warn'])

            st.markdown(
                f'<p class="section-heading" style="margin-top:20px">{t["found"]} ({len(found)})</p>',
                unsafe_allow_html=True
            )

            for i, item in enumerate(found):
                if item['impact'] == "Red":
                    bg, border, dot = "#fff1f0", "#e63946", "#e63946"
                    tag_bg, tag_col = "#e63946", "white"
                elif item['impact'] == "Yellow":
                    bg, border, dot = "#fffbeb", "#f4a261", "#f4a261"
                    tag_bg, tag_col = "#f4a261", "white"
                else:
                    bg, border, dot = "#f0faf4", "#52b788", "#52b788"
                    tag_bg, tag_col = "#52b788", "white"

                delay = i * 0.06
                st.markdown(f"""
                <div class="ingr-card" style="background:{bg}; border-left:5px solid {border};
                             animation-delay:{delay}s;">
                    <div class="ingr-dot" style="background:{dot};"></div>
                    <div>
                        <div class="ingr-name">
                            {item['name']}
                            <span class="ingr-tag" style="background:{tag_bg}; color:{tag_col};">
                                {item['impact']}
                            </span>
                        </div>
                        <div class="ingr-desc">{item['desc']}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

# ════════════════════════════════════════════════
#  FOOTER
# ════════════════════════════════════════════════
st.markdown("<hr>", unsafe_allow_html=True)
st.markdown(f"""
<div style="text-align:center; color:#4a7c59; font-size:0.82rem; padding-bottom:20px;
            animation:fadeSlideUp 0.8s ease both;">
    🌿 <b>NutriHealth AI</b> · Built with EasyOCR + Streamlit ·
    {db_size}+ ingredients database ·
    <i>For informational purposes only. Consult a nutritionist for medical advice.</i>
</div>
""", unsafe_allow_html=True)