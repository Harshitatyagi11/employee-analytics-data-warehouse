# Phase 3 – Python OOP Implementation

## 1. Overview

Phase 3 focuses on implementing the application logic using **Python Object-Oriented Programming (OOP)** and integrating the Python application with the MySQL database.

The implementation provides database connectivity, entity classes, manager classes, CRUD operations, and analytical methods. It acts as the backend layer of the Enterprise Employee Analytics & Data Warehouse System.

## 2. Objectives

- Establish connectivity between Python and MySQL.
- Implement Python classes for employees, projects, and performance reviews.
- Apply Object-Oriented Programming concepts.
- Implement CRUD operations using manager classes.
- Execute analytical queries from Python.
- Manage database transactions and exceptions.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| MySQL | Database management |
| MySQL Connector/Python | Database connectivity |
| python-dotenv | Loading database configuration |
| SQL | Database queries and operations |

## 4. Project Structure

```text
employee-analytics-data-warehouse/
│
├── src/
│   ├── config.py
│   └── db_manager.py
│
├── .env
├── .env.example
│
├── test_mysql.py
├── test_employee.py
├── test_employeeRead.py
├── test_employee_update.py
├── test_employee_delete.py
├── test_project.py
├── test_project_delete.py
├── test_review.py
├── test_review_update.py
├── test_review_delete.py
└── test_analytics.py
```

## 5. Database Connectivity

Implemented the `DatabaseConnection` class to establish and manage the connection between Python and MySQL.

### Singleton Design Pattern

The Singleton pattern ensures that only one instance of the `DatabaseConnection` class is created.

**Key methods:**

- `__new__()` – Controls instance creation.
- `__init__()` – Initializes the connection attribute once.
- `connect()` – Establishes or reuses the database connection.
- `close()` – Closes the active database connection.

Database credentials are maintained in environment variables and loaded through the configuration module.

## 6. Entity Classes

Created Python classes to represent the main entities of the system.

### Employee

Represents employee information, including:

- Employee ID
- Name
- Email
- Department ID
- Job role
- Job level
- Salary
- Employment status

### Project

Represents project information, including:

- Project ID
- Project name
- Description
- Department ID
- Project status
- Start date
- End date

### Review

Represents employee performance review information, including:

- Review ID
- Employee ID
- Project ID
- Review date
- Performance score
- Rating
- Feedback
- Reviewer name

Each entity class uses a constructor (`__init__()`) to initialize its attributes and a `display_details()` method to display its information.

## 7. Manager Classes and CRUD Operations

Manager classes handle database operations for their respective entities.

### EmployeeManager

- `add_employee()`
- `get_employee()`
- `update_employee()`
- `delete_employee()`

### ProjectManager

- `add_project()`
- `get_project()`
- `update_project()`
- `delete_project()`

### ReviewManager

- `add_review()`
- `get_review()`
- `update_review()`
- `delete_review()`

### CRUD Operations

| Operation | Description |
|---|---|
| Create | Insert new records into the database |
| Read | Retrieve existing records |
| Update | Modify existing records |
| Delete | Remove records from the database |

### Transaction Management

The manager classes use:

- Parameterized SQL queries to execute database operations.
- `commit()` to save successful transactions.
- `rollback()` to undo failed transactions.
- `finally` blocks to ensure cursor cleanup.

## 8. AnalyticsManager

Implemented the `AnalyticsManager` class to retrieve business insights from the OLTP database and Data Warehouse.

The following analytical methods were implemented:

| Method | Purpose |
|---|---|
| `get_yearly_performance()` | Retrieves yearly employee performance
