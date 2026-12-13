
import mysql.connector
from mysql.connector import Error
from .config import DB_CONFIG


class DatabaseConnection:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "connection"):
            self.connection = None

    def connect(self):
        try:
            if self.connection is None or not self.connection.is_connected():
                self.connection = mysql.connector.connect(**DB_CONFIG)
                print("Database connected successfully.")

            return self.connection

        except Error as e:
            print("Database connection failed:", e)
            return None

    def close(self):
        if self.connection is not None and self.connection.is_connected():
            self.connection.close()
            self.connection = None
            print("Database connection closed.")


class Employee:
    def __init__(self, employee_id, name, email, hire_date,
                 department_id, job_role, job_level, salary,
                 employment_status, attrition,
                 phone=None, gender=None, date_of_birth=None):

        self.employee_id = employee_id
        self.name = name
        self.email = email
        self.hire_date = hire_date
        self.department_id = department_id
        self.job_role = job_role
        self.job_level = job_level
        self.salary = salary
        self.employment_status = employment_status
        self.attrition = attrition
        self.phone = phone
        self.gender = gender
        self.date_of_birth = date_of_birth

    def display_details(self):
        print("Employee ID:", self.employee_id)
        print("Name:", self.name)
        print("Email:", self.email)
        print("Department ID:", self.department_id)
        print("Job Role:", self.job_role)
        print("Job Level:", self.job_level)
        print("Salary:", self.salary)





