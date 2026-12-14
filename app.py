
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


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Employee Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("Employee Analytics Dashboard")
st.caption("Employee Management and Data Warehouse Analytics")

db = DatabaseConnection()


# --------------------------------------------------
# DATABASE HELPER FUNCTIONS
# --------------------------------------------------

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
        st.info("No records are currently available.")
    else:
        st.dataframe(
            data,
            use_container_width=True,
            hide_index=True
        )


# --------------------------------------------------
# SCD TYPE 2 USING SURROGATE KEY
# --------------------------------------------------

def update_employee_scd2(
    employee_id,
    department_id,
    job_role,
    job_level,
    salary
):
    connection = db.connect()

    if connection is None:
        raise RuntimeError("Database connection unavailable.")

    cursor = connection.cursor(dictionary=True)

    try:
        connection.commit()
        connection.start_transaction()

        # Get employee details from OLTP
        cursor.execute(
            """
            SELECT employee_id, name, email, department_id,
                   job_role, job_level, salary,
                   employment_status, hire_date
            FROM employee_oltp_v2.employees
            WHERE employee_id = %s
            FOR UPDATE
            """,
            (employee_id,)
        )

        employee = cursor.fetchone()

        if employee is None:
            raise ValueError("Employee not found in OLTP.")

        # Find the department surrogate key
        cursor.execute(
            """
            SELECT department_key
            FROM employee_olap_v2.dim_department
            WHERE department_id = %s
            """,
            (department_id,)
        )

        department = cursor.fetchone()

        if department is None:
            raise ValueError(
                "Selected department is not available in OLAP."
            )

        new_department_key = department["department_key"]

        # Get the current employee version
        cursor.execute(
            """
            SELECT employee_key, employee_id, department_key,
                   job_role, job_level, salary,
                   effective_start_date, source_system
            FROM employee_olap_v2.dim_employee
            WHERE employee_id = %s
              AND is_current = 1
            FOR UPDATE
            """,
            (employee_id,)
        )

        current = cursor.fetchone()

        if current is None:
            raise ValueError(
                "No current employee version found in OLAP. "
                "Check whether this employee has been loaded through ETL."
            )

        # Check whether tracked values have changed
        changed = (
            current["department_key"] != new_department_key
            or current["job_role"] != job_role
            or current["job_level"] != job_level
            or float(current["salary"]) != float(salary)
        )

        if not changed:
            raise ValueError("No changes detected for this employee.")

        # Generate the effective start date for the new version
        cursor.execute(
            """
            SELECT GREATEST(
                CURDATE(),
                DATE_ADD(%s, INTERVAL 1 DAY)
            ) AS new_start_date
            """,
            (current["effective_start_date"],)
        )

        new_start_date = cursor.fetchone()["new_start_date"]

        # Close the old version using its surrogate key
        cursor.execute(
            """
            UPDATE employee_olap_v2.dim_employee
            SET effective_end_date = DATE_SUB(%s, INTERVAL 1 DAY),
                is_current = 0
            WHERE employee_key = %s
              AND is_current = 1
            """,
            (
                new_start_date,
                current["employee_key"]
            )
        )

        if cursor.rowcount != 1:
            raise RuntimeError(
                "Could not close the previous employee version."
            )

        # Insert the new version.
        # employee_key is intentionally not included.
        # MySQL generates a new AUTO_INCREMENT surrogate key.
        cursor.execute(
            """
            INSERT INTO employee_olap_v2.dim_employee
            (
                employee_id,
                employee_name,
                email,
                department_key,
                job_role,
                job_level,
                salary,
                employment_status,
                hire_date,
                effective_start_date,
                effective_end_date,
                is_current,
                source_system
            )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, NULL, 1, %s
            )
            """,
            (
                employee["employee_id"],
                employee["name"],
                employee["email"],
                new_department_key,
                job_role,
                job_level,
                salary,
                employee["employment_status"],
                employee["hire_date"],
                new_start_date,
                current["source_system"]
            )
        )

        # Capture the newly generated surrogate key
        new_employee_key = cursor.lastrowid

        if not new_employee_key:
            raise RuntimeError(
                "New employee surrogate key was not generated."
            )

        # Update the operational OLTP record
        cursor.execute(
            """
            UPDATE employee_oltp_v2.employees
            SET department_id = %s,
                job_role = %s,
                job_level = %s,
                salary = %s
            WHERE employee_id = %s
            """,
            (
                department_id,
                job_role,
                job_level,
                salary,
                employee_id
            )
        )

        connection.commit()

        return new_employee_key

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()


# --------------------------------------------------
# LOAD PROJECT DATA
# --------------------------------------------------

