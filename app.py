import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Drinking Water Qyuality Calculator",
    page_icon="💧",
    layout="wide"
)

# =========================================================
# 1. ION EQUIVALENT WEIGHTS (mg/meq)
# =========================================================

CATIONS = {
    "Calcium (Ca²⁺)": 20.039,
    "Magnesium (Mg²⁺)": 12.1525,
    "Sodium (Na⁺)": 22.9898,
    "Potassium (K⁺)": 39.0983,
    "Ammonium (NH₄⁺)": 18.0385,
}

ANIONS = {
    "Bicarbonate (HCO₃⁻)": 61.0168,
    "Carbonate (CO₃²⁻)": 30.0045,
    "Chloride (Cl⁻)": 35.453,
    "Sulfate (SO₄²⁻)": 48.03,
    "Nitrate (NO₃⁻)": 62.0049,
    "Fluoride (F⁻)": 18.9984,
}


# =========================================================
# 2. APPLICATION HEADER
# =========================================================

st.title("💧 Drinking Water Quality Calculator")

st.caption(
    "Laboratory analytical tool | Major ion analysis | "
    "Cation-anion balance | Hardness | Alkalinity | EC and TDS"
)

st.info(
    "This calculator supports drinking-water laboratory analysis. "
    "It does not calculate irrigation suitability indices."
)


# =========================================================
# 3. IMPORTANT INPUT NOTES
# =========================================================

with st.expander("Important analytical instructions"):

    st.markdown("""
    1. Enter all ion concentrations in mg/L as the named ion.

    2. Enter nitrate as NO₃⁻, not NO₃-N.

    3. Enter sulfate as SO₄²⁻.

    4. Enter bicarbonate and carbonate separately.

    5. Do not enter total alkalinity together with bicarbonate
       and carbonate in the same calculation.

    6. Convert results reported as CaCO₃ or nitrogen to the
       appropriate ionic reporting basis before entering them.

    7. The TDS value calculated from EC is an estimate,
       not a laboratory measurement.

    8. Charge balance is an analytical quality-control check.
       It does not establish drinking-water safety.
    """)


# =========================================================
# 4. APPLICATION TABS
# =========================================================

tab_balance, tab_ec, tab_methods = st.tabs([
    "Cation-Anion Balance",
    "EC to TDS Calculator",
    "Methods and Interpretation"
])


# =========================================================
# TAB 1: CATION-ANION BALANCE
# =========================================================

