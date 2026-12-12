
import streamlit as st
import pandas as pd
import plotly.express as px
from contextlib import redirect_stdout
from io import StringIO

from src.db_manager import (
    DatabaseConnection,
    Employee,
    EmployeeManager,
    Project,
    ProjectManager,
    Review,
    ReviewManager,
    AnalyticsManager
)

st.set_page_config(
    page_title="Employee Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("Employee Analytics Dashboard")
st.caption("Employee Management and Data Warehouse Analytics")

db = DatabaseConnection()


def get_data(query, values=None):
    connection = db.connect()

    if connection is None:
        raise RuntimeError("Could not connect to MySQL.")

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(query, values or ())
        return pd.DataFrame(cursor.fetchall())
    finally:
        cursor.close()


def run_manager_action(action):
    output = StringIO()

    with redirect_stdout(output):
        action()

    message = output.getvalue().strip()

    if "successfully" in message.lower():
        st.success(message)
    elif message:
        st.error(message)
    else:
        st.info("Operation completed. Refresh the records to verify.")


def show_table(data):
    if data.empty:
        st.info("No records are currently available in this table.")
    else:
        st.dataframe(data, use_container_width=True, hide_index=True)


try:
    departments = get_data(
        "SELECT department_id, department_name FROM employee_oltp_v2.departments"
    )

    employees = get_data(
        "SELECT employee_id, name, email, hire_date, department_id, "
        "job_role, job_level, salary, employment_status, attrition "
        "FROM employee_oltp_v2.employees"
    )

    projects = get_data(
        "SELECT project_id, project_name, project_status, department_id, "
        "start_date, end_date FROM employee_oltp_v2.projects"
    )

    reviews = get_data(
        "SELECT review_id, employee_id, project_id, review_date, "
        "performance_score, rating, reviewer_name "
        "FROM employee_oltp_v2.reviews"
    )

    st.sidebar.success("MySQL database connected")

except Exception as error:
    st.sidebar.error("Database connection failed")
    st.error(f"Unable to load project data: {error}")
    st.stop()


page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Employees",
        "Projects",
        "Performance Reviews",
        "Analytics"
    ]
)


# DASHBOARD

if page == "Dashboard":

    st.header("Dashboard Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Employees", len(employees))
    col2.metric("Total Departments", len(departments))
    col3.metric("Total Projects", len(projects))
    col4.metric("Total Reviews", len(reviews))

    st.subheader("Recent Employees")
    show_table(employees.head(10))

    st.subheader("Project Overview")
    show_table(projects.head(10))


# EMPLOYEE MANAGEMENT

elif page == "Employees":

    st.header("Employee Management")

    st.subheader("Employee Records")
    show_table(employees)

    st.divider()

    st.subheader("Add Employee")

    if departments.empty:
        st.warning(
            "No departments exist yet. Restore the original project data "
            "before adding employees."
        )
    else:
        with st.form("add_employee_form"):

            employee_id = st.number_input(
                "Employee ID", min_value=1, step=1
            )
            name = st.text_input("Employee Name")
            email = st.text_input("Email")
            hire_date = st.date_input("Hire Date")

            department_options = {
                row["department_name"]: row["department_id"]
                for _, row in departments.iterrows()
            }

            department_name = st.selectbox(
                "Department", list(department_options.keys())
            )

            job_role = st.text_input("Job Role")
            job_level = st.selectbox("Job Level", [1, 2, 3, 4, 5])
            salary = st.number_input("Salary", min_value=0.0, step=1000.0)
            employment_status = st.selectbox(
                "Employment Status", ["Active", "Inactive"]
            )
            attrition = st.selectbox("Attrition", ["Yes", "No"])
            phone = st.text_input("Phone")
            gender = st.text_input("Gender")

            has_dob = st.checkbox("Enter Date of Birth")
            date_of_birth = (
                st.date_input("Date of Birth") if has_dob else None
            )

            submitted = st.form_submit_button("Add Employee")

            if submitted:
                if not name.strip() or not email.strip() or not job_role.strip():
                    st.error("Please fill in all required fields.")
                else:
                    employee = Employee(
                        employee_id=int(employee_id),
                        name=name,
                        email=email,
                        hire_date=hire_date,
                        department_id=department_options[department_name],
                        job_role=job_role,
                        job_level=job_level,
                        salary=salary,
                        employment_status=employment_status,
                        attrition=attrition,
                        phone=phone or None,
                        gender=gender or None,
                        date_of_birth=date_of_birth
                    )

                    run_manager_action(
                        lambda: EmployeeManager().add_employee(employee)
                    )
                    st.rerun()

    st.divider()
    st.subheader("Update Employee")

    with st.form("update_employee_form"):
        update_id = st.number_input(
            "Employee ID to Update", min_value=1, step=1, key="update_emp_id"
        )
        new_role = st.text_input("New Job Role")
        new_level = st.selectbox(
            "New Job Level", [1, 2, 3, 4, 5], key="update_level"
        )
        new_salary = st.number_input(
            "New Salary", min_value=0.0, step=1000.0, key="update_salary"
        )

        update_submitted = st.form_submit_button("Update Employee")

        if update_submitted:
            if not new_role.strip():
                st.error("Enter a job role.")
            else:
                run_manager_action(
                    lambda: EmployeeManager().update_employee(
                        int(update_id), new_role, new_level, new_salary
                    )
                )
                st.rerun()

    st.divider()
    st.subheader("Delete Employee")

    with st.form("delete_employee_form"):
        delete_id = st.number_input(
            "Employee ID to Delete", min_value=1, step=1, key="delete_emp_id"
        )
        delete_submitted = st.form_submit_button("Delete Employee")

        if delete_submitted:
            run_manager_action(
                lambda: EmployeeManager().delete_employee(int(delete_id))
            )
            st.rerun()


