import streamlit as st
import json
from pathlib import Path
from datetime import date, datetime

st.set_page_config(
    page_title="SiteFlow | Construction Management",
    page_icon="🏗️",
    layout="wide"
)

DATA_FILE = Path(__file__).with_name("siteflow_data.json")

DEFAULT_DATA = {
    "project": {
        "name": "My Construction Project",
        "location": "Butwal, Nepal",
        "client": "",
        "budget": 5000000,
        "start_date": str(date.today()),
        "deadline": str(date.today())
    },
    "tasks": [],
    "materials": [],
    "workers": [],
    "attendance": [],
    "expenses": [],
    "reports": []
}


def load_data():
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return DEFAULT_DATA.copy()
    return DEFAULT_DATA.copy()


def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(st.session_state.data, file, indent=4)


if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data


def money(amount):
    return f"NPR {amount:,.2f}"


def add_item(section, item):
    data[section].append(item)
    save_data()


def remove_item(section, item_id):
    data[section] = [
        item for item in data[section]
        if item["id"] != item_id
    ]
    save_data()


def make_id():
    return datetime.now().strftime("%Y%m%d%H%M%S%f")


# -------------------- DESIGN --------------------

st.markdown("""
<style>
.stApp {
    background-color: #101114;
    color: #F4F4F5;
}

[data-testid="stHeader"] {
    background-color: #101114;
}

[data-testid="stSidebar"] {
    background-color: #18191D;
    border-right: 1px solid #303238;
}

[data-testid="stSidebar"] * {
    color: #F4F4F5;
}

.main-title {
    font-size: 36px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -1px;
}

.subtitle {
    color: #A1A1AA;
    font-size: 14px;
}

div[data-testid="stMetric"] {
    background: #1C1D22;
    border: 1px solid #34363D;
    padding: 18px;
    border-radius: 12px;
}

div[data-testid="stMetricLabel"] {
    color: #A1A1AA;
}

div[data-testid="stMetricValue"] {
    color: #FFFFFF;
}

.stButton button {
    border-radius: 8px;
    font-weight: 600;
}

div[data-testid="stForm"] {
    background: #191A1F;
    padding: 18px;
    border: 1px solid #34363D;
    border-radius: 12px;
}

h1, h2, h3 {
    color: #FFFFFF;
}

hr {
    border-color: #34363D;
}
</style>
""", unsafe_allow_html=True)


# -------------------- SIDEBAR --------------------

with st.sidebar:
    st.markdown("# 🏗️ SiteFlow")
    st.caption("CONSTRUCTION MANAGEMENT SYSTEM")
    st.divider()

    st.markdown("### Project Information")

    with st.form("project_form"):
        project_name = st.text_input(
            "Project Name",
            value=data["project"]["name"]
        )

        location = st.text_input(
            "Location",
            value=data["project"]["location"]
        )

        client = st.text_input(
            "Client Name",
            value=data["project"]["client"]
        )

        budget = st.number_input(
            "Total Project Budget (NPR)",
            min_value=0.0,
            value=float(data["project"]["budget"]),
            step=10000.0
        )

        start_date = st.date_input(
            "Starting Date",
            value=date.fromisoformat(data["project"]["start_date"])
        )

        deadline = st.date_input(
            "Expected Completion",
            value=date.fromisoformat(data["project"]["deadline"])
        )

        if st.form_submit_button("Save Project Details", use_container_width=True):
            data["project"] = {
                "name": project_name,
                "location": location,
                "client": client,
                "budget": budget,
                "start_date": str(start_date),
                "deadline": str(deadline)
            }
            save_data()
            st.success("Project details saved!")
            st.rerun()

    st.divider()
    st.caption("SiteFlow v1.0")
    st.caption("Your construction project workspace")


# -------------------- CALCULATIONS --------------------

project = data["project"]

total_expenses = sum(
    float(item["amount"]) for item in data["expenses"]
)

remaining_budget = float(project["budget"]) - total_expenses

total_tasks = len(data["tasks"])

completed_tasks = sum(
    1 for task in data["tasks"]
    if task["status"] == "Completed"
)

progress = (
    completed_tasks / total_tasks * 100
    if total_tasks > 0 else 0
)

total_materials = len(data["materials"])
total_workers = len(data["workers"])


# -------------------- HEADER --------------------

st.markdown(
    '<div class="main-title">SiteFlow Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    f'<div class="subtitle">{project["name"]} · {project["location"]}</div>',
    unsafe_allow_html=True
)

st.write("")


# -------------------- NAVIGATION --------------------

