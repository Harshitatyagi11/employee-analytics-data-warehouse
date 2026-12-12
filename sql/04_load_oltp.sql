-- Run after staging load. Upserts current employee state into OLTP.
USE employee_oltp_v2;
START TRANSACTION;

INSERT INTO departments(department_id, department_name, manager)
SELECT department_id, department_name, manager
FROM employee_staging_v2.stg_departments
ON DUPLICATE KEY UPDATE department_name=VALUES(department_name), manager=VALUES(manager);

INSERT INTO employees(
  employee_id,name,email,phone,gender,date_of_birth,hire_date,department_id,
  job_role,job_level,salary,employment_status,attrition,is_synthetic
)
SELECT s.employee_id,s.name,s.email,s.phone,s.gender,s.date_of_birth,s.hire_date,
       d.department_id,s.job_role,s.job_level,s.salary,s.employment_status,
       s.attrition,s.is_synthetic
FROM employee_staging_v2.stg_employees s
JOIN departments d ON d.department_name=s.department_name
ON DUPLICATE KEY UPDATE
  name=VALUES(name),email=VALUES(email),phone=VALUES(phone),gender=VALUES(gender),
  date_of_birth=VALUES(date_of_birth),hire_date=VALUES(hire_date),
  department_id=VALUES(department_id),job_role=VALUES(job_role),
  job_level=VALUES(job_level),salary=VALUES(salary),
  employment_status=VALUES(employment_status),attrition=VALUES(attrition),
  is_synthetic=VALUES(is_synthetic);

INSERT INTO projects(project_id,project_name,project_description,project_status,
                     department_id,start_date,end_date)
SELECT p.project_id,p.project_name,p.project_description,p.project_status,
       d.department_id,p.start_date,p.end_date
FROM employee_staging_v2.stg_projects p
JOIN departments d ON d.department_name=p.department_name
ON DUPLICATE KEY UPDATE
  project_name=VALUES(project_name),project_description=VALUES(project_description),
  project_status=VALUES(project_status),department_id=VALUES(department_id),
  start_date=VALUES(start_date),end_date=VALUES(end_date);

INSERT INTO assignments(employee_id,project_id,assigned_date,end_date,
                         allocation_percentage,role_on_project,assignment_status)
SELECT a.employee_id,a.project_id,a.assigned_date,a.end_date,
       a.allocation_percentage,a.role_on_project,a.assignment_status
FROM employee_staging_v2.stg_project_assignments a
JOIN employees e ON e.employee_id=a.employee_id
JOIN projects p ON p.project_id=a.project_id
ON DUPLICATE KEY UPDATE end_date=VALUES(end_date),
  allocation_percentage=VALUES(allocation_percentage),
  role_on_project=VALUES(role_on_project),assignment_status=VALUES(assignment_status);

INSERT INTO reviews(review_id,employee_id,project_id,review_date,
                    performance_score,rating,feedback,reviewer_name)
SELECT r.review_id,r.employee_id,r.project_id,r.review_date,r.score,r.rating,
       r.feedback,r.reviewer_name
FROM employee_staging_v2.stg_reviews r
JOIN employees e ON e.employee_id=r.employee_id
LEFT JOIN projects p ON p.project_id=r.project_id
WHERE r.project_id IS NULL OR p.project_id IS NOT NULL
ON DUPLICATE KEY UPDATE employee_id=VALUES(employee_id),project_id=VALUES(project_id),
  review_date=VALUES(review_date),performance_score=VALUES(performance_score),
  rating=VALUES(rating),feedback=VALUES(feedback),reviewer_name=VALUES(reviewer_name);

INSERT INTO employee_change_log(
  employee_id,changed_attribute,old_value,new_value,effective_date,change_reason
)
SELECT employee_id,changed_attribute,old_value,new_value,effective_date,change_reason
FROM employee_staging_v2.stg_historical_changes
ON DUPLICATE KEY UPDATE old_value=VALUES(old_value),new_value=VALUES(new_value),
  change_reason=VALUES(change_reason);

COMMIT;