# PROJECT MANAGEMENT

elif page == "Projects":

    st.header("Project Management")

    st.subheader("Project Records")
    show_table(projects)

    st.divider()
    st.subheader("Add Project")

    if departments.empty:
        st.warning("No departments are available for project creation.")
    else:
        with st.form("add_project_form"):

            project_id = st.number_input(
                "Project ID", min_value=1, step=1
            )
            project_name = st.text_input("Project Name")
            description = st.text_area("Project Description")
            status = st.selectbox(
                "Project Status", ["Planned", "Active", "Completed", "On Hold"]
            )

            department_options = {
                row["department_name"]: row["department_id"]
                for _, row in departments.iterrows()
            }

            department_name = st.selectbox(
                "Department", list(department_options.keys()),
                key="project_department"
            )

            start_date = st.date_input("Start Date")
            has_end_date = st.checkbox("Enter Project End Date")
            end_date = (
                st.date_input("End Date") if has_end_date else None
            )

            submitted = st.form_submit_button("Add Project")

            if submitted:
                if not project_name.strip():
                    st.error("Enter a project name.")
                elif end_date and end_date < start_date:
                    st.error("End date cannot be earlier than start date.")
                else:
                    project = Project(
                        project_id=int(project_id),
                        project_name=project_name,
                        description=description or None,
                        status=status,
                        department_id=department_options[department_name],
                        start_date=start_date,
                        end_date=end_date
                    )

                    run_manager_action(
                        lambda: ProjectManager().add_project(project)
                    )
                    st.rerun()

    st.divider()
    st.subheader("Update Project")

    with st.form("update_project_form"):
        update_id = st.number_input(
            "Project ID to Update", min_value=1, step=1, key="update_project_id"
        )
        update_name = st.text_input("New Project Name")
        update_description = st.text_area("New Description")
        update_status = st.selectbox(
            "New Status", ["Planned", "Active", "Completed", "On Hold"],
            key="update_project_status"
        )

        if departments.empty:
            st.form_submit_button("Update Project", disabled=True)
            update_submitted = False
        else:
            department_options = {
                row["department_name"]: row["department_id"]
                for _, row in departments.iterrows()
            }

            update_department = st.selectbox(
                "New Department", list(department_options.keys()),
                key="update_project_department"
            )
            update_start = st.date_input(
                "New Start Date", key="update_project_start"
            )
            has_update_end = st.checkbox(
                "Set End Date", key="has_update_project_end"
            )
            update_end = (
                st.date_input("New End Date", key="update_project_end")
                if has_update_end else None
            )

            update_submitted = st.form_submit_button("Update Project")

        if update_submitted:
            if not update_name.strip():
                st.error("Enter a project name.")
            elif update_end and update_end < update_start:
                st.error("End date cannot be earlier than start date.")
            else:
                run_manager_action(
                    lambda: ProjectManager().update_project(
                        int(update_id),
                        update_name,
                        update_description or None,
                        update_status,
                        department_options[update_department],
                        update_start,
                        update_end
                    )
                )
                st.rerun()

    st.divider()
    st.subheader("Delete Project")

    with st.form("delete_project_form"):
        delete_id = st.number_input(
            "Project ID to Delete", min_value=1, step=1,
            key="delete_project_id"
        )
        delete_submitted = st.form_submit_button("Delete Project")

        if delete_submitted:
            run_manager_action(
                lambda: ProjectManager().delete_project(int(delete_id))
            )
            st.rerun()


# PERFORMANCE REVIEWS

