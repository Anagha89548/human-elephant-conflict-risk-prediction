

# ============================================================
# HUMAN-ELEPHANT CONFLICT RISK PREDICTION SYSTEM
# Complete Streamlit Dashboard
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import base64

from pathlib import Path
from streamlit_geolocation import streamlit_geolocation

# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

ASSET_DIR = BASE_DIR / "assets"

DATA_PATH = (
    BASE_DIR
    / "dataset"
    / "processed"
    / "human_elephant_conflict_location_features.csv"
)

# ============================================================
# 2. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Human-Elephant Conflict Risk Prediction",
    page_icon="🐘",
    layout="wide"
)

# ============================================================
# 3. LOAD DATASET
# ============================================================

@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)

df = load_data()

# ============================================================
# 4. BACKGROUND IMAGE CONFIGURATION
# ============================================================

background_images = {

    "default": {
        "image": "forest.jpg",
        "overlay": "rgba(220, 245, 225, 0.72)"
    },

    "high": {
        "image": "elephant_alert.jpg",
        "overlay": "rgba(220, 20, 20, 0.65)"
    },

    "moderate_high": {
        "image": "elephant_warning.jpg",
        "overlay": "rgba(255, 120, 0, 0.62)"
    },

    "moderate": {
        "image": "elephant_caution.jpg",
        "overlay": "rgba(255, 210, 0, 0.62)"
    },

    "low": {
        "image": "forest.jpg",
        "overlay": "rgba(30, 120, 45, 0.60)"
    }
}

# ============================================================
# 5. APPLY FULL WEBSITE BACKGROUND
# ============================================================

background_type = st.session_state.get(
    "background_type",
    "default"
)

background_info = background_images[background_type]

background_path = ASSET_DIR / background_info["image"]

overlay_color = background_info["overlay"]

if background_path.exists():

    with open(background_path, "rb") as image_file:

        encoded_image = base64.b64encode(
            image_file.read()
        ).decode()

    background_css = f"""
    <style>

    .stApp {{

        background-image:

        linear-gradient(
            {overlay_color},
            {overlay_color}
        ),

        url(
            "data:image/jpeg;base64,{encoded_image}"
        );

        background-size: cover;

        background-position: center center;

        background-repeat: no-repeat;

        background-attachment: fixed;

    }}

    </style>
    """

    st.markdown(
        background_css,
        unsafe_allow_html=True
    )

else:

    st.warning(
        f"Background image not found: {background_path.name}"
    )

# ============================================================
# 6. WEBSITE CSS DESIGN
# ============================================================

design_css = """

<style>

/* Main page */

.block-container {

    padding-top: 2rem;

    padding-bottom: 2rem;

}

/* Headings */

h1, h2, h3 {

    color: #174d2b;

    font-weight: 700;

}

/* Metric cards */

[data-testid="stMetric"] {

    background: rgba(235, 250, 238, 0.94);

    border: 1px solid #81c784;

    border-radius: 16px;

    padding: 22px;

    min-height: 120px;

    box-shadow: 0 4px 12px rgba(20,80,35,0.15);

    transition: all 0.3s ease;

}

/* Hover effect */

[data-testid="stMetric"]:hover {

    transform: translateY(-5px);

    box-shadow: 0 10px 22px rgba(20,80,35,0.25);

}

/* Metric text */

[data-testid="stMetricLabel"] {

    color: #205c35;

    font-weight: 600;

}

[data-testid="stMetricValue"] {

    color: #237a3b;

    font-weight: bold;

}

/* Buttons */

.stButton > button,
.stFormSubmitButton > button {

    background-color: #2e7d32;

    color: white;

    border: none;

    border-radius: 10px;

    padding: 10px 20px;

    font-weight: 600;

    transition: all 0.3s ease;

}

.stButton > button:hover,
.stFormSubmitButton > button:hover {

    background-color: #174d2b;

    color: white;

    transform: scale(1.02);

}

/* Expanders */

[data-testid="stExpander"] {

    background: rgba(255,255,255,0.92);

    border-radius: 12px;

}

/* Dividers */

hr {

    border-color: #a5d6a7;

}

</style>

"""

st.markdown(
    design_css,
    unsafe_allow_html=True
)

# ============================================================
# 7. WEBSITE HEADER
# ============================================================

st.title(
    "🐘 Human-Elephant Conflict Risk Prediction System"
)

st.caption(
    "Experimental demonstration using synthetic data only. "
    "Not intended for real-world wildlife warnings."
)

st.divider()

# ============================================================
# 8. GPS LOCATION DETECTION
# ============================================================

st.subheader(
    "📍 GPS-Based Location Detection"
)

st.write(
    "Get your current location or enter coordinates manually."
)