tabs = st.tabs([
    "Overview",
    "Tasks",
    "Materials",
    "Workers",
    "Expenses",
    "Daily Reports"
])


# ==================================================
# OVERVIEW
# ==================================================

with tabs[0]:

    st.subheader("Project Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Project Budget",
        money(project["budget"])
    )

    col2.metric(
        "Total Expenses",
        money(total_expenses)
    )

    col3.metric(
        "Remaining Budget",
        money(remaining_budget)
    )

    col4.metric(
        "Work Progress",
        f"{progress:.1f}%"
    )

    st.write("")

    left, right = st.columns(2)

    with left:
        st.markdown("### Project Progress")
        st.progress(progress / 100)
        st.write(f"{completed_tasks} of {total_tasks} tasks completed")

        st.markdown("### Project Details")

        st.write(f"**Client:** {project['client'] or 'Not specified'}")
        st.write(f"**Location:** {project['location']}")
        st.write(f"**Start Date:** {project['start_date']}")
        st.write(f"**Deadline:** {project['deadline']}")

    with right:
        st.markdown("### Budget Status")

        if project["budget"] > 0:
            spent_percentage = (
                total_expenses / project["budget"] * 100
            )
        else:
            spent_percentage = 0

        st.progress(min(max(spent_percentage / 100, 0), 1))
        st.write(f"**{spent_percentage:.1f}%** of the budget used")

        if remaining_budget < 0:
            st.error("Project budget exceeded!")
        elif spent_percentage >= 80:
            st.warning("Most of the project budget has been used.")
        else:
            st.success("Budget is within the planned limit.")

    st.divider()

    st.markdown("### Recent Expenses")

    if data["expenses"]:
        for expense in data["expenses"][-5:][::-1]:
            st.write(
                f"**{expense['title']}** — "
                f"{expense['category']} — "
                f"{money(expense['amount'])} "
                f"({expense['date']})"
            )
    else:
        st.info("No expenses recorded yet.")

    st.markdown("### Upcoming and Active Tasks")

    active_tasks = [
        task for task in data["tasks"]
        if task["status"] != "Completed"
    ]

    if active_tasks:
        for task in active_tasks[:5]:
            st.write(
                f"**{task['name']}** — "
                f"{task['status']} — "
                f"Deadline: {task['deadline']}"
            )
    else:
        st.info("No active tasks.")


# ==================================================
# TASK MANAGEMENT
# ==================================================

with tabs[1]:

    st.subheader("Work Planning")
    st.caption("Create and monitor construction activities.")

    with st.form("task_form"):
        task_name = st.text_input("Task Name")

        task_description = st.text_area(
            "Description",
            placeholder="Describe the work..."
        )

        task_deadline = st.date_input(
            "Task Deadline",
            key="task_deadline"
        )

        task_status = st.selectbox(
            "Status",
            ["Not Started", "In Progress", "Completed"]
        )

        submitted = st.form_submit_button(
            "Add Task",
            use_container_width=True
        )

        if submitted:
            if task_name.strip():
                add_item("tasks", {
                    "id": make_id(),
                    "name": task_name.strip(),
                    "description": task_description,
                    "deadline": str(task_deadline),
                    "status": task_status
                })
                st.success("Task added!")
                st.rerun()
            else:
                st.error("Please enter a task name.")

    st.divider()
    st.markdown("### All Tasks")

    if data["tasks"]:
        for task in data["tasks"]:
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(f"**{task['name']}**")
                    st.caption(task["description"])
                    st.write(f"Deadline: {task['deadline']}")

                with col2:
                    new_status = st.selectbox(
                        "Status",
                        ["Not Started", "In Progress", "Completed"],
                        index=[
                            "Not Started",
                            "In Progress",
                            "Completed"
                        ].index(task["status"]),
                        key=f"status_{task['id']}"
                    )

                    if new_status != task["status"]:
                        task["status"] = new_status
                        save_data()
                        st.rerun()

                    if st.button(
                        "Delete",
                        key=f"delete_task_{task['id']}"
                    ):
                        remove_item("tasks", task["id"])
                        st.rerun()
    else:
        st.info("No tasks added yet.")


# ==================================================
# MATERIAL MANAGEMENT
# ==================================================

