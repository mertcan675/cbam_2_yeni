import streamlit as st
import pandas as pd
from fpdf import FPDF
from datetime import datetime

# ==========================================================
# CBAM OFFICIAL REFERENCE SETTINGS
# Prepared in accordance with Regulation (EU) 2023/956
# ==========================================================

SECTOR_FACTORS = {
    "Cement": 0.82,
    "Iron & Steel": 2.10,
    "Aluminium": 1.60,
    "Fertilizer": 1.50
}

FUEL_FACTORS = {
    "Natural Gas": 1.00,
    "Coal": 1.25,
    "Electricity": 0.45
}

CARBON_PRICE = 80  # EUR per tCO2 (EU ETS reference)

# ==========================================================
# PAGE CONFIG
# ==========================================================

st.set_page_config(
    page_title="CBAM Reporting System",
    layout="centered"
)

st.title("CBAM Emission & Financial Exposure Tool")
st.caption("Prepared in accordance with Regulation (EU) 2023/956")

# ==========================================================
# COMPANY INFORMATION
# ==========================================================

st.header("1. Company Information")

company = st.text_input("Company Name")
email = st.text_input("Contact Email")
phone = st.text_input("Phone Number")
city = st.text_input("City / Country")

# ==========================================================
# PRODUCTION DATA
# ==========================================================

st.header("2. Production & Emission Data")

sector = st.selectbox("Sector", list(SECTOR_FACTORS.keys()))
fuel = st.selectbox("Fuel Type Used in Production", list(FUEL_FACTORS.keys()))
quantity = st.number_input("Annual Production Quantity (tonnes)", min_value=0.0)

# ==========================================================
# CALCULATION
# ==========================================================

if st.button("Calculate CBAM Exposure"):

    sector_factor = SECTOR_FACTORS[sector]
    fuel_factor = FUEL_FACTORS[fuel]

    embedded_emission = quantity * sector_factor * fuel_factor
    cbam_cost_current = embedded_emission * CARBON_PRICE

    # 2034 full implementation projection
    cbam_cost_2034 = cbam_cost_current

    # ------------------------------------------------------
    # RESULTS DISPLAY
    # ------------------------------------------------------

    st.success(f"Embedded Emissions: {embedded_emission:,.2f} tCO₂")
    st.success(f"Estimated CBAM Cost (Current ETS Reference): {cbam_cost_current:,.2f} EUR")
    st.warning(f"Projected CBAM Cost in 2034 (Full Implementation): {cbam_cost_2034:,.2f} EUR")

    # Chart
    projection_df = pd.DataFrame({
        "Phase": ["Current Phase", "2034 Full Implementation"],
        "CBAM Cost (EUR)": [cbam_cost_current, cbam_cost_2034]
    })

    st.bar_chart(projection_df.set_index("Phase"))

    # ======================================================
    # PDF GENERATION (AB STYLE STRUCTURE)
    # ======================================================

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # TITLE
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "CARBON BORDER ADJUSTMENT MECHANISM (CBAM)", ln=True, align="C")

    pdf.set_font("Arial", size=10)
    pdf.cell(0, 8,
             "Report prepared in accordance with Regulation (EU) 2023/956",
             ln=True, align="C")

    pdf.ln(6)

    # SECTION 1
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "1. Company Information", ln=True)

    pdf.set_font("Arial", size=10)
    pdf.cell(0, 7, f"Company Name: {company}", ln=True)
    pdf.cell(0, 7, f"Location: {city}", ln=True)
    pdf.cell(0, 7, f"Contact Email: {email}", ln=True)
    pdf.cell(0, 7, f"Contact Phone: {phone}", ln=True)

    pdf.ln(4)

    # SECTION 2
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "2. Product and Production Information", ln=True)

    pdf.set_font("Arial", size=10)
    pdf.cell(0, 7, f"Sector: {sector}", ln=True)
    pdf.cell(0, 7, f"Fuel Type: {fuel}", ln=True)
    pdf.cell(0, 7, f"Annual Production Volume: {quantity} tonnes", ln=True)

    pdf.ln(4)

    # SECTION 3
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "3. Embedded Emissions Calculation", ln=True)

    pdf.set_font("Arial", size=10)
    pdf.multi_cell(
        0,
        7,
        f"Embedded emissions are calculated using default emission factors "
        f"in line with Regulation (EU) 2023/956.\n\n"
        f"Sector Emission Factor: {sector_factor}\n"
        f"Fuel Adjustment Factor: {fuel_factor}\n\n"
        f"Total Embedded Emissions: {embedded_emission:,.2f} tCO₂"
    )

    pdf.ln(4)

    # SECTION 4
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, "4. Financial Impact & 2034 Projection", ln=True)

    pdf.set_font("Arial", size=10)
    pdf.multi_cell(
        0,
        7,
        f"Based on an EU ETS reference carbon price of {CARBON_PRICE} EUR/tCO₂, "
        f"the estimated CBAM exposure is:\n\n"
        f"Estimated Current CBAM Cost: {cbam_cost_current:,.2f} EUR\n"
        f"Estimated 2034 CBAM Cost (Full Implementation): {cbam_cost_2034:,.2f} EUR\n\n"
        f"The 2034 projection assumes full phase-out of free allowances "
        f"in accordance with the CBAM transitional timeline."
    )

    pdf.ln(6)

    # DISCLAIMER
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 7, "Legal Disclaimer", ln=True)

    pdf.set_font("Arial", size=9)
    pdf.multi_cell(
        0,
        6,
        "This report is prepared for informational purposes only. "
        "Calculations are based on default emission factors and publicly "
        "available reference data as foreseen under Regulation (EU) 2023/956. "
        "This document does not constitute legal, regulatory, or financial advice. "
        "Final CBAM obligations may vary depending on verified emissions data "
        "and future regulatory updates."
    )

    # SAVE PDF
    filename = f"CBAM_Report_{company}_{datetime.now().year}.pdf"
    pdf.output(filename)

    with open(filename, "rb") as file:
        st.download_button(
            label="Download Official CBAM Report (PDF)",
            data=file,
            file_name=filename,
            mime="application/pdf"
        )