location = streamlit_geolocation()

gps_available = (

    location is not None

    and location.get("latitude") is not None

    and location.get("longitude") is not None

)

if gps_available:

    default_latitude = float(location["latitude"])

    default_longitude = float(location["longitude"])

    st.success(
        "GPS location retrieved successfully!"
    )

else:

    default_latitude = float(
        df["Latitude_demo_only"].median()
    )

    default_longitude = float(
        df["Longitude_demo_only"].median()
    )

    st.info(
        "GPS unavailable. Enter coordinates manually."
    )

# ============================================================
# 9. LOCATION INPUT FORM
# ============================================================

with st.form("location_analysis_form"):

    col1, col2 = st.columns(2)

    with col1:

        latitude = st.number_input(
            "Latitude",
            min_value=-90.0,
            max_value=90.0,
            value=default_latitude,
            format="%.6f"
        )

    with col2:

        longitude = st.number_input(
            "Longitude",
            min_value=-180.0,
            max_value=180.0,
            value=default_longitude,
            format="%.6f"
        )

    radius = st.number_input(
        "Search Radius (km)",
        min_value=0.1,
        max_value=30.0,
        value=1.0,
        step=0.1
    )

    analyze = st.form_submit_button(
        "🔍 Analyze Location",
        use_container_width=True
    )

# ============================================================
# 10. HAVERSINE DISTANCE FUNCTION
# ============================================================

def calculate_distance(lat1, lon1, lat2, lon2):

    lat1 = np.radians(lat1)

    lon1 = np.radians(lon1)

    lat2 = np.radians(lat2)

    lon2 = np.radians(lon2)

    dlat = lat2 - lat1

    dlon = lon2 - lon1

    a = (

        np.sin(dlat / 2) ** 2

        +

        np.cos(lat1)
        * np.cos(lat2)
        * np.sin(dlon / 2) ** 2

    )

    distance = (

        6371
        * 2
        * np.arcsin(np.sqrt(a))

    )

    return distance

# ============================================================
# 11. ANALYZE LOCATION
# ============================================================

if analyze:

    distances = calculate_distance(

        latitude,

        longitude,

        df["Latitude_demo_only"].to_numpy(),

        df["Longitude_demo_only"].to_numpy()

    )

    # Find nearby records

    nearby_mask = distances <= radius

    nearby_records = df.loc[
        nearby_mask
    ].copy()

    nearby_records["Distance_km"] = (
        distances[nearby_mask]
    )

    # Find nearby synthetic conflicts

    conflict_mask = (

        df["Conflict_Recorded_Synthetic"]
        .to_numpy() == 1

    )

    nearby_conflict_mask = (
        conflict_mask & nearby_mask
    )

    conflict_distances = distances[
        nearby_conflict_mask
    ]

    if len(conflict_distances) > 0:

        nearest_distance = float(
            conflict_distances.min()
        )

    else:

        nearest_distance = None

    # Determine risk category

    if nearest_distance is None:

        risk_type = "default"

        risk_level = "NO HISTORICAL RECORD"

        risk_color = "#2e7d32"

        risk_message = (
            "No synthetic historical conflict records "
            "were found within the selected radius."
        )

    elif nearest_distance < 1:

        risk_type = "high"

        risk_level = "HIGH RISK"

        risk_color = "#d32f2f"

        risk_message = (
            "A synthetic historical conflict record "
            "was found within one kilometre."
        )

    elif nearest_distance <= 3:

        risk_type = "moderate_high"

        risk_level = "MODERATE-HIGH RISK"

        risk_color = "#ef6c00"

        risk_message = (
            "A synthetic historical conflict record "
            "was found within three kilometres."
        )

    elif nearest_distance <= 5:

        risk_type = "moderate"

        risk_level = "MODERATE RISK"

        risk_color = "#f9a825"

        risk_message = (
            "A synthetic historical conflict record "
            "was found within five kilometres."
        )

    else:

        risk_type = "low"

        risk_level = "LOWER PROXIMITY"

        risk_color = "#2e7d32"

        risk_message = (
            "The nearest synthetic historical conflict "
            "record is more than five kilometres away."
        )

    # Save results in session state

    st.session_state["nearby_records"] = nearby_records

    st.session_state["nearest_distance"] = nearest_distance

    st.session_state["risk_type"] = risk_type

    st.session_state["risk_level"] = risk_level

    st.session_state["risk_color"] = risk_color

    st.session_state["risk_message"] = risk_message

    st.session_state["background_type"] = risk_type

    st.session_state["analysis_completed"] = True

    # Refresh to apply the selected background

    st.rerun()

# ============================================================
# 12. LOCATION RISK ASSESSMENT
# Display immediately below Analyze Location
# ============================================================

