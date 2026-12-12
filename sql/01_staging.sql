CREATE DATABASE IF NOT EXISTS employee_staging_v2
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE employee_staging_v2;

CREATE TABLE IF NOT EXISTS stg_batches (
  batch_id BIGINT PRIMARY KEY,
  source_system VARCHAR(100) NOT NULL,
  started_at DATETIME NOT NULL,
  finished_at DATETIME NULL,
  status ENUM('LOADING','COMPLETED','FAILED') NOT NULL DEFAULT 'LOADING'
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS stg_raw_ibm_hr (
  source_file VARCHAR(255) NOT NULL,
  ibm_row_number INT NOT NULL,
  age TINYINT, attrition VARCHAR(10), business_travel VARCHAR(50),
  daily_rate INT, department VARCHAR(100), education TINYINT,
  education_field VARCHAR(100), employee_number INT, gender VARCHAR(30),
  hourly_rate INT, job_level TINYINT, job_role VARCHAR(100),
  marital_status VARCHAR(30), monthly_income DECIMAL(12,2),
  performance_rating TINYINT, total_working_years INT, years_at_company INT,
  PRIMARY KEY(source_file, ibm_row_number)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS stg_employee_baseline (
  batch_id BIGINT NOT NULL, source_system VARCHAR(100) NOT NULL,
  is_synthetic BOOLEAN NOT NULL, employee_id BIGINT PRIMARY KEY,
  name VARCHAR(150) NOT NULL, email VARCHAR(255) NOT NULL UNIQUE,
  phone VARCHAR(30), gender VARCHAR(30), date_of_birth DATE,
  hire_date DATE NOT NULL, department_name VARCHAR(100) NOT NULL,
  job_role VARCHAR(100) NOT NULL, job_level TINYINT NOT NULL,
  salary DECIMAL(12,2) NOT NULL, employment_status VARCHAR(30) NOT NULL,
  attrition VARCHAR(10) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS stg_employees (
  batch_id BIGINT NOT NULL, source_system VARCHAR(100) NOT NULL,
  is_synthetic BOOLEAN NOT NULL, employee_id BIGINT PRIMARY KEY,
  name VARCHAR(150) NOT NULL, email VARCHAR(255) NOT NULL UNIQUE,
  phone VARCHAR(30), gender VARCHAR(30), date_of_birth DATE,
  hire_date DATE NOT NULL, department_name VARCHAR(100) NOT NULL,
  job_role VARCHAR(100) NOT NULL, job_level TINYINT NOT NULL,
  salary DECIMAL(12,2) NOT NULL, employment_status VARCHAR(30) NOT NULL,
  attrition VARCHAR(10) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS stg_historical_changes (
  employee_id BIGINT NOT NULL, changed_attribute VARCHAR(50) NOT NULL,
  old_value VARCHAR(255), new_value VARCHAR(255), effective_date DATE NOT NULL,
  change_reason VARCHAR(255), is_synthetic BOOLEAN NOT NULL,
  UNIQUE KEY uq_stg_history(employee_id, changed_attribute, effective_date),
  KEY ix_stg_history_date(effective_date, employee_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS stg_departments (
  department_id INT PRIMARY KEY, department_name VARCHAR(100) NOT NULL UNIQUE,
  manager VARCHAR(150)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS stg_projects (
  project_id BIGINT PRIMARY KEY, project_name VARCHAR(150) NOT NULL,
  project_description TEXT, project_status VARCHAR(30) NOT NULL,
  department_name VARCHAR(100) NOT NULL, start_date DATE NOT NULL,
  end_date DATE NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS stg_project_assignments (
  project_id BIGINT NOT NULL, employee_id BIGINT NOT NULL,
  assigned_date DATE NOT NULL, end_date DATE NULL,
  allocation_percentage TINYINT NOT NULL, role_on_project VARCHAR(100),
  assignment_status VARCHAR(30) NOT NULL,
  UNIQUE KEY uq_stg_assignment(employee_id, project_id, assigned_date)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS stg_reviews (
  review_id BIGINT PRIMARY KEY, employee_id BIGINT NOT NULL,
  project_id BIGINT NULL, review_date DATE NOT NULL,
  score DECIMAL(4,2) NOT NULL, rating VARCHAR(50) NOT NULL,
  feedback TEXT, reviewer_name VARCHAR(150)
) ENGINE=InnoDB;
