import streamlit as st
import os
import time
import tempfile
import re
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="NEURAL OSINT | Intelligence Dashboard",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- THEME & CSS (RESTORED ORIGINAL) ----------------
st.markdown("""
    <style>
    .stApp { background-color: #05070a; color: #e0e0e0; }
    .bento-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 25px;
        margin-bottom: 20px;
        backdrop-filter: blur(10px);
        transition: transform 0.3s ease;
    }
    .bento-card:hover { border-color: #4F8BF9; transform: translateY(-5px); }
    .cyber-header {
        font-family: 'Courier New', monospace;
        color: #4F8BF9;
        text-shadow: 0 0 10px #4F8BF9;
        font-size: 42px;
        font-weight: 800;
        text-align: center;
        margin-bottom: 10px;
    }
    .glitch-text { color: #888; text-align: center; font-size: 14px; letter-spacing: 2px; }
    </style>
    """, unsafe_allow_html=True)

# ---------------- CORE LOGIC ----------------
def run_automated_pipeline(image_path):
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    # AUTO-DETECT ENVIRONMENT (Essential for Cloud Deployment)
    if os.name == 'nt':  # Windows Local
        service = Service(ChromeDriverManager().install())
    else:  # Linux / Streamlit Cloud
        chrome_options.binary_location = "/usr/bin/chromium"
        service = Service("/usr/bin/chromedriver")

    driver = webdriver.Chrome(service=service, options=chrome_options)
    wait = WebDriverWait(driver, 45) # Increased timeout for cloud stability
    
    results = {
        "metadata": [],
        "description": "Critical Analysis Failed: No data retrieved.",
        "geo_info": "Environmental Inference Failed.",
        "coords": None,
        "raw_geo": ""
    }

    try:
        # Phase 0: Pi7 Deep Metadata Extraction
        driver.get("https://image.pi7.org/photo-metadata-viewer")
        upload = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']")))
        upload.send_keys(image_path)
        time.sleep(10) 
        
        try:
            main_container = driver.find_element(By.ID, "metaeditorx")
            labels = main_container.find_elements(By.TAG_NAME, "label")
            lat, lon = "", ""
            for entry in labels:
                try:
                    name = entry.find_element(By.TAG_NAME, "span").text.strip()
                    val = entry.find_element(By.TAG_NAME, "input").get_attribute("value").strip()
                    if name and val:
                        results["metadata"].append({"Tag": name, "Value": val})
                        if "GPSLatitude" == name: lat = val
                        if "GPSLongitude" == name: lon = val
                except: continue
            if lat and lon: results["coords"] = f"{lat},{lon}"
        except: pass

        # Phase 1: AI Visual Intelligence
        driver.get("https://aiimagechecker.net/imagedetect")
        upload = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']")))
        upload.send_keys(image_path)
        results["description"] = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "div.whitespace-pre-wrap.font-mono"))).text

        # Phase 2: AI Geospatial Spy
        driver.get("https://aiimagechecker.net/geospy")
        upload = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']")))
        upload.send_keys(image_path)
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "div.bg-gray-50.rounded-lg.p-4.space-y-3")))
        time.sleep(3)
        results["raw_geo"] = driver.find_element(By.CSS_SELECTOR, "div.grid.grid-cols-1.md\\:grid-cols-2.gap-6").text
        
        if not results["coords"]:
            matches = re.findall(r"[-+]?\d*\.\d+|\d+", results["raw_geo"])
            if len(matches) >= 2: results["coords"] = f"{matches[0]},{matches[1]}"

    finally:
        driver.quit()
    return results

# ---------------- UI LAYOUT (RESTORED ORIGINAL) ----------------
st.markdown('<div class="cyber-header">NEURAL OSINT COMMAND</div>', unsafe_allow_html=True)
st.markdown('<div class="glitch-text">// STATUS: STANDBY // PIPELINE: READY // SOURCE: 0-DAY</div>', unsafe_allow_html=True)
st.divider()

left_col, right_col = st.columns([1, 2.5], gap="large")

with left_col:
    st.markdown('<div class="bento-card">', unsafe_allow_html=True)
    st.subheader("📡 Input Stream")
    uploaded_file = st.file_uploader("Select Target Asset...", type=["jpg", "jpeg", "png", "webp"])
    
    if uploaded_file:
        st.image(uploaded_file, use_container_width=True)
        analyze_btn = st.button("EXECUTE ANALYSIS", use_container_width=True, type="primary")
    st.markdown('</div>', unsafe_allow_html=True)

with right_col:
    if uploaded_file and analyze_btn:
        with st.status("Initializing automated pipeline...", expanded=True) as status:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
                tmp.write(uploaded_file.getvalue())
                tmp_path = tmp.name

            status.update(label="📡 Scoping Metadata Sources...")
            data = run_automated_pipeline(os.path.abspath(tmp_path))
            os.remove(tmp_path)
            status.update(label="ANALYSIS LOCKED", state="complete", expanded=False)

        m_col1, m_col2, m_col3 = st.columns(3)
        with m_col1: st.metric("Tags Extracted", len(data["metadata"]))
        with m_col2: st.metric("Confidentility", "TRUE")
        with m_col3: st.metric("Loc. Certainty", "High" if data["coords"] else "Inferring")

        st.markdown('<div class="bento-card">', unsafe_allow_html=True)
        st.markdown("### 📋 Primary Metadata Repository")
        if data["metadata"]:
            df = pd.DataFrame(data["metadata"])
            st.dataframe(df, use_container_width=True, height=300)
        else:
            st.error("ZERO METADATA DETECTED IN TARGET FILE")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="bento-card">', unsafe_allow_html=True)
        st.markdown("### 👁️ Visual Intelligence Output")
        st.code(data["description"], language="text")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="bento-card">', unsafe_allow_html=True)
        st.markdown("### 📍 Environmental & Geospatial Data")
        st.text(data["raw_geo"])
        
        if data["coords"]:
            st.divider()
            st.success(f"TARGET COORDINATES: {data['coords']}")
            maps_url = f"https://www.google.com/maps/search/?api=1&query={data['coords']}"
            st.link_button("🌐 INTERCEPT LOCATION ON MAP", maps_url)
        st.markdown('</div>', unsafe_allow_html=True)

    else:
        st.info("Awaiting input file... Initiate analysis to populate intelligence feed.")

st.sidebar.title("Configuration")
st.sidebar.info("Model: Gemini 3 Flash \nExecution: Selenium Headless\nTarget Date: 2026")