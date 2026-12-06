import streamlit as st
import pandas as pd
import joblib
from pathlib import Path

st.set_page_config(page_title="Telco Customer Churn Prediction", page_icon="📊", layout="wide")

@st.cache_resource
def load_model():
    return joblib.load(Path(__file__).parent / "telco_churn_model.pkl")

model = load_model()

st.title("📊 Telco Customer Churn Prediction")
st.write("Estimate whether a telecom customer is likely to leave based on their service, contract, tenure and billing details.")
st.caption("Educational machine-learning project | Model: Random Forest Classifier")

with st.sidebar:
    st.header("About this app")
    st.write("Enter customer details and select **Predict churn** to view the model's estimate.")
    st.info("A prediction is an estimate, not a guarantee of customer behaviour.")

st.subheader("Customer profile")
c1, c2, c3 = st.columns(3)
with c1:
    gender = st.selectbox("Gender", ["Female", "Male"])
    senior = st.selectbox("Senior citizen", ["No", "Yes"])
    partner = st.selectbox("Has partner?", ["Yes", "No"])
    dependents = st.selectbox("Has dependents?", ["No", "Yes"])
with c2:
    tenure = st.slider("Tenure (months)", 0, 72, 12)
    phone = st.selectbox("Phone service", ["Yes", "No"])
    multiple_lines = st.selectbox("Multiple lines", ["No", "Yes", "No phone service"])
    internet = st.selectbox("Internet service", ["DSL", "Fiber optic", "No"])
with c3:
    contract = st.selectbox("Contract", ["Month-to-month", "One year", "Two year"])
    paperless = st.selectbox("Paperless billing", ["Yes", "No"])
    payment = st.selectbox("Payment method", ["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"])

st.subheader("Services")
s1, s2, s3 = st.columns(3)
with s1:
    online_security = st.selectbox("Online security", ["No", "Yes", "No internet service"])
    online_backup = st.selectbox("Online backup", ["No", "Yes", "No internet service"])
    device_protection = st.selectbox("Device protection", ["No", "Yes", "No internet service"])
with s2:
    tech_support = st.selectbox("Tech support", ["No", "Yes", "No internet service"])
    streaming_tv = st.selectbox("Streaming TV", ["No", "Yes", "No internet service"])
    streaming_movies = st.selectbox("Streaming movies", ["No", "Yes", "No internet service"])
with s3:
    monthly_charges = st.number_input("Monthly charges ($)", min_value=0.0, max_value=2000.0, value=70.0, step=1.0)
    total_charges = st.number_input("Total charges ($)", min_value=0.0, max_value=100000.0, value=float(monthly_charges * max(tenure, 1)), step=10.0)

# The training data encodes SeniorCitizen as 0/1.
customer = pd.DataFrame([{
    "gender": gender,
    "SeniorCitizen": 1 if senior == "Yes" else 0,
    "Partner": partner,
    "Dependents": dependents,
    "tenure": tenure,
    "PhoneService": phone,
    "MultipleLines": multiple_lines,
    "InternetService": internet,
    "OnlineSecurity": online_security,
    "OnlineBackup": online_backup,
    "DeviceProtection": device_protection,
    "TechSupport": tech_support,
    "StreamingTV": streaming_tv,
    "StreamingMovies": streaming_movies,
    "Contract": contract,
    "PaperlessBilling": paperless,
    "PaymentMethod": payment,
    "MonthlyCharges": monthly_charges,
    "TotalCharges": total_charges
}])

st.divider()
if st.button("🔍 Predict churn", type="primary", use_container_width=True):
    prediction = int(model.predict(customer)[0])
    probability = float(model.predict_proba(customer)[0][1])
    left, right = st.columns(2)
    with left:
        if prediction == 1:
            st.error("Prediction: Customer is likely to churn")
        else:
            st.success("Prediction: Customer is likely to stay")
    with right:
        st.metric("Estimated churn probability", f"{probability:.1%}")
        st.progress(probability)
    if probability >= 0.65:
        st.warning("This customer has a relatively high estimated churn probability. Consider reviewing their service experience and support needs.")
    elif probability >= 0.35:
        st.info("This customer has a moderate estimated churn probability.")
    else:
        st.success("This customer has a relatively low estimated churn probability.")

with st.expander("View the entered customer details"):
    st.dataframe(customer, use_container_width=True)

st.caption("Model trained on the supplied Telco churn dataset (7,043 customer records). Prediction quality may differ on new data.")
