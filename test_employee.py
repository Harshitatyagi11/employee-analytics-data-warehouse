
from src.db_manager import Employee, EmployeeManager

# Create a test employee
employee = Employee(
    employee_id=999999,
    name="Test Employee",
    email="testemployee999999@gmail.com",
    hire_date="2026-12-12",
    department_id=1,
    job_role="Software Engineer",
    job_level=2,
    salary=600000,
    employment_status="Active",
    attrition="No"
)

# Create EmployeeManager object
manager = EmployeeManager()

# Insert employee into MySQL
manager.add_employee(employee)