class EmployeeManager:
    def __init__(self):
        self.db = DatabaseConnection()

    # CREATE: Add employee
    def add_employee(self, employee):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return

        cursor = connection.cursor()

        try:
            query = """
                INSERT INTO employee_oltp_v2.employees
                (employee_id, name, email, hire_date, department_id,
                 job_role, job_level, salary, employment_status,
                 attrition, phone, gender, date_of_birth)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                employee.employee_id, employee.name, employee.email,
                employee.hire_date, employee.department_id,
                employee.job_role, employee.job_level, employee.salary,
                employee.employment_status, employee.attrition,
                employee.phone, employee.gender, employee.date_of_birth
            )

            cursor.execute(query, values)
            connection.commit()
            print("Employee added successfully!")

        except Exception as e:
            connection.rollback()
            print("Error adding employee:", e)

        finally:
            cursor.close()

    # READ: Retrieve employee
    def get_employee(self, employee_id):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return None

        cursor = connection.cursor()

        try:
            query = """
                SELECT employee_id, name, email, hire_date,
                       department_id, job_role, job_level, salary,
                       employment_status, attrition, phone, gender,
                       date_of_birth
                FROM employee_oltp_v2.employees
                WHERE employee_id = %s
            """

            cursor.execute(query, (employee_id,))
            result = cursor.fetchone()

            if result is None:
                print("Employee not found.")
                return None

            return Employee(
                employee_id=result[0],
                name=result[1],
                email=result[2],
                hire_date=result[3],
                department_id=result[4],
                job_role=result[5],
                job_level=result[6],
                salary=result[7],
                employment_status=result[8],
                attrition=result[9],
                phone=result[10],
                gender=result[11],
                date_of_birth=result[12]
            )

        except Exception as e:
            print("Error retrieving employee:", e)
            return None

        finally:
            cursor.close()

    # UPDATE: Update employee
    def update_employee(self, employee_id, job_role, job_level, salary):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return

        cursor = connection.cursor()

        try:
            query = """
                UPDATE employee_oltp_v2.employees
                SET job_role = %s, job_level = %s, salary = %s
                WHERE employee_id = %s
            """

            values = (job_role, job_level, salary, employee_id)

            cursor.execute(query, values)
            connection.commit()

            if cursor.rowcount > 0:
                print("Employee updated successfully!")
            else:
                print("Employee not found or no changes made.")

        except Exception as e:
            connection.rollback()
            print("Error updating employee:", e)

        finally:
            cursor.close()

    # DELETE: Delete employee
    def delete_employee(self, employee_id):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return

        cursor = connection.cursor()

        try:
            query = """
                DELETE FROM employee_oltp_v2.employees
                WHERE employee_id = %s
            """

            cursor.execute(query, (employee_id,))
            connection.commit()

            if cursor.rowcount > 0:
                print("Employee deleted successfully!")
            else:
                print("Employee not found.")

        except Exception as e:
            connection.rollback()
            print("Error deleting employee:", e)

        finally:
            cursor.close()





class Project:
    def __init__(self, project_id, project_name, description,
                 status, department_id, start_date, end_date=None):

        self.project_id = project_id
        self.project_name = project_name
        self.description = description
        self.status = status
        self.department_id = department_id
        self.start_date = start_date
        self.end_date = end_date

    def display_details(self):
        print("Project ID:", self.project_id)
        print("Project Name:", self.project_name)
        print("Description:", self.description)
        print("Status:", self.status)
        print("Department ID:", self.department_id)
        print("Start Date:", self.start_date)
        print("End Date:", self.end_date)



class Review:
    def __init__(self, review_id, employee_id, project_id,
                 review_date, performance_score, rating,
                 feedback=None, reviewer_name=None):

        self.review_id = review_id
        self.employee_id = employee_id
        self.project_id = project_id
        self.review_date = review_date
        self.performance_score = performance_score
        self.rating = rating
        self.feedback = feedback
        self.reviewer_name = reviewer_name

    def display_details(self):
        print("Review ID:", self.review_id)
        print("Employee ID:", self.employee_id)
        print("Project ID:", self.project_id)
        print("Review Date:", self.review_date)
        print("Performance Score:", self.performance_score)
        print("Rating:", self.rating)
        print("Feedback:", self.feedback)
        print("Reviewer Name:", self.reviewer_name)




class ProjectManager:
    def __init__(self):
        self.db = DatabaseConnection()

    # CREATE: Add project
    def add_project(self, project):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return

        cursor = connection.cursor()

        try:
            query = """
                INSERT INTO employee_oltp_v2.projects
                (project_id, project_name, project_description,
                 project_status, department_id, start_date, end_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                project.project_id,
                project.project_name,
                project.description,
                project.status,
                project.department_id,
                project.start_date,
                project.end_date
            )

            cursor.execute(query, values)
            connection.commit()
            print("Project added successfully!")

        except Exception as e:
            connection.rollback()
            print("Error adding project:", e)

        finally:
            cursor.close()

    # READ: Retrieve project
    def get_project(self, project_id):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return None

        cursor = connection.cursor()

        try:
            query = """
                SELECT project_id, project_name, project_description,
                       project_status, department_id, start_date, end_date
                FROM employee_oltp_v2.projects
                WHERE project_id = %s
            """

            cursor.execute(query, (project_id,))
            result = cursor.fetchone()

            if result is None:
                print("Project not found.")
                return None

            return Project(
                project_id=result[0],
                project_name=result[1],
                description=result[2],
                status=result[3],
                department_id=result[4],
                start_date=result[5],
                end_date=result[6]
            )

        except Exception as e:
            print("Error retrieving project:", e)
            return None

        finally:
            cursor.close()

    # UPDATE: Update project
    def update_project(self, project_id, project_name,
                       description, status, department_id,
                       start_date, end_date=None):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return

        cursor = connection.cursor()

        try:
            query = """
                UPDATE employee_oltp_v2.projects
                SET project_name = %s,
                    project_description = %s,
                    project_status = %s,
                    department_id = %s,
                    start_date = %s,
                    end_date = %s
                WHERE project_id = %s
            """

            values = (
                project_name, description, status,
                department_id, start_date, end_date, project_id
            )

            cursor.execute(query, values)
            connection.commit()

            if cursor.rowcount > 0:
                print("Project updated successfully!")
            else:
                print("Project not found or no changes made.")

        except Exception as e:
            connection.rollback()
            print("Error updating project:", e)

        finally:
            cursor.close()

    # DELETE: Delete project
    def delete_project(self, project_id):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return

        cursor = connection.cursor()

        try:
            query = """
                DELETE FROM employee_oltp_v2.projects
                WHERE project_id = %s
            """

            cursor.execute(query, (project_id,))
            connection.commit()

            if cursor.rowcount > 0:
                print("Project deleted successfully!")
            else:
                print("Project not found.")

        except Exception as e:
            connection.rollback()
            print("Error deleting project:", e)

        finally:
            cursor.close()