elif page == "Performance Reviews":

    st.header("Performance Reviews")

    st.subheader("Review Records")
    show_table(reviews)

    st.divider()
    st.subheader("Add Performance Review")

    if employees.empty:
        st.warning("Add or restore employees before creating reviews.")
    else:
        with st.form("add_review_form"):

            review_id = st.number_input(
                "Review ID", min_value=1, step=1
            )

            employee_options = {
                f'{row["name"]} ({row["employee_id"]})': row["employee_id"]
                for _, row in employees.iterrows()
            }

            employee_name = st.selectbox(
                "Employee", list(employee_options.keys())
            )

            project_options = {
                f'{row["project_name"]} ({row["project_id"]})': row["project_id"]
                for _, row in projects.iterrows()
            }

            project_name = st.selectbox(
                "Project (optional)",
                ["No Project"] + list(project_options.keys())
            )

            review_date = st.date_input("Review Date")
            score = st.slider("Performance Score", 1.0, 5.0, 3.0, 0.5)
            rating = st.selectbox(
                "Rating", ["Excellent", "Good", "Average", "Needs Improvement"]
            )
            feedback = st.text_area("Feedback")
            reviewer = st.text_input("Reviewer Name")

            submitted = st.form_submit_button("Add Review")

            if submitted:
                selected_project = (
                    project_options[project_name]
                    if project_name != "No Project" else None
                )

                review = Review(
                    review_id=int(review_id),
                    employee_id=employee_options[employee_name],
                    project_id=selected_project,
                    review_date=review_date,
                    performance_score=score,
                    rating=rating,
                    feedback=feedback or None,
                    reviewer_name=reviewer or None
                )

                run_manager_action(
                    lambda: ReviewManager().add_review(review)
                )
                st.rerun()

    st.divider()
    st.subheader("Update Review")

    with st.form("update_review_form"):
        review_id = st.number_input(
            "Review ID to Update", min_value=1, step=1,
            key="update_review_id"
        )
        new_score = st.slider(
            "New Performance Score", 1.0, 5.0, 3.0, 0.5,
            key="update_review_score"
        )
        new_rating = st.selectbox(
            "New Rating",
            ["Excellent", "Good", "Average", "Needs Improvement"],
            key="update_review_rating"
        )
        new_feedback = st.text_area(
            "New Feedback", key="update_review_feedback"
        )

        submitted = st.form_submit_button("Update Review")

        if submitted:
            run_manager_action(
                lambda: ReviewManager().update_review(
                    int(review_id), new_score, new_rating, new_feedback
                )
            )
            st.rerun()

    st.divider()
    st.subheader("Delete Review")

    with st.form("delete_review_form"):
        delete_id = st.number_input(
            "Review ID to Delete", min_value=1, step=1,
            key="delete_review_id"
        )
        submitted = st.form_submit_button("Delete Review")

        if submitted:
            run_manager_action(
                lambda: ReviewManager().delete_review(int(delete_id))
            )
            st.rerun()


# ANALYTICS

elif page == "Analytics":

    st.header("Employee Analytics")

    analytics = AnalyticsManager()

    st.subheader("Department-wise Attrition")

    attrition_data = pd.DataFrame(
        analytics.get_department_attrition()
    )

    if not attrition_data.empty:
        st.plotly_chart(
            px.bar(
                attrition_data,
                x="department_name",
                y="attrition_pct",
                title="Attrition Percentage by Department",
                labels={
                    "department_name": "Department",
                    "attrition_pct": "Attrition (%)"
                }
            ),
            use_container_width=True
        )
        show_table(attrition_data)
    else:
        st.info("No department attrition data is available.")

    st.divider()
    st.subheader("Yearly Performance")

    yearly_data = pd.DataFrame(
        analytics.get_yearly_performance()
    )

    if not yearly_data.empty:
        st.plotly_chart(
            px.line(
                yearly_data,
                x="year_number",
                y="average_score",
                markers=True,
                title="Average Performance Score by Year",
                labels={
                    "year_number": "Year",
                    "average_score": "Average Score"
                }
            ),
            use_container_width=True
        )
        show_table(yearly_data)
    else:
        st.info("No yearly performance data is available.")

    st.divider()
    st.subheader("Top Five Employees in Each Department")

    top_performers = pd.DataFrame(
        analytics.get_top_performers()
    )
    show_table(top_performers)

    st.divider()
    st.subheader("Project Workload")

    workload = pd.DataFrame(
        analytics.get_project_workload()
    )

    if not workload.empty:
        st.plotly_chart(
            px.bar(
                workload,
                x="project_name",
                y="active_allocation_points",
                title="Active Project Allocations",
                labels={
                    "project_name": "Project",
                    "active_allocation_points": "Allocation (%)"
                }
            ),
            use_container_width=True
        )
        show_table(workload)
    else:
        st.info("No project workload data is available.")

    st.divider()
    st.subheader("Latest Employee Reviews")

    latest_reviews = pd.DataFrame(
        analytics.get_latest_reviews()
    )
    show_table(latest_reviews)


st.sidebar.divider()
st.sidebar.caption("Employee Analytics Data Warehouse")
