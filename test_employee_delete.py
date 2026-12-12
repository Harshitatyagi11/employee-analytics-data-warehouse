
from src.db_manager import EmployeeManager

manager = EmployeeManager()

# Delete test employee
manager.delete_employee(999999)

# Check whether employee still exists
employee = manager.get_employee(999999)

if employee is None:
    print("Employee deletion verified.")
