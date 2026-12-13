USE employee_olap_v2;
DELIMITER $$

DROP PROCEDURE IF EXISTS sp_load_dim_department$$
CREATE PROCEDURE sp_load_dim_department()
BEGIN
  INSERT INTO dim_department(department_id,department_name,manager)
  SELECT department_id,department_name,manager FROM employee_oltp_v2.departments
  ON DUPLICATE KEY UPDATE department_name=VALUES(department_name),manager=VALUES(manager);
END$$

DROP PROCEDURE IF EXISTS sp_load_dim_project$$
CREATE PROCEDURE sp_load_dim_project()
BEGIN
  INSERT INTO dim_project(project_id,project_name,project_status,department_key,start_date,end_date)
  SELECT p.project_id,p.project_name,p.project_status,d.department_key,p.start_date,p.end_date
  FROM employee_oltp_v2.projects p
  JOIN dim_department d ON d.department_id=p.department_id
  ON DUPLICATE KEY UPDATE project_name=VALUES(project_name),
    project_status=VALUES(project_status),department_key=VALUES(department_key),
    start_date=VALUES(start_date),end_date=VALUES(end_date);
END$$

DROP PROCEDURE IF EXISTS sp_load_dim_date$$
CREATE PROCEDURE sp_load_dim_date()
BEGIN
  DECLARE v_min DATE;
  DECLARE v_max DATE;
  SELECT MIN(dt),MAX(dt) INTO v_min,v_max FROM (
    SELECT hire_date dt FROM employee_oltp_v2.employees
    UNION ALL SELECT effective_date FROM employee_oltp_v2.employee_change_log
    UNION ALL SELECT review_date FROM employee_oltp_v2.reviews
    UNION ALL SELECT assigned_date FROM employee_oltp_v2.assignments
    UNION ALL SELECT end_date FROM employee_oltp_v2.assignments WHERE end_date IS NOT NULL
  ) dates_all;

  IF v_min IS NOT NULL THEN
    -- The default MySQL recursive CTE limit is 1000; our date span can be larger.
    SET SESSION cte_max_recursion_depth = 20000;
    INSERT INTO dim_date(date_key,full_date,day_number,month_number,month_name,
      quarter_number,year_number,day_of_week_number,day_name,is_weekend)
    WITH RECURSIVE calendar AS (
      SELECT v_min AS d
      UNION ALL SELECT DATE_ADD(d,INTERVAL 1 DAY) FROM calendar WHERE d < v_max
    )
    SELECT YEAR(d)*10000+MONTH(d)*100+DAY(d),d,DAY(d),MONTH(d),MONTHNAME(d),
      QUARTER(d),YEAR(d),DAYOFWEEK(d),DAYNAME(d),
      CASE WHEN DAYOFWEEK(d) IN (1,7) THEN 1 ELSE 0 END
    FROM calendar
    ON DUPLICATE KEY UPDATE full_date=VALUES(full_date);
  END IF;
END$$

DROP PROCEDURE IF EXISTS sp_rebuild_dim_employee_scd2$$
CREATE PROCEDURE sp_rebuild_dim_employee_scd2()
BEGIN
  -- Full rebuild for the generated snapshot. Facts must be cleared first.
  DELETE FROM fact_performance_reviews;
  DELETE FROM fact_project_assignments;
  DELETE FROM dim_employee;

  INSERT INTO dim_employee(
    employee_id,employee_name,email,department_key,job_role,job_level,salary,
    employment_status,hire_date,effective_start_date,effective_end_date,
    is_current,source_system
  )
  WITH
  event_dates AS (
    SELECT DISTINCT employee_id,effective_date
    FROM employee_staging_v2.stg_historical_changes
  ),
  versions AS (
    SELECT b.employee_id,b.name employee_name,b.email,b.department_name,
      b.job_role,b.job_level,b.salary,b.employment_status,b.hire_date,
      b.hire_date effective_start_date,b.source_system
    FROM employee_staging_v2.stg_employee_baseline b
    UNION ALL
    SELECT b.employee_id,b.name,b.email,
      COALESCE((
        SELECT h.new_value FROM employee_staging_v2.stg_historical_changes h
        WHERE h.employee_id=b.employee_id AND h.changed_attribute='department_name'
          AND h.effective_date<=ev.effective_date
        ORDER BY h.effective_date DESC LIMIT 1
      ),b.department_name),
      COALESCE((
        SELECT h.new_value FROM employee_staging_v2.stg_historical_changes h
        WHERE h.employee_id=b.employee_id AND h.changed_attribute='job_role'
          AND h.effective_date<=ev.effective_date
        ORDER BY h.effective_date DESC LIMIT 1
      ),b.job_role),
      CAST(COALESCE((
        SELECT h.new_value FROM employee_staging_v2.stg_historical_changes h
        WHERE h.employee_id=b.employee_id AND h.changed_attribute='job_level'
          AND h.effective_date<=ev.effective_date
        ORDER BY h.effective_date DESC LIMIT 1
      ),CAST(b.job_level AS CHAR)) AS UNSIGNED),
      CAST(COALESCE((
        SELECT h.new_value FROM employee_staging_v2.stg_historical_changes h
        WHERE h.employee_id=b.employee_id AND h.changed_attribute='salary'
          AND h.effective_date<=ev.effective_date
        ORDER BY h.effective_date DESC LIMIT 1
      ),CAST(b.salary AS CHAR)) AS DECIMAL(12,2)),
      b.employment_status,b.hire_date,ev.effective_date,b.source_system
    FROM employee_staging_v2.stg_employee_baseline b
    JOIN event_dates ev ON ev.employee_id=b.employee_id
    WHERE ev.effective_date>b.hire_date
  ),
  ordered_versions AS (
    SELECT v.*,
      LEAD(effective_start_date) OVER(
        PARTITION BY employee_id ORDER BY effective_start_date
      ) next_start
    FROM versions v
  )
  SELECT o.employee_id,o.employee_name,o.email,d.department_key,o.job_role,
    o.job_level,o.salary,o.employment_status,o.hire_date,o.effective_start_date,
    CASE WHEN o.next_start IS NULL THEN NULL
         ELSE DATE_SUB(o.next_start,INTERVAL 1 DAY) END,
    CASE WHEN o.next_start IS NULL THEN 1 ELSE 0 END,o.source_system
  FROM ordered_versions o
  JOIN dim_department d ON d.department_name=o.department_name;
