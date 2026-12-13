# Phase 4 – Streamlit Frontend Development

## 1. Overview

Phase 4 focuses on developing an interactive web application for the Enterprise Employee Analytics & Data Warehouse System using **Streamlit**.

The frontend integrates with the Python backend developed in Phase 3 and the MySQL database to provide a user-friendly interface for managing employee records, projects, performance reviews, and workforce analytics.

Users can perform database operations and visualize important business insights through an interactive dashboard without directly executing SQL queries.

## 2. Objectives

- Develop an interactive web application using Streamlit.
- Integrate the frontend with the Python OOP backend.
- Establish database connectivity with MySQL.
- Provide interfaces for employee, project, and performance review management.
- Implement CRUD operations through the user interface.
- Display workforce analytics using charts and tables.
- Present key organizational metrics through a dashboard.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Frontend web application |
| Pandas | Data manipulation and tabular representation |
| Plotly Express | Interactive data visualization |
| MySQL | Database management |
| MySQL Connector | Python–MySQL connectivity |
| Git and GitHub | Version control and collaboration |

## 4. Project Structure

```text
employee-analytics-data-warehouse/
│
├── app.py
│
├── src/
│   ├── config.py
│   └── db_manager.py
│
├── sql/
│
├── diagrams/
│
├── data/
│   ├── raw/
│   └── generated/
│
├── requirements.txt
├── .env.example
├── .gitignore
│
└── README_PHASE4.md
```

## 5. Application Architecture

The Streamlit application connects the user interface with the existing Python backend and MySQL database.

**Application Flow:**

1. Users interact with the Streamlit dashboard.
2. The application processes user inputs and selections.
3. Manager classes from Phase 3 execute the required database operations.
4. MySQL processes the queries and returns the results.
5. Pandas organizes retrieved records into DataFrames.
6. Streamlit displays the results through tables, metrics, and charts.

## 6. Application Modules

The application contains five main sections accessible through the sidebar navigation.

### 6.1 Dashboard

Provides an overview of the organization's workforce and project information.

**Features:**
- Displays total employees.
- Displays total departments.
- Displays total projects.
- Displays total performance reviews.
- Shows recent employee records.
- Shows project overview.

### 6.2 Employee Management

Provides an interface to manage employee information.

**Features:**
- View employee records.
- Add new employees.
- Update employee information.
- Delete employee records.

Employee details include employee ID, name, email, hire date, department, job role, job level, salary, employment status, attrition, phone number, gender, and optional date of birth.

### 6.3 Project Management

Provides an interface to manage organizational projects.

**Features:**
- View project records.
- Add new projects.
- Update project information.
- Delete projects.

Project details include project ID, project name, description, department, project status, start date, and optional end date.

### 6.4 Performance Reviews

Provides an interface to manage employee performance reviews.

**Features:**
- View performance review records.
- Add new performance reviews.
- Update review information.
- Delete reviews.

Review details include review ID, employee ID, project ID, review date, performance score, rating, feedback, and reviewer name.

### 6.5 Analytics

Displays workforce and project-related business insights through interactive charts and tables.

**Analytical Features:**

| Analysis | Description | Visualization |
|---|---|---|
| Department-wise Attrition | Analyzes attrition percentage across departments | Bar Chart |
| Yearly Performance | Displays average performance scores by year | Line Chart |
| Top Performers | Identifies the top five employees in each department | Data Table |
| Project Workload | Displays active project allocation points | Bar Chart |
| Latest Reviews | Retrieves the latest employee reviews | Data Table |

The analytics section uses the `AnalyticsManager` class implemented in Phase 3.

## 7. Backend Integration

The frontend reuses the Python classes developed in Phase 3.

The application imports:

- `DatabaseConnection`
- `Employee`
- `EmployeeManager`
- `Project`
- `ProjectManager`
- `Review`
- `ReviewManager`
- `AnalyticsManager`

These classes handle database connectivity, entity creation, CRUD operations, and analytical queries.

This integration avoids duplicating database management logic in the frontend.

## 8. Important Implementation Concepts

### Streamlit Page Configuration

Uses `st.set_page_config()` to configure the application title, page icon, and wide layout.

### Sidebar Navigation

Uses `st.sidebar.radio()` to allow users to navigate between the five application sections.

### Forms and User Inputs

Uses Streamlit forms, text inputs, select boxes, date inputs, sliders, and checkboxes to collect user information.

### Data Handling

Uses Pandas DataFrames to organize and display records retrieved from MySQL.

### Data Visualization

Uses Plotly Express to create interactive bar charts and line charts for workforce analytics.

### Error Handling

Uses exception handling to identify database connection and data-loading errors. The application also provides feedback for database operations.

### Data Refresh

Uses `st.rerun()` to refresh the application after database operations.

## 9. Installation and Execution

### Prerequisites

- Python 3.11 or later.
- MySQL Server.
- Required project database and tables.
- Git.
- Visual Studio Code (recommended).

### Step 1: Clone the Repository

```bash
git clone https://github.com/Harshitatyagi11/employee-analytics-data-warehouse.git
```

Navigate to the project directory:

```bash
cd employee-analytics-data-warehouse
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure Database Credentials

Create a `.env` file using the example configuration:

```powershell
Copy-Item .env.example .env
```

Update the `.env` file with the required MySQL credentials according to the project's configuration.

**Important:** Never upload the `.env` file or database credentials to GitHub.

### Step 5: Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal:

```text
http://localhost:8501
```

## 10. Testing and Validation

The application can be validated through the following activities:

- Verify successful MySQL database connectivity.
- Check whether dashboard metrics load correctly.
- Verify employee, project, and review records.
- Test adding, updating, and deleting records.
- Verify that database changes are reflected in the application.
- Check whether analytical charts and tables display correctly.
- Verify error messages for unsuccessful operations.

## 11. Outcome

Phase 4 provides an interactive frontend for the Enterprise Employee Analytics & Data Warehouse System.

The Streamlit application integrates the Python backend and MySQL database, enabling users to manage employee information, projects, and performance reviews while viewing workforce analytics through charts and tables.

It provides a user-friendly interface for accessing the functionality developed in the previous phases.

---

**Project:** Enterprise Employee Analytics & Data Warehouse System

**Phase:** Phase 4 – Streamlit Frontend Development

**Main Application File:** `app.py`