class ReviewManager:
    def __init__(self):
        self.db = DatabaseConnection()

    # CREATE: Add a review
    def add_review(self, review):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return

        cursor = connection.cursor()

        try:
            query = """
                INSERT INTO employee_oltp_v2.reviews
                (review_id, employee_id, project_id, review_date,
                 performance_score, rating, feedback, reviewer_name)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                review.review_id, review.employee_id, review.project_id,
                review.review_date, review.performance_score,
                review.rating, review.feedback, review.reviewer_name
            )

            cursor.execute(query, values)
            connection.commit()
            print("Review added successfully!")

        except Exception as e:
            connection.rollback()
            print("Error adding review:", e)

        finally:
            cursor.close()

    # READ: Retrieve a review
    def get_review(self, review_id):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return None

        cursor = connection.cursor()

        try:
            query = """
                SELECT review_id, employee_id, project_id,
                       review_date, performance_score, rating,
                       feedback, reviewer_name
                FROM employee_oltp_v2.reviews
                WHERE review_id = %s
            """

            cursor.execute(query, (review_id,))
            result = cursor.fetchone()

            if result is None:
                print("Review not found.")
                return None

            return Review(
                review_id=result[0],
                employee_id=result[1],
                project_id=result[2],
                review_date=result[3],
                performance_score=result[4],
                rating=result[5],
                feedback=result[6],
                reviewer_name=result[7]
            )

        except Exception as e:
            print("Error retrieving review:", e)
            return None

        finally:
            cursor.close()

    # UPDATE: Update review details
    def update_review(self, review_id, performance_score,
                      rating, feedback):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return

        cursor = connection.cursor()

        try:
            query = """
                UPDATE employee_oltp_v2.reviews
                SET performance_score = %s,
                    rating = %s,
                    feedback = %s
                WHERE review_id = %s
            """

            values = (
                performance_score, rating, feedback, review_id
            )

            cursor.execute(query, values)
            connection.commit()

            if cursor.rowcount > 0:
                print("Review updated successfully!")
            else:
                print("Review not found or no changes made.")

        except Exception as e:
            connection.rollback()
            print("Error updating review:", e)

        finally:
            cursor.close()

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


class AnalyticsManager:
    def __init__(self):
        self.db = DatabaseConnection()

    # 1. Year-over-year employee performance
    def get_yearly_performance(self):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return []

        cursor = connection.cursor(dictionary=True)

        try:
            query = """
                WITH yearly AS (
                    SELECT
                        d.year_number,
                        AVG(f.performance_score) AS avg_score,
                        COUNT(*) AS review_count
                    FROM employee_olap_v2.fact_performance_reviews f
                    JOIN employee_olap_v2.dim_date d
                        ON d.date_key = f.review_date_key
                    GROUP BY d.year_number
                ),
                with_previous AS (
                    SELECT *,
                        LAG(avg_score) OVER(
                            ORDER BY year_number
                        ) AS previous_year_score
                    FROM yearly
                )
                SELECT
                    year_number,
                    ROUND(avg_score, 2) AS average_score,
                    review_count,
                    ROUND(avg_score - previous_year_score, 2)
                        AS yoy_change
                FROM with_previous
                ORDER BY year_number
            """

            cursor.execute(query)
            return cursor.fetchall()

        except Exception as e:
            print("Error retrieving yearly performance:", e)
            return []

        finally:
            cursor.close()

    # 2. Top five employees in each department
    def get_top_performers(self):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return []

        cursor = connection.cursor(dictionary=True)

        try:
            query = """
                WITH employee_scores AS (
                    SELECT
                        dd.department_name,
                        de.employee_id,
                        de.employee_name,
                        AVG(f.performance_score) AS avg_score
                    FROM employee_olap_v2.fact_performance_reviews f
                    JOIN employee_olap_v2.dim_employee de
                        ON de.employee_key = f.employee_key
                    JOIN employee_olap_v2.dim_department dd
                        ON dd.department_key = f.department_key
                    GROUP BY
                        dd.department_name,
                        de.employee_id,
                        de.employee_name
                ),
                ranked AS (
                    SELECT *,
                        DENSE_RANK() OVER(
                            PARTITION BY department_name
                            ORDER BY avg_score DESC
                        ) AS department_rank
                    FROM employee_scores
                )
                SELECT *
                FROM ranked
                WHERE department_rank <= 5
                ORDER BY department_name, department_rank
            """

            cursor.execute(query)
            return cursor.fetchall()

        except Exception as e:
            print("Error retrieving top performers:", e)
            return []

        finally:
            cursor.close()

    # 3. Department-wise attrition
    def get_department_attrition(self):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return []

        cursor = connection.cursor(dictionary=True)

        try:
            query = """
                SELECT
                    d.department_name,
                    COUNT(*) AS employee_count,
                    SUM(e.attrition = 'Yes') AS attrition_count,
                    ROUND(
                        100 * SUM(e.attrition = 'Yes')
                        / NULLIF(COUNT(*), 0), 2
                    ) AS attrition_pct
                FROM employee_oltp_v2.employees e
                JOIN employee_oltp_v2.departments d
                    ON d.department_id = e.department_id
                GROUP BY d.department_name
            """

            cursor.execute(query)
            return cursor.fetchall()

        except Exception as e:
            print("Error retrieving department attrition:", e)
            return []

        finally:
            cursor.close()

    # 4. Project workload and active allocations
    def get_project_workload(self):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return []

        cursor = connection.cursor(dictionary=True)

        try:
            query = """
                SELECT
                    p.project_id,
                    p.project_name,
                    COUNT(a.assignment_id) AS assignment_count,
                    COALESCE(
                        SUM(
                            CASE
                                WHEN a.assignment_status = 'Active'
                                THEN a.allocation_percentage
                                ELSE 0
                            END
                        ), 0
                    ) AS active_allocation_points
                FROM employee_oltp_v2.projects p
                LEFT JOIN employee_oltp_v2.assignments a
                    ON a.project_id = p.project_id
                GROUP BY p.project_id, p.project_name
                ORDER BY active_allocation_points DESC
            """

            cursor.execute(query)
            return cursor.fetchall()

        except Exception as e:
            print("Error retrieving project workload:", e)
            return []

        finally:
            cursor.close()

    # 5. Latest review for each employee
    def get_latest_reviews(self):
        connection = self.db.connect()

        if connection is None:
            print("Database connection unavailable.")
            return []

        cursor = connection.cursor(dictionary=True)

        try:
            query = """
                WITH ranked_reviews AS (
                    SELECT r.*,
                        ROW_NUMBER() OVER(
                            PARTITION BY employee_id
                            ORDER BY review_date DESC, review_id DESC
                        ) AS rn
                    FROM employee_oltp_v2.reviews r
                )
                SELECT *
                FROM ranked_reviews
                WHERE rn = 1
            """

            cursor.execute(query)
            return cursor.fetchall()

        except Exception as e:
            print("Error retrieving latest reviews:", e)
            return []

        finally:
            cursor.close()