with tab_balance:

    st.header("Major Ion Analysis")

    col_cat, col_an = st.columns(2)

    ion_mg_l = {}

    # -------------------------
    # CATIONS
    # -------------------------

    with col_cat:

        st.subheader("Cations")

        for ion in CATIONS:

            ion_mg_l[ion] = st.number_input(
                f"{ion} (mg/L)",
                min_value=0.0,
                value=0.0,
                step=1.0,
                key=f"cat_{ion}"
            )

    # -------------------------
    # ANIONS
    # -------------------------

    with col_an:

        st.subheader("Anions")

        for ion in ANIONS:

            ion_mg_l[ion] = st.number_input(
                f"{ion} (mg/L)",
                min_value=0.0,
                value=0.0,
                step=1.0,
                key=f"an_{ion}"
            )

    # =====================================================
    # 5. CONVERT MG/L TO MEQ/L
    # =====================================================

    rows = []

    for ion, concentration in ion_mg_l.items():

        equivalent_weight = CATIONS.get(
            ion,
            ANIONS.get(ion)
        )

        meq_l = concentration / equivalent_weight

        ion_type = (
            "Cation"
            if ion in CATIONS
            else "Anion"
        )

        rows.append({

            "Ion": ion,

            "Type": ion_type,

            "Concentration (mg/L)": concentration,

            "Equivalent Weight (mg/meq)": equivalent_weight,

            "Concentration (meq/L)": meq_l

        })

    ion_df = pd.DataFrame(rows)

    # =====================================================
    # 6. CATION AND ANION SUMS
    # =====================================================

    cation_sum = ion_df.loc[
        ion_df["Type"] == "Cation",
        "Concentration (meq/L)"
    ].sum()

    anion_sum = ion_df.loc[
        ion_df["Type"] == "Anion",
        "Concentration (meq/L)"
    ].sum()

    difference = cation_sum - anion_sum

    denominator = cation_sum + anion_sum

    if denominator > 0:

        balance_error = (
            100 * difference / denominator
        )

    else:

        balance_error = None

    # =====================================================
    # 7. DISPLAY CHARGE BALANCE
    # =====================================================

    st.divider()

    st.subheader("Cation-Anion Balance Summary")

    m1, m2, m3, m4 = st.columns(4)

    m1.metric(
        "Total Cations",
        f"{cation_sum:.3f} meq/L"
    )

    m2.metric(
        "Total Anions",
        f"{anion_sum:.3f} meq/L"
    )

    m3.metric(
        "Difference",
        f"{difference:+.3f} meq/L"
    )

    m4.metric(
        "Charge Balance Error",
        (
            f"{balance_error:+.2f}%"
            if balance_error is not None
            else "Not available"
        )
    )

    # =====================================================
    # 8. INTERPRETATION
    # =====================================================

    if balance_error is None:

        st.info(
            "Enter non-zero ion concentrations to calculate "
            "the cation-anion balance."
        )

    elif abs(balance_error) <= 5:

        st.success(
            "Charge balance is within ±5%. "
            "This is a preliminary analytical screening result."
        )

    elif abs(balance_error) <= 10:

        st.warning(
            "Charge balance is outside ±5%. "
            "Review analytical results, units and missing ions."
        )

    else:

        st.error(
            "Charge balance is outside ±10%. "
            "Check laboratory measurements, reporting units "
            "and completeness of ionic analysis."
        )

    st.caption(
        "The ±5% and ±10% values are screening guides, "
        "not universal regulatory acceptance limits."
    )

    # =====================================================
    # 9. HARDNESS AND ALKALINITY
    # =====================================================

    st.divider()

    st.subheader("Hardness and Alkalinity Calculations")

    calcium = ion_mg_l["Calcium (Ca²⁺)"]

    magnesium = ion_mg_l["Magnesium (Mg²⁺)"]

    bicarbonate = ion_mg_l["Bicarbonate (HCO₃⁻)"]

    carbonate = ion_mg_l["Carbonate (CO₃²⁻)"]

    # Hardness calculations

    calcium_hardness = 2.497 * calcium

    magnesium_hardness = 4.118 * magnesium

    total_hardness = (
        calcium_hardness + magnesium_hardness
    )

    # Alkalinity calculations

    bicarbonate_meq = (
        bicarbonate / ANIONS["Bicarbonate (HCO₃⁻)"]
    )

    carbonate_meq = (
        carbonate / ANIONS["Carbonate (CO₃²⁻)"]
    )

    total_alkalinity = (
        50.0 * (bicarbonate_meq + carbonate_meq)
    )

    # Display results

    h1, h2, h3 = st.columns(3)

    h1.metric(
        "Calcium Hardness",
        f"{calcium_hardness:.2f} mg/L as CaCO₃"
    )

    h2.metric(
        "Magnesium Hardness",
        f"{magnesium_hardness:.2f} mg/L as CaCO₃"
    )

    h3.metric(
        "Total Hardness",
        f"{total_hardness:.2f} mg/L as CaCO₃"
    )

    st.metric(
        "Total Alkalinity",
        f"{total_alkalinity:.2f} mg/L as CaCO₃"
    )

    # =====================================================
    # 10. ION REPORT
    # =====================================================

    st.divider()

    st.subheader("Detailed Ionic Analysis")

    st.dataframe(
        ion_df.style.format({

            "Concentration (mg/L)": "{:.3f}",

            "Equivalent Weight (mg/meq)": "{:.4f}",

            "Concentration (meq/L)": "{:.4f}"

        }),
        use_container_width=True,
        hide_index=True
    )

    # =====================================================
    # 11. DOWNLOAD REPORT
    # =====================================================

    csv_data = ion_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(

        label="Download Ion Analysis Report",

        data=csv_data,

        file_name="drinking_water_ion_analysis.csv",

        mime="text/csv"

    )


# =========================================================
# TAB 2: EC TO TDS CALCULATOR
# =========================================================

