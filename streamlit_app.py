import streamlit as st
import pandas as pd


def init_state() -> None:
    if "dataset" not in st.session_state:
        st.session_state["dataset"] = None
    if "dataset_name" not in st.session_state:
        st.session_state["dataset_name"] = ""


def nav() -> str:
    st.sidebar.title("RevLog")
    st.sidebar.caption("Reverse Logistics Platform (wireframe)")
    options = [
        "Dashboard",
        "Data Upload",
        "Data Exploration",
        "Returns Forecasting",
        "Returns Authorization (RMA)",
        "Inspection / Grading",
        "Disposition Decisions",
        "Routing & Re-stocking",
        "Refurbishment Scheduling",
        "Secondary Market / Resale",
        "Sustainability & ESG",
        "Customer Insights / RCA",
        "Settings",
        "About",
    ]
    return st.sidebar.radio("Navigate", options, index=0, key="nav_radio")


def page_dashboard() -> None:
    st.title("📊 Dashboard")
    col1, col2, col3 = st.columns(3)
    col1.metric("Return Rate", "–")
    col2.metric("Forecasted Returns (30d)", "–")
    col3.metric("ESG Impact Saved", "–")
    st.info("Upload data to populate metrics.")


def page_data_upload() -> None:
    st.title("📥 Data Upload")
    up = st.file_uploader("Upload CSV or Parquet", type=["csv", "parquet"]) 
    if up is not None:
        try:
            if up.name.lower().endswith(".csv"):
                df = pd.read_csv(up)
            else:
                df = pd.read_parquet(up)
            st.session_state["dataset"] = df
            st.session_state["dataset_name"] = up.name
            st.success(f"Loaded {up.name} with {len(df):,} rows")
        except Exception as e:
            st.error(f"Failed to load file: {e}")

    df = st.session_state.get("dataset")
    if df is not None:
        with st.expander("Preview", expanded=True):
            st.dataframe(df.head(200), use_container_width=True)


def page_data_exploration() -> None:
    st.title("🔎 Data Exploration")
    df = st.session_state.get("dataset")
    if df is None:
        st.warning("No dataset loaded. Use Data Upload.")
        return

    with st.expander("Schema & Summary", expanded=True):
        st.write("Shape:", df.shape)
        st.write(df.dtypes)
        st.dataframe(df.describe(include="all").transpose(), use_container_width=True)

    with st.expander("Quick Visuals"):
        numeric = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
        if numeric:
            col = st.selectbox("Numeric column", numeric)
            st.bar_chart(df[col].value_counts().head(50))
        else:
            st.info("No numeric columns detected.")


def page_returns_forecasting() -> None:
    st.title("📈 Returns Forecasting")
    st.info("Placeholder for forecasting configuration and results.")
    st.selectbox("Horizon", ["7 days", "30 days", "90 days"], index=1)
    st.multiselect("Segments", ["product_id", "category", "region", "channel"], default=["category"]) 
    st.button("Run Forecast")


def page_rma() -> None:
    st.title("✅ Returns Authorization (RMA)")
    st.info("Placeholder for decision thresholds, rules, and explainability.")
    st.slider("Approval threshold", 0.0, 1.0, 0.5, 0.01)
    st.checkbox("Enable fraud rules", value=True)


def page_inspection() -> None:
    st.title("🔍 Inspection / Grading")
    st.info("Placeholder for image upload and grading schema.")
    st.file_uploader("Upload images", type=["png", "jpg", "jpeg"], accept_multiple_files=True)
    st.selectbox("Grading schema", ["A/B/C", "A/B/C/D", "Custom"]) 


def page_disposition() -> None:
    st.title("♻️ Disposition Decisions")
    st.info("Placeholder for optimization objectives and constraints.")
    st.multiselect("Objectives", ["Margin", "Throughput", "ESG score"], default=["Margin"]) 
    st.multiselect("Constraints", ["SLA", "Capacity", "Budget"], default=["SLA", "Capacity"]) 


def page_routing() -> None:
    st.title("🚚 Routing & Re-stocking")
    st.info("Placeholder for routing solver configuration.")
    st.number_input("Vehicles", min_value=1, value=5)
    st.multiselect("Hubs", ["Hub A", "Hub B", "Hub C"], default=["Hub A"]) 


def page_refurb() -> None:
    st.title("🛠️ Refurbishment Scheduling")
    st.info("Placeholder for queue and work-center settings.")
    st.slider("WIP limit", 1, 100, 20)


def page_resale() -> None:
    st.title("🛒 Secondary Market / Resale")
    st.info("Placeholder for dynamic pricing and channels.")
    st.slider("Target sell-through days", 1, 120, 30)


def page_esg() -> None:
    st.title("🌱 Sustainability & ESG")
    st.info("Placeholder for impact calculators.")
    st.selectbox("Impact model", ["GHG v1", "Lifecycle v2"]) 


def page_insights() -> None:
    st.title("💬 Customer Insights / RCA")
    st.info("Placeholder for NLP clustering/classification.")
    st.text_area("Reason text")


def page_settings() -> None:
    st.title("⚙️ Settings")
    st.text_input("Project name", value=st.session_state.get("dataset_name", ""))
    st.selectbox("Theme", ["Light", "Dark"], index=0)


def page_about() -> None:
    st.title("ℹ️ About")
    st.write("Wireframe for the RevLog reverse logistics platform (Streamlit).")


def main() -> None:
    st.set_page_config(page_title="RevLog", page_icon="♻️", layout="wide")
    init_state()
    page = nav()

    if page == "Dashboard":
        page_dashboard()
    elif page == "Data Upload":
        page_data_upload()
    elif page == "Data Exploration":
        page_data_exploration()
    elif page == "Returns Forecasting":
        page_returns_forecasting()
    elif page == "Returns Authorization (RMA)":
        page_rma()
    elif page == "Inspection / Grading":
        page_inspection()
    elif page == "Disposition Decisions":
        page_disposition()
    elif page == "Routing & Re-stocking":
        page_routing()
    elif page == "Refurbishment Scheduling":
        page_refurb()
    elif page == "Secondary Market / Resale":
        page_resale()
    elif page == "Sustainability & ESG":
        page_esg()
    elif page == "Customer Insights / RCA":
        page_insights()
    elif page == "Settings":
        page_settings()
    elif page == "About":
        page_about()


if __name__ == "__main__":
    main()


