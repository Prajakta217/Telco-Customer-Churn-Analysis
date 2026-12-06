
import streamlit as st
import pandas as pd
import joblib
from pathlib import Path
import plotly.express as px

st.set_page_config(
    page_title="Telco Customer Churn Prediction",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).parent

@st.cache_resource
def load_model():
    return joblib.load(BASE_DIR / "telco_churn_model.pkl")

@st.cache_data
def load_data():
    possible_files = [
        BASE_DIR / "data" / "telco_churn_mysql_ready.csv",
        BASE_DIR / "telco_churn_mysql_ready.csv",
        BASE_DIR / "data" / "WA_Fn-UseC_-Telco-Customer-Churn.csv",
        BASE_DIR / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
    ]

    for file in possible_files:
        if file.exists():
            return pd.read_csv(file)

    return None

model = load_model()
data = load_data()

st.title("📊 Telco Customer Churn Analysis")
st.write(
    "Predict customer churn using machine learning and explore "
    "customer retention patterns through interactive analytics."
)
st.caption("Educational machine-learning project | Random Forest Classifier")

tab1, tab2 = st.tabs([
    "🔍 Churn Prediction",
    "📈 Churn Insights & Analytics"
])

# ---------------- TAB 1: PREDICTION ----------------

with tab1:

    with st.sidebar:
        st.header("About this app")
        st.write(
            "Enter customer details and select Predict churn "
            "to view the model's estimate."
        )
        st.info("A prediction is an estimate, not a guarantee.")

    st.subheader("Customer Profile")

    c1, c2, c3 = st.columns(3)

    with c1:
        gender = st.selectbox("Gender", ["Female", "Male"])
        senior = st.selectbox("Senior citizen", ["No", "Yes"])
        partner = st.selectbox("Has partner?", ["Yes", "No"])
        dependents = st.selectbox("Has dependents?", ["No", "Yes"])

    with c2:
        tenure = st.slider("Tenure (months)", 0, 72, 12)
        phone = st.selectbox("Phone service", ["Yes", "No"])
        multiple_lines = st.selectbox(
            "Multiple lines", ["No", "Yes", "No phone service"]
        )
        internet = st.selectbox(
            "Internet service", ["DSL", "Fiber optic", "No"]
        )

    with c3:
        contract = st.selectbox(
            "Contract", ["Month-to-month", "One year", "Two year"]
        )
        paperless = st.selectbox("Paperless billing", ["Yes", "No"])
        payment = st.selectbox(
            "Payment method",
            [
                "Electronic check",
                "Mailed check",
                "Bank transfer (automatic)",
                "Credit card (automatic)"
            ]
        )

    st.subheader("Services")

    s1, s2, s3 = st.columns(3)

    with s1:
        online_security = st.selectbox(
            "Online security", ["No", "Yes", "No internet service"]
        )
        online_backup = st.selectbox(
            "Online backup", ["No", "Yes", "No internet service"]
        )
        device_protection = st.selectbox(
            "Device protection", ["No", "Yes", "No internet service"]
        )

    with s2:
        tech_support = st.selectbox(
            "Tech support", ["No", "Yes", "No internet service"]
        )
        streaming_tv = st.selectbox(
            "Streaming TV", ["No", "Yes", "No internet service"]
        )
        streaming_movies = st.selectbox(
            "Streaming movies", ["No", "Yes", "No internet service"]
        )

    with s3:
        monthly_charges = st.number_input(
            "Monthly charges ($)",
            min_value=0.0,
            max_value=2000.0,
            value=70.0
        )
        total_charges = st.number_input(
            "Total charges ($)",
            min_value=0.0,
            max_value=100000.0,
            value=float(monthly_charges * max(tenure, 1))
        )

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
        probabilities = model.predict_proba(customer)[0]
        classes = list(model.classes_)

        churn_index = next(
            (i for i, value in enumerate(classes)
             if str(value).strip().lower() in ["1", "yes", "true"]),
            None
        )

        if churn_index is None:
            st.error("Could not identify the churn class in the model.")
        else:
            probability = float(probabilities[churn_index])

            left, right = st.columns(2)

            with left:
                if prediction == classes[churn_index]:
                    st.error("Prediction: Customer is likely to churn")
                else:
                    st.success("Prediction: Customer is likely to stay")

            with right:
                st.metric(
                    "Estimated churn probability",
                    f"{probability:.1%}"
                )
                st.progress(probability)

            if probability >= 0.65:
                st.warning("High estimated churn probability. Review this customer's service experience.")
            elif probability >= 0.35:
                st.info("Moderate estimated churn probability.")
            else:
                st.success("Low estimated churn probability.")

    with st.expander("View entered customer details"):
        st.dataframe(customer, use_container_width=True)