with tab_ec:

    st.header("Electrical Conductivity and TDS")

    st.write(
        "This calculator corrects measured EC to 25°C "
        "and estimates TDS using an empirical conversion factor."
    )

    ec_col1, ec_col2 = st.columns(2)

    with ec_col1:

        ec_value = st.number_input(

            "Measured Electrical Conductivity",

            min_value=0.0,

            value=500.0,

            step=10.0

        )

        ec_unit = st.selectbox(

            "EC Unit",

            ["µS/cm", "mS/cm"]

        )

        already_at_25 = st.checkbox(

            "EC already corrected to 25°C",

            value=False

        )

        sample_temp = st.number_input(

            "Sample Temperature (°C)",

            value=25.0,

            step=0.5,

            disabled=already_at_25

        )

    with ec_col2:

        alpha_percent = st.number_input(

            "Temperature Coefficient (% per °C)",

            min_value=0.0,

            max_value=5.0,

            value=2.0,

            step=0.1,

            help=(
                "2% per °C is a common approximation. "
                "The actual coefficient depends on water composition."
            )

        )

        tds_factor = st.number_input(

            "EC to TDS Conversion Factor",

            min_value=0.1,

            max_value=1.5,

            value=0.64,

            step=0.01,

            help=(
                "The factor should ideally be calibrated "
                "against measured laboratory TDS."
            )

        )

    # Convert EC to µS/cm

    ec_us_cm = (

        ec_value * 1000

        if ec_unit == "mS/cm"

        else ec_value

    )

    # Temperature correction

    if already_at_25:

        ec25 = ec_us_cm

    else:

        multiplier = (

            1 + (alpha_percent / 100)
            * (sample_temp - 25)

        )

        if multiplier <= 0:

            ec25 = None

        else:

            ec25 = ec_us_cm / multiplier

    # Display results

    st.divider()

    if ec25 is None:

        st.error(
            "Invalid temperature correction. "
            "Check sample temperature and coefficient."
        )

    else:

        estimated_tds = ec25 * tds_factor

        e1, e2, e3 = st.columns(3)

        e1.metric(

            "Measured EC",

            f"{ec_us_cm:,.2f} µS/cm"

        )

        e2.metric(

            "EC at 25°C",

            f"{ec25:,.2f} µS/cm"

        )

        e3.metric(

            "Estimated TDS",

            f"{estimated_tds:,.2f} mg/L"

        )

        st.success(
            "EC temperature correction and TDS estimation completed."
        )

        st.warning(
            "Estimated TDS must not be reported as laboratory-measured TDS."
        )


# =========================================================
# TAB 3: METHODS AND INTERPRETATION
# =========================================================

with tab_methods:

    st.header("Calculation Methods")

    st.subheader("1. Ionic Conversion")

    st.latex(
        r"\text{meq/L}="
        r"\frac{\text{mg/L}}{\text{Equivalent Weight}}"
    )

    st.subheader("2. Cation-Anion Balance Error")

    st.latex(
        r"CBE(\%)="
        r"\frac{\sum Cations-\sum Anions}"
        r"{\sum Cations+\sum Anions}\times100"
    )

    st.write("""
    A positive CBE indicates that measured cation charge
    exceeds measured anion charge.

    A negative CBE indicates that measured anion charge
    exceeds measured cation charge.
    """)

    st.subheader("3. Total Hardness")

    st.latex(
        r"TH=2.497(Ca)+4.118(Mg)"
    )

    st.write(
        "Calcium and magnesium are entered in mg/L. "
        "The calculated result is expressed as mg/L as CaCO₃."
    )

    st.subheader("4. Total Alkalinity")

    st.latex(
        r"Alkalinity=50"
        r"\times(HCO_3^-+CO_3^{2-})"
    )

    st.write(
        "Bicarbonate and carbonate must first be converted "
        "to meq/L. The result is expressed as mg/L as CaCO₃."
    )

    st.subheader("5. EC Temperature Correction")

    st.latex(
        r"EC_{25}="
        r"\frac{EC_T}{1+\alpha(T-25)}"
    )

    st.write("""
    Where:

    - EC25 = Conductivity corrected to 25°C.
    - ECT = Measured conductivity.
    - α = Temperature coefficient expressed as a decimal.
    - T = Sample temperature in °C.
    """)

    st.subheader("6. Estimated TDS")

    st.latex(
        r"TDS\approx EC_{25}\times K"
    )

    st.write("""
    K is the empirical EC-to-TDS conversion factor.

    Its value depends on the ionic composition of the water.
    Ideally, determine the factor using paired laboratory
    measurements of EC and gravimetric TDS.
    """)

    st.divider()

    st.warning("""
    IMPORTANT:

    This application performs chemical calculations and
    analytical screening. It does not independently certify
    drinking-water safety.

    Drinking-water suitability must also be assessed using
    applicable chemical, physical and microbiological standards.
    """)