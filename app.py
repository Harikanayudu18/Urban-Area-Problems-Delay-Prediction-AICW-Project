import streamlit as st
import pandas as pd
import pickle
# from PIL import Image

# PAGE CONFIG

st.set_page_config(page_title="Urban Problem Predictor", layout="wide")

st.title("🏙 Urban Area Problem Delay Predictor")

st.write("Predict delay, completion status and risk level for urban complaints.")


# LOAD MODELS

with open("best_reg_model.pkl", "rb") as f:
    reg_model = pickle.load(f)

with open("best_clf_model.pkl", "rb") as f:
    clf_model = pickle.load(f)

with open("scaler.pkl", "rb") as f:
    scaler = pickle.load(f)

with open("X_columns.pkl", "rb") as f:
    X_columns = pickle.load(f)

# PROBLEM IMAGES

# problem_images = {
#     "Road Damage": "https://cdn.pixabay.com/photo/2017/08/07/10/43/road-2602383_1280.jpg",
#     "Water Leakage": "https://cdn.pixabay.com/photo/2017/03/01/21/23/water-2104910_1280.jpg",
#     "Garbage Issue": "https://cdn.pixabay.com/photo/2016/11/29/04/17/garbage-1869716_1280.jpg",
#     "Street Light": "https://cdn.pixabay.com/photo/2016/11/29/02/04/street-light-1867182_1280.jpg"
# }

# USER INPUT
col1, col2 = st.columns(2)

with col1:
    location = st.selectbox("📍 Select Location",
                            ["Madhapur", "Gachibowli", "Kukatpally",
                             "Banjara Hills", "Secunderabad"])

    problem_type = st.selectbox("🛠 Select Problem Type",
                                ["Road Damage", "Water Leakage",
                                 "Garbage Issue", "Street Light"])

    priority = st.selectbox("⚠ Priority", ["Low", "Medium", "High"])

with col2:
    citizen_rate = st.slider("⭐ Citizen Rating", 1.0, 5.0, 3.0)
    estimated_cost = st.number_input("💰 Estimated Cost", 1000, 100000, 5000)
    reports = st.number_input("📢 Number of Reports", 1, 500, 5)
    hour = st.slider("🕒 Hour of Day", 0, 23, 12)

# Show related image
# st.image(problem_images[problem_type], width=600)

# PREDICTION
if st.button("🚀 Predict"):

    input_data = pd.DataFrame([{
        "Location": location,
        "Problem_Type": problem_type,
        "Priority": priority,
        "Citizen_Rate": citizen_rate,
        "Estimated_Cost": estimated_cost,
        "Number_of_Reports": reports,
        "Hour_of_Day": hour
    }])

    input_encoded = pd.get_dummies(input_data)
    input_encoded = input_encoded.reindex(columns=X_columns, fill_value=0)
    input_scaled = scaler.transform(input_encoded)

    predicted_delay = reg_model.predict(input_scaled)[0]
    predicted_completion = clf_model.predict(input_scaled)[0]
    completion_prob = clf_model.predict_proba(input_scaled)[0][1]

    # Risk Logic
    if completion_prob < 0.5 or predicted_delay > 20:
        risk = "High"
        color = "red"
    elif predicted_delay > 10:
        risk = "Medium"
        color = "orange"
    else:
        risk = "Low"
        color = "green"

    completion_text = "Yes" if predicted_completion == 1 else "No"
    # OUTPUT DISPLAY
    st.subheader("📊 Prediction Result")

    st.markdown(f"""
    ### 📍 Location: {location}
    ### 🛠 Problem Type: {problem_type}
    ### ⏳ Predicted Delay (Days): {round(predicted_delay,2)}
    ### ✅ Predicted Completion: {completion_text}
    ### 📈 Completion Probability: {round(completion_prob,2)}
    ### 🚨 Risk Level: <span style='color:{color}; font-size:22px'>{risk}</span>
    """, unsafe_allow_html=True)
