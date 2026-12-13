# Enterprise Employee Analytics & Data Warehouse System

## 1. Project Overview

The **Enterprise Employee Analytics & Data Warehouse System** is a data-driven application designed to manage employee information, projects, performance reviews, and workforce analytics.

The project combines an Online Transaction Processing (OLTP) database with a Data Warehouse (OLAP) architecture. It uses Python for database operations and business logic, and Streamlit to provide an interactive dashboard for managing records and visualizing business insights.

The system helps organizations monitor employee performance, analyze department-wise attrition, track project workloads, and make data-driven decisions.

## 2. Project Objectives

- Design and implement an employee management database.
- Develop an OLTP database for operational transactions.
- Build a Data Warehouse for analytical processing.
- Implement ETL processes for data extraction, transformation, and loading.
- Apply Python Object-Oriented Programming (OOP) principles.
- Implement CRUD operations for employees, projects, and performance reviews.
- Generate business insights through analytical queries.
- Develop an interactive dashboard using Streamlit.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| MySQL | Relational database management |
| SQL | Database design, queries, procedures, and analytics |
| Python | Application logic and data processing |
| Python OOP | Entity and manager class implementation |
| MySQL Connector | Python–MySQL connectivity |
| Pandas | Data manipulation and tabular representation |
| Streamlit | Interactive web application |
| Plotly Express | Data visualization |
| Faker | Synthetic data generation |
| Git and GitHub | Version control and collaboration |

## 4. Project Architecture

The system follows a layered architecture:

1. **Data Layer:** Stores employee, department, project, and review information.
2. **OLTP Layer:** Handles operational database transactions.
3. **Data Warehouse Layer:** Stores structured data for analytical queries.
4. **ETL Layer:** Extracts, transforms, and loads data between database layers.
5. **Application Layer:** Implements Python OOP classes and database operations.
6. **Presentation Layer:** Provides an interactive Streamlit dashboard.

## 5. Project Phases

### Phase 1 – Database Foundation and OLTP Design

- Established the project database structure.
- Designed relational database tables.
- Implemented employee and department-related data structures.
- Defined primary keys and foreign key relationships.
- Developed SQL scripts for database creation and operational data management.

### Phase 2 – Data Warehouse and ETL Implementation

- Designed the analytical Data Warehouse.
- Implemented OLAP structures and analytical schemas.
- Prepared staging tables for incoming data.
- Developed data loading and ETL procedures.
- Created SQL-based analytics for business reporting.

### Phase 3 – Python OOP Implementation

Implemented the application logic using Python Object-Oriented Programming.

**Database Connectivity**
- Implemented the `DatabaseConnection` Singleton class.
- Established connectivity between Python and MySQL.
- Managed database connections and cursors.

**Entity Classes**
- `Employee`
- `Project`
- `Review`

**Manager Classes**
- `EmployeeManager`
- `ProjectManager`
- `ReviewManager`

Implemented CRUD operations:
- Create records.
- Read records.
- Update records.
- Delete records.

**Analytics Manager**

Implemented analytical methods for:
- Yearly employee performance.
- Top-performing employees.
- Department-wise attrition.
- Project workload.
- Latest employee reviews.

### Phase 4 – Streamlit Frontend Development

Developed an interactive web application using Streamlit and integrated it with the Python backend and MySQL database.

The application contains five main sections:

**1. Dashboard**
- Total employees.
- Total departments.
- Total projects.
- Total performance reviews.
- Recent employee and project records.

**2. Employee Management**
- View employee records.
- Add employees.
- Update employee information.
- Delete employee records.

**3. Project Management**
- View project records.
- Add projects.
- Update project details.
- Delete projects.

**4. Performance Reviews**
- View performance reviews.
- Add new reviews.
- Update review information.
- Delete reviews.

**5. Analytics**
- Department-wise attrition visualization.
- Yearly employee performance analysis.
- Top five employees in each department.
- Project workload analysis.
- Latest employee reviews.

## 6. Repository Structure

```text
employee-analytics-data-warehouse/
│
├── data/
│   ├── raw/
│   └── generated/
│
├── diagrams/
│
├── sql/
│   ├── 01_staging.sql
│   ├── 02_oltp.sql
│   ├── 03_olap.sql
│   ├── 04_load_oltp.sql
│   ├── 05_etl_procedures.sql
│   └── 06_analytics.sql
│
├── src/
│   └── Python application modules
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
└── Test files
```

## 7. Installation and Setup

### Prerequisites

Ensure the following are installed:

- Python 3.11 or later.
- MySQL Server.
- MySQL Workbench (optional, for database management).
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

Create a `.env` file using the provided example:

```powershell
Copy-Item .env.example .env
```

Update the `.env` file with your local MySQL database credentials.

**Important:** Do not commit or upload the `.env` file to GitHub. Keep database credentials private.

### Step 5: Set Up the Database

Execute the SQL scripts in MySQL Workbench in the appropriate order:

1. `01_staging.sql`
2. `02_oltp.sql`
3. `03_olap.sql`
4. `04_load_oltp.sql`
5. `05_etl_procedures.sql`
6. `06_analytics.sql`

Ensure that the required database tables, procedures, and data are available before running the application.

### Step 6: Run the Streamlit Application

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

```text
http://localhost:8501
```

## 8. Application Features

| Feature | Description |
|---|---|
| Employee Management | Manage employee information using CRUD operations |
| Project Management | Maintain project details and status |
| Performance Reviews | Manage employee performance records |
| Dashboard | Display key workforce metrics |
| Attrition Analysis | Analyze employee attrition across departments |
| Performance Analysis | Track yearly performance and top performers |
| Project Workload | Analyze active project allocations |

## 9. Testing

The project includes Python test scripts for validating:

- MySQL database connectivity.
- Employee CRUD operations.
- Project CRUD operations.
- Performance review CRUD operations.
- Analytical queries.

The Streamlit application can also be tested by navigating through its sections and verifying database operations and visualizations.

## 10. Version Control and Collaboration

Git and GitHub are used for collaborative development and version control.

The project follows a feature-branch workflow:

1. Create a feature branch.
2. Implement the assigned functionality.
3. Commit and push changes.
4. Create a Pull Request.
5. Review and merge changes into the main branch.

## 11. Expected Outcome

The system provides an integrated solution for employee data management and workforce analytics.

It combines operational database management, data warehousing, ETL processing, Python OOP implementation, and interactive visualizations to support informed organizational decision-making.

## 12. Future Enhancements

- Deploy the application to a cloud platform.
- Implement user authentication and role-based access.
- Add automated ETL scheduling.
- Introduce advanced workforce analytics.
- Improve dashboard filtering and reporting capabilities.

---

**Project:** Enterprise Employee Analytics & Data Warehouse System

**Repository:** https://github.com/Harshitatyagi11/employee-analytics-data-warehouse
