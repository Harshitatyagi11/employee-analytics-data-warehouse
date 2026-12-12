
from src.db_manager import EmployeeManager

manager = EmployeeManager()

# Update employee details
manager.update_employee(
    employee_id=999999,
    job_role="Senior Software Engineer",
    job_level=3,
    salary=700000
)

# Retrieve updated employee
employee = manager.get_employee(999999)

if employee is not None:
    print("\nUpdated Employee Details")
    employee.display_details()