# ---------------- TAB 2: ANALYTICS ----------------

with tab2:

    st.header("Customer Churn Insights")

    if data is None:
        st.error(
            "Dataset not found. Please check that your original CSV "
            "is uploaded inside the repository's data folder."
        )
    elif "Churn" not in data.columns:
        st.error("The dataset must contain a column named 'Churn'.")
    else:

        df = data.copy()

        df["Churn"] = df["Churn"].astype(str).str.strip()

        total_customers = len(df)
        churned = (df["Churn"].str.lower() == "yes").sum()
        retained = total_customers - churned
        churn_rate = churned / total_customers * 100 if total_customers else 0

        m1, m2, m3, m4 = st.columns(4)

        m1.metric("Total Customers", f"{total_customers:,}")
        m2.metric("Churned Customers", f"{churned:,}")
        m3.metric("Retained Customers", f"{retained:,}")
        m4.metric("Churn Rate", f"{churn_rate:.2f}%")

        st.divider()

        st.subheader("1. Overall Churn Distribution")

        churn_counts = df["Churn"].value_counts().reset_index()
        churn_counts.columns = ["Churn", "Customers"]

        fig1 = px.pie(
            churn_counts,
            names="Churn",
            values="Customers",
            hole=0.45,
            title="Customers: Churned vs Retained"
        )
        st.plotly_chart(fig1, use_container_width=True)

        st.divider()

        st.subheader("2. Churn by Contract Type")

        if "Contract" in df.columns:
            contract_data = (
                df.groupby(["Contract", "Churn"])
                .size()
                .reset_index(name="Customers")
            )

            fig2 = px.bar(
                contract_data,
                x="Contract",
                y="Customers",
                color="Churn",
                barmode="group",
                title="Customer Churn Across Contract Types"
            )
            st.plotly_chart(fig2, use_container_width=True)

        st.divider()

        st.subheader("3. Churn by Tenure")

        if "tenure" in df.columns:
            fig3 = px.histogram(
                df,
                x="tenure",
                color="Churn",
                nbins=20,
                barmode="overlay",
                title="Customer Tenure Distribution"
            )
            st.plotly_chart(fig3, use_container_width=True)

        st.divider()

        st.subheader("4. Monthly Charges and Churn")

        if "MonthlyCharges" in df.columns:
            fig4 = px.box(
                df,
                x="Churn",
                y="MonthlyCharges",
                color="Churn",
                title="Monthly Charges by Churn Status"
            )
            st.plotly_chart(fig4, use_container_width=True)

        st.divider()

        st.subheader("5. Churn by Payment Method")

        if "PaymentMethod" in df.columns:
            payment_data = (
                df.groupby(["PaymentMethod", "Churn"])
                .size()
                .reset_index(name="Customers")
            )

            fig5 = px.bar(
                payment_data,
                x="PaymentMethod",
                y="Customers",
                color="Churn",
                barmode="group",
                title="Churn Across Payment Methods"
            )
            st.plotly_chart(fig5, use_container_width=True)

        st.divider()

        st.subheader("6. Churn by Internet Service")

        if "InternetService" in df.columns:
            internet_data = (
                df.groupby(["InternetService", "Churn"])
                .size()
                .reset_index(name="Customers")
            )

            fig6 = px.bar(
                internet_data,
                x="InternetService",
                y="Customers",
                color="Churn",
                barmode="group",
                title="Churn Across Internet Services"
            )
            st.plotly_chart(fig6, use_container_width=True)

        st.caption(
            "Insights are based on the supplied Telco customer dataset."
        )


st.divider()
st.caption(
    "Telco Customer Churn Analysis | Machine Learning & Data Analytics Project"
)
