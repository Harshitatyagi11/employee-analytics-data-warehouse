
from src.db_manager import Review, ReviewManager

# Create a test review
review = Review(
    review_id=999999,
    employee_id=2,
    project_id=3,
    review_date="2026-12-12",
    performance_score=4.2,
    rating="Excellent",
    feedback="Good performance and teamwork.",
    reviewer_name="Test Reviewer"
)

# Create ReviewManager object
manager = ReviewManager()

# Add review
manager.add_review(review)

# Retrieve review
result = manager.get_review(999999)

if result is not None:
    print("\nReview Details")
    result.display_details()
