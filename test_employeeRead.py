
from src.db_manager import EmployeeManager

manager = EmployeeManager()

employee = manager.get_employee(999999)

if employee is not None:
    print("\nEmployee Details")
    employee.display_details()
