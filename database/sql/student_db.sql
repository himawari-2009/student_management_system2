-- ============================================================
-- Student Management System - Database Schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS student_management_system;
USE student_management_system;

-- ------------------------------------------------------------
-- users: application LOGIN accounts (used by the login screen).
-- Passwords are stored as SHA-256 hashes, never plain text.
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    user_id       INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash CHAR(64)     NOT NULL,
    full_name     VARCHAR(100) NOT NULL,
    role          ENUM('admin', 'staff') NOT NULL DEFAULT 'staff',
    is_active     TINYINT(1)   NOT NULL DEFAULT 1,
    created_at    TIMESTAMP    DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- teachers
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS teachers (
    teacher_id    INT AUTO_INCREMENT PRIMARY KEY,
    first_name    VARCHAR(50) NOT NULL,
    last_name     VARCHAR(50) NOT NULL,
    email         VARCHAR(100) UNIQUE,
    phone         VARCHAR(20),
    subject       VARCHAR(100),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- courses
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS courses (
    course_id     INT AUTO_INCREMENT PRIMARY KEY,
    course_code   VARCHAR(20) NOT NULL UNIQUE,
    course_name   VARCHAR(100) NOT NULL,
    credits       INT NOT NULL DEFAULT 3,
    teacher_id    INT,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (teacher_id) REFERENCES teachers(teacher_id) ON DELETE SET NULL
);

-- ------------------------------------------------------------
-- students
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS students (
    student_id    INT AUTO_INCREMENT PRIMARY KEY,
    first_name    VARCHAR(50) NOT NULL,
    last_name     VARCHAR(50) NOT NULL,
    email         VARCHAR(100) UNIQUE,
    phone         VARCHAR(20),
    date_of_birth DATE,
    gender        ENUM('Male', 'Female', 'Other'),
    address       VARCHAR(255),
    course_id     INT,
    enrolled_on   DATE DEFAULT (CURRENT_DATE),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE SET NULL
);

-- ------------------------------------------------------------
-- fees
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS fees (
    fee_id        INT AUTO_INCREMENT PRIMARY KEY,
    student_id    INT NOT NULL,
    amount_due    DECIMAL(10,2) NOT NULL DEFAULT 0,
    amount_paid   DECIMAL(10,2) NOT NULL DEFAULT 0,
    due_date      DATE,
    payment_date  DATE,
    status        ENUM('Pending', 'Paid', 'Partial', 'Overdue') NOT NULL DEFAULT 'Pending',
    remarks       VARCHAR(255),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
);

CREATE INDEX idx_students_course ON students(course_id);
CREATE INDEX idx_fees_student ON fees(student_id);
CREATE INDEX idx_courses_teacher ON courses(teacher_id);