try:
    departments = get_data(
        """
        SELECT department_id, department_name
        FROM employee_oltp_v2.departments
        ORDER BY department_name
        """
    )

    employees = get_data(
        """
        SELECT employee_id, name, email, hire_date,
               department_id, job_role, job_level,
               salary, employment_status, attrition
        FROM employee_oltp_v2.employees
        ORDER BY employee_id
        """
    )

    projects = get_data(
        """
        SELECT project_id, project_name, project_status,
               department_id, start_date, end_date
        FROM employee_oltp_v2.projects
        ORDER BY project_id
        """
    )

    reviews = get_data(
        """
        SELECT review_id, employee_id, project_id,
               review_date, performance_score,
               rating, reviewer_name
        FROM employee_oltp_v2.reviews
        ORDER BY review_date DESC
        """
    )

    st.sidebar.success("MySQL database connected")

except Exception as error:
    st.sidebar.error("Database connection failed")
    st.error(f"Unable to load project data: {error}")
    st.stop()


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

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


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.header("Dashboard Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Employees", len(employees))
    col2.metric("Total Departments", len(departments))
    col3.metric("Total Projects", len(projects))
    col4.metric("Total Reviews", len(reviews))

    st.divider()

    st.subheader("Recent Employees")
    show_table(employees.head(10))

    st.subheader("Project Overview")
    show_table(projects.head(10))


# --------------------------------------------------
# EMPLOYEE MANAGEMENT
# --------------------------------------------------

elif page == "Employees":

    st.header("Employee Management")

    st.subheader("Employee Records")
    show_table(employees)

    st.divider()

    # ADD EMPLOYEE

    st.subheader("Add Employee")

    if departments.empty:
        st.warning("No departments are available.")

    else:

        department_options = {
            row["department_name"]: row["department_id"]
            for _, row in departments.iterrows()
        }

        with st.form("add_employee_form"):

            employee_id = st.number_input(
                "Employee ID",
                min_value=1,
                step=1
            )

            name = st.text_input("Employee Name")
            email = st.text_input("Email")
            hire_date = st.date_input("Hire Date")

            department_name = st.selectbox(
                "Department",
                list(department_options.keys())
            )

            job_role = st.text_input("Job Role")

            job_level = st.selectbox(
                "Job Level",
                [1, 2, 3, 4, 5]
            )

            salary = st.number_input(
                "Salary",
                min_value=0.0,
                step=1000.0
            )

            employment_status = st.selectbox(
                "Employment Status",
                ["Active", "Inactive"]
            )

            attrition = st.selectbox(
                "Attrition",
                ["Yes", "No"]
            )

            phone = st.text_input("Phone")
            gender = st.text_input("Gender")

            has_dob = st.checkbox("Enter Date of Birth")

            date_of_birth = (
                st.date_input("Date of Birth")
                if has_dob else None
            )

            submitted = st.form_submit_button("Add Employee")

            if submitted:

                if (
                    not name.strip()
                    or not email.strip()
                    or not job_role.strip()
                ):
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

    # UPDATE EMPLOYEE WITH SCD TYPE 2

    st.subheader("Update Employee - SCD Type 2")

    st.caption(
        "Changing the department, job role, job level or salary "
        "creates a new employee version with a new surrogate key."
    )

    if employees.empty or departments.empty:

        st.warning(
            "Employees and departments are required for this operation."
        )

    else:

        employee_options = {
            f'{row["name"]} ({row["employee_id"]})': row["employee_id"]
            for _, row in employees.iterrows()
        }

        department_options = {
            row["department_name"]: row["department_id"]
            for _, row in departments.iterrows()
        }

        with st.form("update_employee_scd2_form"):

            selected_employee = st.selectbox(
                "Select Employee",
                list(employee_options.keys())
            )

            selected_id = employee_options[selected_employee]

            employee_row = employees[
                employees["employee_id"] == selected_id
            ].iloc[0]

            department_names = list(department_options.keys())

            current_department = departments[
                departments["department_id"]
                == employee_row["department_id"]
            ]

            current_department_name = (
                current_department.iloc[0]["department_name"]
                if not current_department.empty
                else department_names[0]
            )

            selected_department = st.selectbox(
                "Department",
                department_names,
                index=(
                    department_names.index(current_department_name)
                    if current_department_name in department_names
                    else 0
                )
            )

            new_role = st.text_input(
                "Job Role",
                value=str(employee_row["job_role"] or "")
            )

            new_level = st.selectbox(
                "Job Level",
                [1, 2, 3, 4, 5],
                index=(
                    [1, 2, 3, 4, 5].index(int(employee_row["job_level"]))
                    if employee_row["job_level"] in [1, 2, 3, 4, 5]
                    else 0
                )
            )

            new_salary = st.number_input(
                "Salary",
                min_value=0.0,
                value=float(employee_row["salary"] or 0),
                step=1000.0
            )

            update_submitted = st.form_submit_button(
                "Update Employee and Create SCD2 Version"
            )

            if update_submitted:

                if not new_role.strip():
                    st.error("Enter a job role.")

                else:

                    try:
                        new_key = update_employee_scd2(
                            employee_id=selected_id,
                            department_id=department_options[
                                selected_department
                            ],
                            job_role=new_role,
                            job_level=new_level,
                            salary=new_salary
                        )

                        st.success(
                            "Employee updated successfully. "
                            f"New employee surrogate key: {new_key}"
                        )

                        st.rerun()

                    except Exception as error:
                        st.error(
                            f"Unable to update employee: {error}"
                        )

    st.divider()

    # EMPLOYEE SCD TYPE 2 HISTORY

    st.subheader("Employee SCD Type 2 History")

    if not employees.empty:

        history_employee = st.selectbox(
            "Select Employee to View History",
            list(employee_options.keys()),
            key="history_employee"
        )

        history_id = employee_options[history_employee]

        if st.button("View Employee History"):

            try:
                history = get_data(
                    """
                    SELECT
                        e.employee_key,
                        e.employee_id,
                        e.employee_name,
                        d.department_name,
                        e.job_role,
                        e.job_level,
                        e.salary,
                        e.effective_start_date,
                        e.effective_end_date,
                        e.is_current
                    FROM employee_olap_v2.dim_employee e
                    JOIN employee_olap_v2.dim_department d
                        ON e.department_key = d.department_key
                    WHERE e.employee_id = %s
                    ORDER BY e.effective_start_date
                    """,
                    (history_id,)
                )

                show_table(history)

            except Exception as error:
                st.error(
                    f"Unable to retrieve history: {error}"
                )

    st.divider()

    # DELETE EMPLOYEE

    st.subheader("Delete Employee")

    with st.form("delete_employee_form"):

        delete_id = st.number_input(
            "Employee ID to Delete",
            min_value=1,
            step=1,
            key="delete_emp_id"
        )

        delete_submitted = st.form_submit_button("Delete Employee")

        if delete_submitted:

            run_manager_action(
                lambda: EmployeeManager().delete_employee(
                    int(delete_id)
                )
            )

            st.rerun()


