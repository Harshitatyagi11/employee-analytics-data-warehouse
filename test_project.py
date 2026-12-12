
from src.db_manager import ProjectManager

manager = ProjectManager()

# Update project details
manager.update_project(
    project_id=999999,
    project_name="Employee Analytics Dashboard",
    description="Project updated for testing CRUD operations",
    status="Active",
    department_id=1,
    start_date="2026-12-12",
    end_date=None
)

# Retrieve updated project
project = manager.get_project(999999)

if project is not None:
    print("\nUpdated Project Details")
    project.display_details()
