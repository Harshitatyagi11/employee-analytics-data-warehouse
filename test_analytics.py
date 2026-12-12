
from src.db_manager import AnalyticsManager

manager = AnalyticsManager()

# 1. Yearly performance
print("\n1. YEARLY PERFORMANCE")
yearly_data = manager.get_yearly_performance()

for row in yearly_data:
    print(row)

# 2. Top performers
print("\n2. TOP PERFORMERS")
top_performers = manager.get_top_performers()

for row in top_performers[:10]:
    print(row)

# 3. Department attrition
print("\n3. DEPARTMENT ATTRITION")
attrition_data = manager.get_department_attrition()

for row in attrition_data:
    print(row)

# 4. Project workload
print("\n4. PROJECT WORKLOAD")
project_data = manager.get_project_workload()

for row in project_data[:10]:
    print(row)

# 5. Latest reviews
print("\n5. LATEST REVIEWS")
latest_reviews = manager.get_latest_reviews()

for row in latest_reviews[:10]:
    print(row)