# --------------------------------------------------
# PROJECT MANAGEMENT
# --------------------------------------------------

elif page == "Projects":

    st.header("Project Management")

    st.subheader("Project Records")
    show_table(projects)

    st.divider()

    # ADD PROJECT

    st.subheader("Add Project")

    if departments.empty:

        st.warning("No departments are available.")

    else:

        department_options = {
            row["department_name"]: row["department_id"]
            for _, row in departments.iterrows()
        }

        with st.form("add_project_form"):

            project_id = st.number_input(
                "Project ID",
                min_value=1,
                step=1
            )

            project_name = st.text_input("Project Name")
            description = st.text_area("Project Description")

            status = st.selectbox(
                "Project Status",
                ["Planned", "Active", "Completed", "On Hold"]
            )

            department_name = st.selectbox(
                "Department",
                list(department_options.keys())
            )

            start_date = st.date_input("Start Date")

            has_end_date = st.checkbox("Enter Project End Date")

            end_date = (
                st.date_input("End Date")
                if has_end_date else None
            )

            submitted = st.form_submit_button("Add Project")

            if submitted:

                if not project_name.strip():
                    st.error("Enter a project name.")

                elif end_date and end_date < start_date:
                    st.error(
                        "End date cannot be earlier than start date."
                    )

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

    # UPDATE PROJECT

    st.subheader("Update Project")

    if not departments.empty:

        department_options = {
            row["department_name"]: row["department_id"]
            for _, row in departments.iterrows()
        }

        with st.form("update_project_form"):

            update_id = st.number_input(
                "Project ID to Update",
                min_value=1,
                step=1,
                key="update_project_id"
            )

            update_name = st.text_input("New Project Name")
            update_description = st.text_area("New Description")

            update_status = st.selectbox(
                "New Status",
                ["Planned", "Active", "Completed", "On Hold"],
                key="update_project_status"
            )

            update_department = st.selectbox(
                "New Department",
                list(department_options.keys()),
                key="update_project_department"
            )

            update_start = st.date_input(
                "New Start Date",
                key="update_project_start"
            )

            has_update_end = st.checkbox(
                "Set End Date",
                key="has_update_project_end"
            )

            update_end = (
                st.date_input(
                    "New End Date",
                    key="update_project_end"
                )
                if has_update_end else None
            )

            update_submitted = st.form_submit_button("Update Project")

            if update_submitted:

                if not update_name.strip():
                    st.error("Enter a project name.")

                elif update_end and update_end < update_start:
                    st.error(
                        "End date cannot be earlier than start date."
                    )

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

    # DELETE PROJECT

    st.subheader("Delete Project")

    with st.form("delete_project_form"):

        delete_id = st.number_input(
            "Project ID to Delete",
            min_value=1,
            step=1,
            key="delete_project_id"
        )

        delete_submitted = st.form_submit_button("Delete Project")

        if delete_submitted:

            run_manager_action(
                lambda: ProjectManager().delete_project(
                    int(delete_id)
                )
            )

            st.rerun()