with tabs[2]:

    st.subheader("Material Inventory")
    st.caption("Track materials available at your construction site.")

    with st.form("material_form"):

        material_name = st.text_input("Material Name")

        material_unit = st.selectbox(
            "Unit",
            ["Bags", "Kg", "Tonnes", "Pieces", "m³", "Litres"]
        )

        material_quantity = st.number_input(
            "Quantity Received",
            min_value=0.0,
            step=1.0
        )

        material_price = st.number_input(
            "Price per Unit (NPR)",
            min_value=0.0,
            step=10.0
        )

        material_submit = st.form_submit_button(
            "Add Material",
            use_container_width=True
        )

        if material_submit:
            if material_name.strip() and material_quantity > 0:
                add_item("materials", {
                    "id": make_id(),
                    "name": material_name.strip(),
                    "unit": material_unit,
                    "quantity": material_quantity,
                    "price": material_price
                })
                st.success("Material added!")
                st.rerun()
            else:
                st.error("Enter a material name and quantity.")

    st.divider()
    st.markdown("### Material Stock")

    if data["materials"]:
        for material in data["materials"]:
            with st.container(border=True):
                col1, col2, col3 = st.columns([2, 2, 1])

                with col1:
                    st.markdown(f"**{material['name']}**")
                    st.caption(f"Price: {money(material['price'])} / {material['unit']}")

                with col2:
                    st.metric(
                        "Available Quantity",
                        f"{material['quantity']:,.2f} {material['unit']}"
                    )

                with col3:
                    if st.button(
                        "Use Material",
                        key=f"use_{material['id']}"
                    ):
                        st.session_state[f"using_{material['id']}"] = True

                    if st.button(
                        "Delete",
                        key=f"delete_material_{material['id']}"
                    ):
                        remove_item("materials", material["id"])
                        st.rerun()

                if st.session_state.get(f"using_{material['id']}", False):
                    with st.form(f"use_form_{material['id']}"):
                        used_quantity = st.number_input(
                            "Quantity Used",
                            min_value=0.0,
                            max_value=float(material["quantity"]),
                            step=1.0,
                            key=f"used_qty_{material['id']}"
                        )

                        if st.form_submit_button("Confirm Usage"):
                            if used_quantity > 0:
                                material["quantity"] -= used_quantity
                                save_data()
                                st.session_state[f"using_{material['id']}"] = False
                                st.rerun()
                            else:
                                st.error("Enter a quantity greater than zero.")
    else:
        st.info("No materials recorded yet.")


# ==================================================
# WORKER MANAGEMENT
# ==================================================

with tabs[3]:

    st.subheader("Worker Management")
    st.caption("Manage workers and record daily attendance.")

    with st.form("worker_form"):

        worker_name = st.text_input("Worker Name")

        worker_role = st.selectbox(
            "Work Role",
            [
                "Mason",
                "Carpenter",
                "Electrician",
                "Plumber",
                "Helper",
                "Supervisor",
                "Other"
            ]
        )

        daily_wage = st.number_input(
            "Daily Wage (NPR)",
            min_value=0.0,
            step=100.0
        )

        worker_submit = st.form_submit_button(
            "Add Worker",
            use_container_width=True
        )

        if worker_submit:
            if worker_name.strip():
                add_item("workers", {
                    "id": make_id(),
                    "name": worker_name.strip(),
                    "role": worker_role,
                    "wage": daily_wage
                })
                st.success("Worker added!")
                st.rerun()
            else:
                st.error("Please enter the worker's name.")

    st.divider()

    st.markdown("### Worker List")

    if data["workers"]:
        for worker in data["workers"]:
            with st.container(border=True):
                col1, col2, col3 = st.columns([2, 2, 1])

                with col1:
                    st.markdown(f"**{worker['name']}**")
                    st.caption(worker["role"])

                with col2:
                    st.write(f"Daily Wage: {money(worker['wage'])}")

                with col3:
                    if st.button(
                        "Delete",
                        key=f"delete_worker_{worker['id']}"
                    ):
                        remove_item("workers", worker["id"])
                        st.rerun()
    else:
        st.info("No workers added yet.")

    st.divider()

    st.markdown("### Record Attendance")

    if data["workers"]:

        worker_options = {
            f"{worker['name']} ({worker['role']})": worker
            for worker in data["workers"]
        }

        with st.form("attendance_form"):

            selected_worker = st.selectbox(
                "Select Worker",
                list(worker_options.keys())
            )

            attendance_date = st.date_input(
                "Attendance Date",
                value=date.today()
            )

            attendance_status = st.selectbox(
                "Attendance",
                ["Present", "Absent"]
            )

            attendance_submit = st.form_submit_button(
                "Save Attendance",
                use_container_width=True
            )

            if attendance_submit:
                worker = worker_options[selected_worker]

                existing = [
                    record for record in data["attendance"]
                    if record["worker_id"] == worker["id"]
                    and record["date"] == str(attendance_date)
                ]

                if existing:
                    st.error("Attendance for this worker and date already exists.")
                else:
                    add_item("attendance", {
                        "id": make_id(),
                        "worker_id": worker["id"],
                        "name": worker["name"],
                        "date": str(attendance_date),
                        "status": attendance_status
                    })
                    st.success("Attendance saved!")
                    st.rerun()

    else:
        st.info("Add workers before recording attendance.")

    st.markdown("### Attendance History")

    if data["attendance"]:
        for record in data["attendance"][-10:][::-1]:
            st.write(
                f"**{record['name']}** — "
                f"{record['status']} — {record['date']}"
            )
    else:
        st.info("No attendance records yet.")