if st.session_state.get("analysis_completed", False):

    st.divider()

    st.subheader(
        "🚨 Location Risk Assessment"
    )

    risk_level = st.session_state["risk_level"]

    risk_color = st.session_state["risk_color"]

    risk_message = st.session_state["risk_message"]

    nearest_distance = st.session_state["nearest_distance"]

    if nearest_distance is not None:

        st.metric(
            "Nearest Historical Conflict Distance",
            f"{nearest_distance:.2f} km"
        )

    # Proper HTML risk card

    risk_html = f"""

    <div style="

        background-color: {risk_color};

        padding: 30px;

        border-radius: 18px;

        text-align: center;

        color: white;

        margin-top: 15px;

        box-shadow: 0 5px 20px rgba(0,0,0,0.18);

    ">

        <h2 style="

            color: white;

            font-size: 30px;

            margin-bottom: 15px;

        ">

            {risk_level}

        </h2>

        <p style="

            color: white;

            font-size: 17px;

        ">

            {risk_message}

        </p>

    </div>

    """

    # Use Streamlit HTML renderer instead of markdown

    st.html(risk_html)

# ============================================================
# 13. DATASET OVERVIEW
# ============================================================

st.divider()

st.subheader(
    "📊 Dataset Overview"
)

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Total Observations",
        f"{len(df):,}"
    )

with col2:

    st.metric(
        "Total Features",
        f"{df.shape[1]:,}"
    )

with col3:

    st.metric(
        "Recorded Synthetic Conflicts",
        f"{int(df['Conflict_Recorded_Synthetic'].sum()):,}"
    )

# ============================================================
# 14. ELEPHANT FAMILY IMAGE
# ============================================================

elephant_family_path = (
    ASSET_DIR / "elephant_family.jpg"
)

if elephant_family_path.exists():

    st.image(
        str(elephant_family_path),
        caption="Protecting Elephant Families and Their Natural Habitat",
        use_container_width=True
    )

# ============================================================
# 15. HISTORICAL LOCATION SUMMARY
# ============================================================

if st.session_state.get("analysis_completed", False):

    nearby_records = st.session_state["nearby_records"]

    st.divider()

    st.subheader(
        "📍 Historical Location Summary"
    )

    if not nearby_records.empty:

        total_records = len(nearby_records)

        conflict_records = int(
            nearby_records[
                "Conflict_Recorded_Synthetic"
            ].sum()
        )

        conflict_rate = (
            conflict_records / total_records
        ) * 100

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Nearby Observations",
                total_records
            )

        with col2:

            st.metric(
                "Recorded Conflicts",
                conflict_records
            )

        with col3:

            st.metric(
                "Historical Conflict Rate",
                f"{conflict_rate:.2f}%"
            )

        with st.expander(
            "View Nearby Historical Records"
        ):

            st.dataframe(
                nearby_records,
                use_container_width=True
            )

    else:

        st.info(
            "No synthetic historical records found "
            "within the selected search radius."
        )

    # ========================================================
    # 16. HISTORICAL CONFLICT GRAPH
    # ========================================================

    if not nearby_records.empty:

        st.divider()

        st.subheader(
            "📊 Nearby Historical Conflict Analysis"
        )

        nearby_counts = (

            nearby_records[
                "Conflict_Recorded_Synthetic"
            ]

            .value_counts()

            .reindex([0, 1], fill_value=0)

        )

        graph_df = pd.DataFrame({

            "Conflict Status": [
                "No Conflict",
                "Conflict"
            ],

            "Number of Records": nearby_counts.values

        })

        fig = px.bar(

            graph_df,

            x="Conflict Status",

            y="Number of Records",

            color="Conflict Status",

            color_discrete_map={

                "No Conflict": "#81c784",

                "Conflict": "#2e7d32"

            },

            text="Number of Records",

            title="Nearby Historical Conflict Distribution"

        )

        fig.update_layout(

            plot_bgcolor="rgba(255,255,255,0.90)",

            paper_bgcolor="rgba(255,255,255,0.0)",

            font_color="#205c35",

            showlegend=False

        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

# ============================================================
# 17. WEBSITE FOOTER
# ============================================================

st.divider()

footer_html = """

<div style="

    text-align: center;

    padding: 25px;

    color: #205c35;

    background: rgba(255,255,255,0.90);

    border-radius: 15px;

    margin-top: 20px;

">

    <h3 style="color: #205c35;">

        🌿 Protect Wildlife. Protect Nature. 🐘

    </h3>

    <p>

        Human-Elephant Conflict Risk Prediction System

    </p>

    <p>

        Explore the Forest and Stay Safe.

    </p>

</div>

"""

st.html(footer_html)
