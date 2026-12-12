
from src.db_manager import ReviewManager

manager = ReviewManager()

# Update review details
manager.update_review(
    review_id=999999,
    performance_score=4.8,
    rating="Outstanding",
    feedback="Excellent performance and leadership."
)

# Retrieve updated review
review = manager.get_review(999999)

if review is not None:
    print("\nUpdated Review Details")
    review.display_details()

    # DELETE: Delete a review
    def delete_review(self, review_id):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return

        cursor = connection.cursor()

        try:
            query = """
                DELETE FROM employee_oltp_v2.reviews
                WHERE review_id = %s
            """

            cursor.execute(query, (review_id,))
            connection.commit()

            if cursor.rowcount > 0:
                print("Review deleted successfully!")
            else:
                print("Review not found.")

        except Exception as e:
            connection.rollback()
            print("Error deleting review:", e)

        finally:
            cursor.close()
