USE employee_olap_v2;

-- Year-over-year average review score (LAG).
WITH yearly AS (
  SELECT d.year_number,AVG(f.performance_score) avg_score,COUNT(*) review_count
  FROM fact_performance_reviews f
  JOIN dim_date d ON d.date_key=f.review_date_key
  GROUP BY d.year_number
),
with_previous AS (
  SELECT *,LAG(avg_score) OVER(ORDER BY year_number) previous_year_score
  FROM yearly
)
SELECT year_number,ROUND(avg_score,2) average_score,review_count,
  ROUND(avg_score-previous_year_score,2) yoy_change
FROM with_previous ORDER BY year_number;

-- Top five employees in each department (DENSE_RANK).
WITH employee_scores AS (
  SELECT dd.department_name,de.employee_id,de.employee_name,
    AVG(f.performance_score) avg_score
  FROM fact_performance_reviews f
  JOIN dim_employee de ON de.employee_key=f.employee_key
  JOIN dim_department dd ON dd.department_key=f.department_key
  GROUP BY dd.department_name,de.employee_id,de.employee_name
),
ranked AS (
  SELECT *,DENSE_RANK() OVER(
    PARTITION BY department_name ORDER BY avg_score DESC
  ) department_rank
  FROM employee_scores
)
SELECT * FROM ranked WHERE department_rank<=5
ORDER BY department_name,department_rank;

-- IBM attrition is a snapshot flag, not a dated leaver event.
SELECT d.department_name,COUNT(*) employee_count,
  SUM(e.attrition='Yes') attrition_count,
  ROUND(100*SUM(e.attrition='Yes')/NULLIF(COUNT(*),0),2) attrition_pct
FROM employee_oltp_v2.employees e
JOIN employee_oltp_v2.departments d ON d.department_id=e.department_id
GROUP BY d.department_name;

-- Project active allocation points.
SELECT p.project_id,p.project_name,COUNT(a.assignment_id) assignment_count,
  COALESCE(SUM(CASE WHEN a.assignment_status='Active'
    THEN a.allocation_percentage ELSE 0 END),0) active_allocation_points
FROM employee_oltp_v2.projects p
LEFT JOIN employee_oltp_v2.assignments a ON a.project_id=p.project_id
GROUP BY p.project_id,p.project_name
ORDER BY active_allocation_points DESC;

-- Both checks should return zero rows.
SELECT employee_id FROM dim_employee
GROUP BY employee_id HAVING SUM(is_current=1)<>1;

WITH version_check AS (
  SELECT employee_id,effective_end_date,
    LEAD(effective_start_date) OVER(
      PARTITION BY employee_id ORDER BY effective_start_date
    ) next_start
  FROM dim_employee
)
SELECT * FROM version_check
WHERE next_start IS NOT NULL
  AND effective_end_date<>DATE_SUB(next_start,INTERVAL 1 DAY);

-- Latest review for each employee (ROW_NUMBER).
WITH ranked_reviews AS (
  SELECT r.*,ROW_NUMBER() OVER(
    PARTITION BY employee_id ORDER BY review_date DESC,review_id DESC
  ) rn
  FROM employee_oltp_v2.reviews r
)
SELECT * FROM ranked_reviews WHERE rn=1;
