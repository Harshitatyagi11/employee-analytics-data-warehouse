CREATE DATABASE IF NOT EXISTS employee_oltp_v2
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE employee_oltp_v2;

CREATE TABLE IF NOT EXISTS departments (
  department_id INT PRIMARY KEY, department_name VARCHAR(100) NOT NULL UNIQUE,
  manager VARCHAR(150), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS employees (
  employee_id BIGINT PRIMARY KEY, name VARCHAR(150) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE, phone VARCHAR(30), gender VARCHAR(30),
  date_of_birth DATE, hire_date DATE NOT NULL, department_id INT NOT NULL,
  job_role VARCHAR(100) NOT NULL, job_level TINYINT NOT NULL,
  salary DECIMAL(12,2) NOT NULL, employment_status VARCHAR(30) NOT NULL,
  attrition VARCHAR(10) NOT NULL, is_synthetic BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_employee_dept FOREIGN KEY(department_id) REFERENCES departments(department_id),
  CONSTRAINT chk_employee_salary CHECK(salary >= 0),
  CONSTRAINT chk_employee_level CHECK(job_level BETWEEN 1 AND 5)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS projects (
  project_id BIGINT PRIMARY KEY, project_name VARCHAR(150) NOT NULL,
  project_description TEXT, project_status VARCHAR(30) NOT NULL,
  department_id INT NOT NULL, start_date DATE NOT NULL, end_date DATE NULL,
  CONSTRAINT fk_project_dept FOREIGN KEY(department_id) REFERENCES departments(department_id),
  CONSTRAINT chk_project_dates CHECK(end_date IS NULL OR end_date >= start_date)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS assignments (
  assignment_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  employee_id BIGINT NOT NULL, project_id BIGINT NOT NULL,
  assigned_date DATE NOT NULL, end_date DATE NULL,
  allocation_percentage TINYINT NOT NULL, role_on_project VARCHAR(100),
  assignment_status VARCHAR(30) NOT NULL,
  CONSTRAINT uq_assignment UNIQUE(employee_id, project_id, assigned_date),
  CONSTRAINT fk_assignment_employee FOREIGN KEY(employee_id) REFERENCES employees(employee_id),
  CONSTRAINT fk_assignment_project FOREIGN KEY(project_id) REFERENCES projects(project_id),
  CONSTRAINT chk_assignment_pct CHECK(allocation_percentage BETWEEN 1 AND 100),
  CONSTRAINT chk_assignment_dates CHECK(end_date IS NULL OR end_date >= assigned_date)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS reviews (
  review_id BIGINT PRIMARY KEY, employee_id BIGINT NOT NULL,
  project_id BIGINT NULL, review_date DATE NOT NULL,
  performance_score DECIMAL(4,2) NOT NULL, rating VARCHAR(50) NOT NULL,
  feedback TEXT, reviewer_name VARCHAR(150),
  CONSTRAINT fk_review_employee FOREIGN KEY(employee_id) REFERENCES employees(employee_id),
  CONSTRAINT fk_review_project FOREIGN KEY(project_id) REFERENCES projects(project_id),
  CONSTRAINT chk_review_score CHECK(performance_score BETWEEN 1 AND 5)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS employee_change_log (
  change_id BIGINT AUTO_INCREMENT PRIMARY KEY, employee_id BIGINT NOT NULL,
  changed_attribute VARCHAR(50) NOT NULL, old_value VARCHAR(255),
  new_value VARCHAR(255), effective_date DATE NOT NULL, change_reason VARCHAR(255),
  sync_status ENUM('PENDING','SYNCED','FAILED') DEFAULT 'PENDING',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, synced_at DATETIME NULL,
  CONSTRAINT fk_change_employee FOREIGN KEY(employee_id) REFERENCES employees(employee_id)
    ON DELETE RESTRICT,
  CONSTRAINT uq_employee_change UNIQUE(employee_id, changed_attribute, effective_date)
) ENGINE=InnoDB;

CREATE INDEX ix_employee_department ON employees(department_id);
CREATE INDEX ix_employee_status ON employees(employment_status, attrition);
CREATE INDEX ix_assignment_project_date ON assignments(project_id, assigned_date);
CREATE INDEX ix_review_employee_date ON reviews(employee_id, review_date);
