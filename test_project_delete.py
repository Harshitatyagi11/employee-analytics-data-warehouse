
from src.db_manager import ProjectManager

manager = ProjectManager()

# Delete the test project
manager.delete_project(999999)

# Verify deletion
project = manager.get_project(999999)

if project is None:
    print("Project deletion verified.")