# ==================================================
# EXPENSE MANAGEMENT
# ==================================================

with tabs[4]:

    st.subheader("Expense Management")
    st.caption("Record and monitor project spending.")

    with st.form("expense_form"):

        expense_title = st.text_input(
            "Expense Description",
            placeholder="Example: Cement purchase"
        )

        expense_category = st.selectbox(
            "Expense Category",
            [
                "Materials",
                "Labour",
                "Transportation",
                "Equipment",
                "Other"
            ]
        )

        expense_amount = st.number_input(
            "Amount (NPR)",
            min_value=0.0,
            step=100.0
        )

        expense_date = st.date_input(
            "Expense Date",
            value=date.today()
        )

        expense_submit = st.form_submit_button(
            "Add Expense",
            use_container_width=True
        )

        if expense_submit:
            if expense_title.strip() and expense_amount > 0:
                add_item("expenses", {
                    "id": make_id(),
                    "title": expense_title.strip(),
                    "category": expense_category,
                    "amount": expense_amount,
                    "date": str(expense_date)
                })
                st.success("Expense recorded!")
                st.rerun()
            else:
                st.error("Enter a description and an amount greater than zero.")

    st.divider()

    st.markdown("### Expense Summary")

    st.metric("Total Spending", money(total_expenses))

    st.metric("Remaining Budget", money(remaining_budget))

    if data["expenses"]:

        categories = {}

        for expense in data["expenses"]:
            category = expense["category"]
            categories[category] = (
                categories.get(category, 0)
                + float(expense["amount"])
            )

        st.markdown("### Spending by Category")

        st.bar_chart(categories)

        st.markdown("### Expense History")

        for expense in data["expenses"][::-1]:
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(f"**{expense['title']}**")
                    st.caption(
                        f"{expense['category']} · {expense['date']}"
                    )

                with col2:
                    st.write(money(expense["amount"]))

                    if st.button(
                        "Delete",
                        key=f"delete_expense_{expense['id']}"
                    ):
                        remove_item("expenses", expense["id"])
                        st.rerun()

    else:
        st.info("No expenses recorded yet.")


# ==================================================
# DAILY REPORTS
# ==================================================

with tabs[5]:

    st.subheader("Daily Site Reports")
    st.caption("Record what happened at the construction site each day.")

    with st.form("daily_report_form"):

        report_date = st.date_input(
            "Report Date",
            value=date.today()
        )

        completed_work = st.text_area(
            "Work Completed Today",
            placeholder="Describe the work completed..."
        )

        problems = st.text_area(
            "Problems or Issues",
            placeholder="Mention any problems..."
        )

        tomorrow_plan = st.text_area(
            "Plan for Tomorrow",
            placeholder="Describe the next day's planned work..."
        )

        report_submit = st.form_submit_button(
            "Save Daily Report",
            use_container_width=True
        )

        if report_submit:
            if completed_work.strip():
                add_item("reports", {
                    "id": make_id(),
                    "date": str(report_date),
                    "completed": completed_work,
                    "problems": problems,
                    "tomorrow": tomorrow_plan
                })
                st.success("Daily report saved!")
                st.rerun()
            else:
                st.error("Please enter the work completed.")

    st.divider()

    st.markdown("### Report History")

    if data["reports"]:
        for report in data["reports"][::-1]:
            with st.expander(f"Site Report — {report['date']}"):

                st.markdown("**Work Completed**")
                st.write(report["completed"])

                st.markdown("**Problems or Issues**")
                st.write(report["problems"] or "None reported")

                st.markdown("**Plan for Tomorrow**")
                st.write(report["tomorrow"] or "Not specified")

                if st.button(
                    "Delete Report",
                    key=f"delete_report_{report['id']}"
                ):
                    remove_item("reports", report["id"])
                    st.rerun()
    else:
        st.info("No daily reports available.")


# -------------------- FOOTER --------------------

st.divider()

st.caption(
    "SiteFlow | Construction Site Management System | "
    "Project data is saved locally on this computer."
)