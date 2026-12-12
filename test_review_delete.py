
from src.db_manager import ReviewManager

manager = ReviewManager()

# Delete the test review
manager.delete_review(999999)

# Verify deletion
review = manager.get_review(999999)

if review is None:
    print("Review deletion verified.")