# --------------------------------------------------
# PERFORMANCE REVIEWS
# --------------------------------------------------

elif page == "Performance Reviews":

    st.header("Performance Reviews")

    st.subheader("Review Records")
    show_table(reviews)

    st.divider()

    # ADD REVIEW

    st.subheader("Add Performance Review")

    if employees.empty:

        st.warning(
            "Employees are required before creating reviews."
        )

    else:

        employee_options = {
            f'{row["name"]} ({row["employee_id"]})': row["employee_id"]
            for _, row in employees.iterrows()
        }

        project_options = {
            f'{row["project_name"]} ({row["project_id"]})': row["project_id"]
            for _, row in projects.iterrows()
        }

        with st.form("add_review_form"):

            review_id = st.number_input(
                "Review ID",
                min_value=1,
                step=1
            )

            employee_name = st.selectbox(
                "Employee",
                list(employee_options.keys())
            )

            project_name = st.selectbox(
                "Project (optional)",
                ["No Project"] + list(project_options.keys())
            )

            review_date = st.date_input("Review Date")

            score = st.slider(
                "Performance Score",
                1.0,
                5.0,
                3.0,
                0.5
            )

            rating = st.selectbox(
                "Rating",
                [
                    "Excellent",
                    "Good",
                    "Average",
                    "Needs Improvement"
                ]
            )

            feedback = st.text_area("Feedback")
            reviewer = st.text_input("Reviewer Name")

            submitted = st.form_submit_button("Add Review")

            if submitted:

                selected_project = (
                    project_options[project_name]
                    if project_name != "No Project"
                    else None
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

    # UPDATE REVIEW

    st.subheader("Update Review")

    with st.form("update_review_form"):

        review_id = st.number_input(
            "Review ID to Update",
            min_value=1,
            step=1,
            key="update_review_id"
        )

        new_score = st.slider(
            "New Performance Score",
            1.0,
            5.0,
            3.0,
            0.5,
            key="update_review_score"
        )

        new_rating = st.selectbox(
            "New Rating",
            [
                "Excellent",
                "Good",
                "Average",
                "Needs Improvement"
            ],
            key="update_review_rating"
        )

        new_feedback = st.text_area(
            "New Feedback",
            key="update_review_feedback"
        )

        submitted = st.form_submit_button("Update Review")

        if submitted:

            run_manager_action(
                lambda: ReviewManager().update_review(
                    int(review_id),
                    new_score,
                    new_rating,
                    new_feedback
                )
            )

            st.rerun()

    st.divider()

    # DELETE REVIEW

    st.subheader("Delete Review")

    with st.form("delete_review_form"):

        delete_id = st.number_input(
            "Review ID to Delete",
            min_value=1,
            step=1,
            key="delete_review_id"
        )

        submitted = st.form_submit_button("Delete Review")

        if submitted:

            run_manager_action(
                lambda: ReviewManager().delete_review(
                    int(delete_id)
                )
            )

            st.rerun()


# --------------------------------------------------
# ANALYTICS
# --------------------------------------------------

elif page == "Analytics":

    st.header("Employee Analytics")

    analytics = AnalyticsManager()

    # DEPARTMENT ATTRITION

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
        st.info(
            "No department attrition data is available."
        )

    st.divider()

    # YEARLY PERFORMANCE

    st.subheader("Year-over-Year Performance")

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
        st.info(
            "No yearly performance data is available."
        )

    st.divider()

    # TOP PERFORMERS

    st.subheader("Top Five Employees in Each Department")

    top_performers = pd.DataFrame(
        analytics.get_top_performers()
    )

    show_table(top_performers)

    st.divider()

    # PROJECT WORKLOAD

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
        st.info(
            "No project workload data is available."
        )

    st.divider()

    # LATEST REVIEWS

    st.subheader("Latest Employee Reviews")

    latest_reviews = pd.DataFrame(
        analytics.get_latest_reviews()
    )

    show_table(latest_reviews)


# --------------------------------------------------
# SIDEBAR FOOTER
# --------------------------------------------------

st.sidebar.divider()
st.sidebar.caption("Employee Analytics Data Warehouse")
