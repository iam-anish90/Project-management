
import streamlit as st
import csv
import io
import json
from datetime import date

st.set_page_config(
    page_title="GharNirman",
    page_icon="🏗️",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #111111;
    color: #f5f5f5;
}

[data-testid="stHeader"] {
    background-color: #111111;
}

[data-testid="stSidebar"] {
    background-color: #1b1b1b;
    border-right: 1px solid #383838;
}

[data-testid="stSidebar"] * {
    color: #f0f0f0;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #ffffff;
}

.subtitle {
    color: #b0b0b0;
    margin-bottom: 25px;
}

div[data-testid="stMetric"] {
    background-color: #242424;
    color: #ffffff;
    padding: 16px;
    border-radius: 12px;
    border: 1px solid #444444;
}

div[data-testid="stMetric"] label {
    color: #c8c8c8;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #ffffff;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background-color: #252525;
    color: white;
    border: 1px solid #555555;
}

.stButton button,
.stDownloadButton button {
    background-color: #ffffff;
    color: #111111;
    border: 1px solid #ffffff;
    border-radius: 8px;
    font-weight: 650;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background-color: #cccccc;
    color: #000000;
    border-color: #cccccc;
}

hr {
    border-color: #444444;
}

[data-testid="stTabs"] button {
    color: #cccccc;
}

[data-testid="stTabs"] button[aria-selected="true"] {
    color: #ffffff;
}

.stMarkdown, p, label, h1, h2, h3 {
    color: #eeeeee;
}

[data-testid="stAlert"] {
    background-color: #242424;
    border: 1px solid #555555;
    color: white;
}

