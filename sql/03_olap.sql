CREATE DATABASE IF NOT EXISTS employee_olap_v2
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE employee_olap_v2;

CREATE TABLE IF NOT EXISTS dim_department (
  department_key INT AUTO_INCREMENT PRIMARY KEY,
  department_id INT NOT NULL UNIQUE,
  department_name VARCHAR(100) NOT NULL, manager VARCHAR(150)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_employee (
  employee_key BIGINT AUTO_INCREMENT PRIMARY KEY,
  employee_id BIGINT NOT NULL, employee_name VARCHAR(150) NOT NULL,
  email VARCHAR(255) NOT NULL, department_key INT NOT NULL,
  job_role VARCHAR(100) NOT NULL, job_level TINYINT NOT NULL,
  salary DECIMAL(12,2) NOT NULL, employment_status VARCHAR(30) NOT NULL,
  hire_date DATE NOT NULL, effective_start_date DATE NOT NULL,
  effective_end_date DATE NULL, is_current BOOLEAN NOT NULL,
  source_system VARCHAR(100) NOT NULL,
  current_guard BIGINT GENERATED ALWAYS AS
    (CASE WHEN is_current=1 THEN employee_id ELSE NULL END) STORED,
  CONSTRAINT fk_dim_employee_department FOREIGN KEY(department_key)
    REFERENCES dim_department(department_key),
  CONSTRAINT uq_employee_version UNIQUE(employee_id, effective_start_date),
  UNIQUE KEY uq_employee_current(current_guard),
  CONSTRAINT chk_employee_version_dates
    CHECK(effective_end_date IS NULL OR effective_end_date >= effective_start_date)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_project (
  project_key BIGINT AUTO_INCREMENT PRIMARY KEY, project_id BIGINT NOT NULL UNIQUE,
  project_name VARCHAR(150) NOT NULL, project_status VARCHAR(30) NOT NULL,
  department_key INT NOT NULL, start_date DATE NOT NULL, end_date DATE NULL,
  CONSTRAINT fk_dim_project_department FOREIGN KEY(department_key)
    REFERENCES dim_department(department_key)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_date (
  date_key INT PRIMARY KEY, full_date DATE NOT NULL UNIQUE,
  day_number TINYINT NOT NULL, month_number TINYINT NOT NULL,
  month_name VARCHAR(15) NOT NULL, quarter_number TINYINT NOT NULL,
  year_number SMALLINT NOT NULL, day_of_week_number TINYINT NOT NULL,
  day_name VARCHAR(15) NOT NULL, is_weekend BOOLEAN NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fact_performance_reviews (
  review_fact_key BIGINT AUTO_INCREMENT PRIMARY KEY, review_id BIGINT NOT NULL UNIQUE,
  employee_key BIGINT NOT NULL, project_key BIGINT NULL,
  department_key INT NOT NULL, review_date_key INT NOT NULL,
  performance_score DECIMAL(4,2) NOT NULL, rating VARCHAR(50) NOT NULL,
  FOREIGN KEY(employee_key) REFERENCES dim_employee(employee_key),
  FOREIGN KEY(project_key) REFERENCES dim_project(project_key),
  FOREIGN KEY(department_key) REFERENCES dim_department(department_key),
  FOREIGN KEY(review_date_key) REFERENCES dim_date(date_key)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fact_project_assignments (
  assignment_fact_key BIGINT AUTO_INCREMENT PRIMARY KEY,
  assignment_id BIGINT NOT NULL UNIQUE, employee_key BIGINT NOT NULL,
  project_key BIGINT NOT NULL, department_key INT NOT NULL,
  assigned_date_key INT NOT NULL, end_date_key INT NULL,
  allocation_percentage TINYINT NOT NULL, assignment_status VARCHAR(30) NOT NULL,
  FOREIGN KEY(employee_key) REFERENCES dim_employee(employee_key),
  FOREIGN KEY(project_key) REFERENCES dim_project(project_key),
  FOREIGN KEY(department_key) REFERENCES dim_department(department_key),
  FOREIGN KEY(assigned_date_key) REFERENCES dim_date(date_key),
  FOREIGN KEY(end_date_key) REFERENCES dim_date(date_key)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS etl_audit (
  audit_id BIGINT AUTO_INCREMENT PRIMARY KEY, process_name VARCHAR(150) NOT NULL,
  started_at DATETIME NOT NULL, finished_at DATETIME NULL,
  status ENUM('RUNNING','SUCCESS','FAILED') NOT NULL,
  rows_processed BIGINT NOT NULL DEFAULT 0, error_message TEXT
) ENGINE=InnoDB;

CREATE INDEX ix_dim_employee_business_date
  ON dim_employee(employee_id, effective_start_date, effective_end_date);
CREATE INDEX ix_fact_review_date_employee
  ON fact_performance_reviews(review_date_key, employee_key);
CREATE INDEX ix_fact_assignment_date_project
  ON fact_project_assignments(assigned_date_key, project_key);