END$$

DROP PROCEDURE IF EXISTS sp_load_fact_performance_reviews$$
CREATE PROCEDURE sp_load_fact_performance_reviews()
BEGIN
  INSERT INTO fact_performance_reviews(
    review_id,employee_key,project_key,department_key,review_date_key,
    performance_score,rating
  )
  SELECT r.review_id,e.employee_key,p.project_key,e.department_key,dt.date_key,
    r.performance_score,r.rating
  FROM employee_oltp_v2.reviews r
  JOIN dim_employee e ON e.employee_id=r.employee_id
    AND r.review_date BETWEEN e.effective_start_date
    AND COALESCE(e.effective_end_date,'9999-12-31')
  LEFT JOIN dim_project p ON p.project_id=r.project_id
  JOIN dim_date dt ON dt.full_date=r.review_date
  ON DUPLICATE KEY UPDATE employee_key=VALUES(employee_key),
    project_key=VALUES(project_key),department_key=VALUES(department_key),
    review_date_key=VALUES(review_date_key),
    performance_score=VALUES(performance_score),rating=VALUES(rating);
END$$

DROP PROCEDURE IF EXISTS sp_load_fact_project_assignments$$
CREATE PROCEDURE sp_load_fact_project_assignments()
BEGIN
  INSERT INTO fact_project_assignments(
    assignment_id,employee_key,project_key,department_key,
    assigned_date_key,end_date_key,allocation_percentage,assignment_status
  )
  SELECT a.assignment_id,e.employee_key,p.project_key,e.department_key,
    ds.date_key,de.date_key,a.allocation_percentage,a.assignment_status
  FROM employee_oltp_v2.assignments a
  JOIN dim_employee e ON e.employee_id=a.employee_id
    AND a.assigned_date BETWEEN e.effective_start_date
    AND COALESCE(e.effective_end_date,'9999-12-31')
  JOIN dim_project p ON p.project_id=a.project_id
  JOIN dim_date ds ON ds.full_date=a.assigned_date
  LEFT JOIN dim_date de ON de.full_date=a.end_date
  ON DUPLICATE KEY UPDATE employee_key=VALUES(employee_key),
    project_key=VALUES(project_key),department_key=VALUES(department_key),
    assigned_date_key=VALUES(assigned_date_key),end_date_key=VALUES(end_date_key),
    allocation_percentage=VALUES(allocation_percentage),
    assignment_status=VALUES(assignment_status);
END$$

DROP PROCEDURE IF EXISTS sp_run_full_etl$$
CREATE PROCEDURE sp_run_full_etl()
BEGIN
  DECLARE v_audit BIGINT;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    UPDATE etl_audit SET status='FAILED',finished_at=NOW(),
      error_message='ETL failed; inspect the MySQL error returned by CALL.'
    WHERE audit_id=v_audit;
    RESIGNAL;
  END;

  INSERT INTO etl_audit(process_name,started_at,status)
  VALUES('FULL_WAREHOUSE_REFRESH',NOW(),'RUNNING');
  SET v_audit=LAST_INSERT_ID();

  START TRANSACTION;
  CALL sp_load_dim_department();
  CALL sp_load_dim_project();
  CALL sp_load_dim_date();
  CALL sp_rebuild_dim_employee_scd2();
  CALL sp_load_fact_performance_reviews();
  CALL sp_load_fact_project_assignments();
  COMMIT;

  UPDATE etl_audit SET status='SUCCESS',finished_at=NOW()
  WHERE audit_id=v_audit;
END$$
DELIMITER ;