[data-baseweb="select"] {
    background-color: #252525;
    color: white;
}
</style>
""", unsafe_allow_html=True)


DEFAULT_RATES = {
    "Cement": {"unit": "bag", "rate": 850.0, "note": "Sample rate"},
    "Sand": {"unit": "m³", "rate": 2200.0, "note": "Sample rate"},
    "Aggregate": {"unit": "m³", "rate": 2500.0, "note": "Sample rate"},
    "Steel": {"unit": "kg", "rate": 105.0, "note": "Sample rate"},
    "Bricks": {"unit": "piece", "rate": 18.0, "note": "Sample rate"},
    "Binding wire": {"unit": "kg", "rate": 150.0, "note": "Sample rate"},
    "Skilled labour": {"unit": "day", "rate": 1200.0, "note": "Sample rate"},
    "Unskilled labour": {"unit": "day", "rate": 800.0, "note": "Sample rate"}
}

DEFAULT_BOQ = [
    {"item": "Earthwork excavation", "unit": "m³", "qty": 0.0, "rate": 0.0},
    {"item": "PCC work", "unit": "m³", "qty": 0.0, "rate": 0.0},
    {"item": "RCC work", "unit": "m³", "qty": 0.0, "rate": 0.0},
    {"item": "Reinforcement steel", "unit": "kg", "qty": 0.0, "rate": 0.0},
    {"item": "Brick masonry", "unit": "m³", "qty": 0.0, "rate": 0.0},
    {"item": "Internal plaster", "unit": "m²", "qty": 0.0, "rate": 0.0},
    {"item": "Floor finishing", "unit": "m²", "qty": 0.0, "rate": 0.0},
    {"item": "Painting", "unit": "m²", "qty": 0.0, "rate": 0.0}
]


if "rates" not in st.session_state:
    st.session_state.rates = {
        name: details.copy()
        for name, details in DEFAULT_RATES.items()
    }

if "boq" not in st.session_state:
    st.session_state.boq = [
        item.copy() for item in DEFAULT_BOQ
    ]


def money(value):
    return f"NPR {value:,.2f}"


def make_csv(rows):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerows(rows)
    return output.getvalue().encode("utf-8-sig")


with st.sidebar:
    st.markdown("## 🏗️ GharNirman")
    st.caption("CONSTRUCTION ESTIMATION SYSTEM")
    st.divider()

    st.subheader("Project Details")

    project_name = st.text_input(
        "Project name",
        value="My Construction Project"
    )

    location = st.text_input(
        "Project location",
        value="Nepal"
    )

    client = st.text_input(
        "Client / Owner",
        value=""
    )

    estimate_date = st.date_input(
        "Estimate date",
        value=date.today()
    )

    st.divider()

    st.caption(
        "Update sample rates using actual local supplier quotations."
    )


st.markdown(
    '<div class="main-title">GharNirman 🏗️</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">CONSTRUCTION ESTIMATION WORKSPACE</div>',
    unsafe_allow_html=True
)


overview_tab, rates_tab, boq_tab, report_tab, guide_tab = st.tabs([
    "📊 Overview",
    "🧱 Material Rates",
    "📋 BOQ",
    "💰 Cost Report",
    "ℹ️ Guide"
])


with overview_tab:

    st.subheader("Project Overview")

    st.write(f"**Project:** {project_name}")
    st.write(f"**Location:** {location}")
    st.write(f"**Client:** {client or 'Not specified'}")

    col1, col2, col3 = st.columns(3)

    with col1:
        length = st.number_input(
            "Building length (m)",
            min_value=0.0,
            value=12.0,
            step=0.5
        )

    with col2:
        width = st.number_input(
            "Building width (m)",
            min_value=0.0,
            value=9.0,
            step=0.5
        )

    with col3:
        floors = st.number_input(
            "Number of floors",
            min_value=1,
            value=2,
            step=1
        )

    footprint = length * width
    total_area = footprint * floors

    st.divider()

    a, b, c = st.columns(3)

    a.metric("Building Footprint", f"{footprint:.2f} m²")
    b.metric("Total Floor Area", f"{total_area:.2f} m²")
    c.metric("Number of Floors", floors)

    subtotal = sum(
        item["qty"] * item["rate"]
        for item in st.session_state.boq
    )

    st.divider()

    st.metric("Current BOQ Subtotal", money(subtotal))

    st.info(
        "Floor area is for project reference. Structural quantities "
        "are not automatically calculated from floor area."
    )


with rates_tab:

    st.subheader("Material and Labour Rate Book")

    st.warning(
        "Initial rates are illustrative examples, not verified current Nepal market prices."
    )

    st.write(
        "Update the rates using quotations from your local suppliers."
    )

    for index, (name, details) in enumerate(
        list(st.session_state.rates.items())
    ):

        c1, c2, c3, c4 = st.columns([1.5, 0.7, 1, 2])

        with c1:
            st.write(f"**{name}**")

        with c2:
            st.write(details["unit"])

        with c3:
            st.session_state.rates[name]["rate"] = st.number_input(
                f"Rate {name}",
                min_value=0.0,
                value=float(details["rate"]),
                step=10.0,
                key=f"rate_{index}",
                label_visibility="collapsed"
            )

        with c4:
            st.session_state.rates[name]["note"] = st.text_input(
                f"Note {name}",
                value=details["note"],
                key=f"note_{index}",
                label_visibility="collapsed"
            )

    st.divider()

    st.subheader("Add New Rate Item")

    new_name = st.text_input("Material or labour name")

    c1, c2, c3 = st.columns(3)

    with c1:
        new_unit = st.text_input("Unit", value="unit")

    with c2:
        new_rate = st.number_input(
            "Rate (NPR)",
            min_value=0.0,
            value=0.0
        )

    with c3:
        new_note = st.text_input("Specification / supplier note")

    if st.button("＋ Add Rate Item"):

        clean_name = new_name.strip()

        if not clean_name:
            st.error("Enter an item name.")

        elif clean_name in st.session_state.rates:
            st.error("This item already exists.")

        else:
            st.session_state.rates[clean_name] = {
                "unit": new_unit.strip() or "unit",
                "rate": new_rate,
                "note": new_note
            }

            st.rerun()

    rate_rows = [
        ["Item", "Unit", "Rate NPR", "Specification"]
    ]

    for name, details in st.session_state.rates.items():
        rate_rows.append([
            name,
            details["unit"],
            details["rate"],
            details["note"]
        ])

    st.download_button(
        "⬇️ Download Rate Book CSV",
        data=make_csv(rate_rows),
        file_name="gharnirman_rate_book.csv",
        mime="text/csv"
    )


with boq_tab:

    st.subheader("Bill of Quantities")

    st.write(
        "Enter measured quantities and composite unit rates for each work item."
    )

    st.caption("Amount = Quantity × Unit Rate")

    headings = st.columns([3, 0.8, 1, 1, 1, 0.5])

    labels = [
        "Work Description",
        "Unit",
        "Quantity",
        "Rate (NPR)",
        "Amount",
        "Remove"
    ]

    for column, label in zip(headings, labels):
        column.markdown(f"**{label}**")

    remove_index = None

    for i, item in enumerate(st.session_state.boq):

        c1, c2, c3, c4, c5, c6 = st.columns(
            [3, 0.8, 1, 1, 1, 0.5]
        )

        with c1:
            item["item"] = st.text_input(
                "Description",
                value=item["item"],
                key=f"boq_item_{i}",
                label_visibility="collapsed"
            )

        with c2:
            item["unit"] = st.text_input(
                "Unit",
                value=item["unit"],
                key=f"boq_unit_{i}",
                label_visibility="collapsed"
            )

        with c3:
            item["qty"] = st.number_input(
                "Quantity",
                min_value=0.0,
                value=float(item["qty"]),
                step=1.0,
                key=f"boq_qty_{i}",
                label_visibility="collapsed"
            )

        with c4:
            item["rate"] = st.number_input(
                "Rate",
                min_value=0.0,
                value=float(item["rate"]),
                step=100.0,
                key=f"boq_rate_{i}",
                label_visibility="collapsed"
            )

        with c5:
            amount = item["qty"] * item["rate"]
            st.write(money(amount))

        with c6:
            if st.button("✕", key=f"remove_{i}"):
                remove_index = i

    if remove_index is not None:
        st.session_state.boq.pop(remove_index)
        st.rerun()

    st.divider()

    if st.button("＋ Add BOQ Item"):

        st.session_state.boq.append({
            "item": "New work item",
            "unit": "m²",
            "qty": 0.0,
            "rate": 0.0
        })

        st.rerun()

    boq_subtotal = sum(
        item["qty"] * item["rate"]
        for item in st.session_state.boq
    )

    st.metric("BOQ Subtotal", money(boq_subtotal))

    boq_rows = [
        ["Work Description", "Unit", "Quantity", "Rate NPR", "Amount NPR"]
    ]

    for item in st.session_state.boq:

        amount = item["qty"] * item["rate"]

        boq_rows.append([
            item["item"],
            item["unit"],
            item["qty"],
            item["rate"],
            amount
        ])

    st.download_button(
        "⬇️ Download BOQ CSV",
        data=make_csv(boq_rows),
        file_name="gharnirman_boq.csv",
        mime="text/csv"
    )


with report_tab:

    st.subheader("Construction Cost Report")

    boq_subtotal = sum(
        item["qty"] * item["rate"]
        for item in st.session_state.boq
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        overhead_pct = st.number_input(
            "Overhead (%)",
            min_value=0.0,
            max_value=100.0,
            value=5.0,
            step=0.5
        )

    with c2:
        contingency_pct = st.number_input(
            "Contingency (%)",
            min_value=0.0,
            max_value=100.0,
            value=5.0,
            step=0.5
        )

    with c3:
        tax_pct = st.number_input(
            "Tax allowance (%)",
            min_value=0.0,
            max_value=100.0,
            value=0.0,
            step=0.5
        )

    overhead = boq_subtotal * overhead_pct / 100
    contingency = boq_subtotal * contingency_pct / 100
    tax_allowance = boq_subtotal * tax_pct / 100

    grand_total = (
        boq_subtotal
        + overhead
        + contingency
        + tax_allowance
    )

    st.divider()

    c1, c2 = st.columns(2)

    with c1:
        st.metric("BOQ Subtotal", money(boq_subtotal))
        st.metric("Overhead", money(overhead))

    with c2:
        st.metric("Contingency", money(contingency))
        st.metric("Tax Allowance", money(tax_allowance))

    st.divider()

    st.success(
        f"Estimated Project Cost: {money(grand_total)}"
    )

    report = {
        "project": project_name,
        "location": location,
        "client": client,
        "estimate_date": str(estimate_date),
        "currency": "NPR",
        "boq": st.session_state.boq,
        "boq_subtotal": boq_subtotal,
        "overhead_percent": overhead_pct,
        "overhead": overhead,
        "contingency_percent": contingency_pct,
        "contingency": contingency,
        "tax_allowance_percent": tax_pct,
        "tax_allowance": tax_allowance,
        "estimated_total": grand_total
    }

    st.download_button(
        "⬇️ Download Estimate Report JSON",
        data=json.dumps(report, indent=4, ensure_ascii=False),
        file_name="gharnirman_estimate_report.json",
        mime="application/json"
    )

    st.caption(
        "Tax allowance is a planning input, not a determination of applicable tax."
    )


with guide_tab:

    st.subheader("How to Use GharNirman")

    st.markdown("""
    **1. Project Details**

    Enter project name, location, client and estimate date.

    **2. Overview**

    Enter building dimensions to calculate footprint and total floor area.

    **3. Material Rates**

    Update sample rates using actual supplier quotations.

    **4. BOQ**

    Enter measured quantities and composite unit rates.

    **5. Cost Report**

    Add overhead, contingency and applicable tax allowance.

    **6. Export**

    Download your BOQ and estimate report.
    """)

    st.warning("""
    **Engineering limitation**

    This prototype does not automatically calculate footing, column,
    beam, slab, reinforcement or foundation quantities.

    These require structural drawings, member dimensions, design details
    and reinforcement schedules.
    """)

    st.info(
        "Verify drawings, measurements, specifications, rates and applicable "
        "taxes before construction or financial decisions."
    )


st.divider()

st.caption(
    "GharNirman v0.5 | Nepal-focused Construction Estimation Prototype"
)
