# backend_hr.py
import psycopg2
import streamlit as st

def get_db_connection():
    """Establishes and returns a connection to the PostgreSQL database."""
    try:
        conn = psycopg2.connect(
            dbname="db_adhaar hr",
            user="postgres",
            password="Nayanstone",
            host="localhost",
            port="5432"
        )
        return conn
    except psycopg2.OperationalError as e:
        st.error(f"Failed to connect to the database: {e}")
        return None

def setup_database():
    """Creates tables if they do not exist."""
    conn = get_db_connection()
    if not conn: return
    cur = conn.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                department_id SERIAL PRIMARY KEY,
                department_name VARCHAR(255) UNIQUE NOT NULL
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                employee_id SERIAL PRIMARY KEY,
                first_name VARCHAR(255) NOT NULL,
                last_name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                phone_number VARCHAR(20),
                hire_date DATE,
                job_title VARCHAR(255),
                salary NUMERIC(10, 2),
                department_id INTEGER REFERENCES departments(department_id) ON DELETE SET NULL
            );
        """)
        conn.commit()
    except Exception as e:
        conn.rollback()
        st.error(f"Error setting up database: {e}")
    finally:
        cur.close()
        conn.close()

# Ensure the database is set up on import
setup_database()

# --- CRUD Operations for Departments ---
def create_department(name):
    conn = get_db_connection()
    if not conn: return False
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO departments (department_name) VALUES (%s) ON CONFLICT (department_name) DO NOTHING;", (name,))
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        st.error(f"Error creating department: {e}")
        return False
    finally:
        cur.close()
        conn.close()

def get_departments():
    conn = get_db_connection()
    if not conn: return []
    cur = conn.cursor()
    try:
        cur.execute("SELECT department_id, department_name FROM departments ORDER BY department_name;")
        return cur.fetchall()
    except Exception as e:
        st.error(f"Error fetching departments: {e}")
        return []
    finally:
        cur.close()
        conn.close()

# --- CRUD Operations for Employees ---
def create_employee(first_name, last_name, email, phone, hire_date, job_title, salary, dept_id):
    conn = get_db_connection()
    if not conn: return False
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO employees (first_name, last_name, email, phone_number, hire_date, job_title, salary, department_id) VALUES (%s, %s, %s, %s, %s, %s, %s, %s);", (first_name, last_name, email, phone, hire_date, job_title, salary, dept_id))
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        st.error(f"Error creating employee: {e}")
        return False
    finally:
        cur.close()
        conn.close()

def get_employees():
    conn = get_db_connection()
    if not conn: return []
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT
                e.employee_id,
                e.first_name,
                e.last_name,
                e.email,
                e.phone_number,
                e.hire_date,
                e.job_title,
                e.salary,
                d.department_name
            FROM employees e
            LEFT JOIN departments d ON e.department_id = d.department_id
            ORDER BY e.employee_id;
        """)
        return cur.fetchall()
    except Exception as e:
        st.error(f"Error fetching employees: {e}")
        return []
    finally:
        cur.close()
        conn.close()

def update_employee(employee_id, first_name, last_name, email, phone, hire_date, job_title, salary, dept_id):
    conn = get_db_connection()
    if not conn: return False
    cur = conn.cursor()
    try:
        cur.execute("UPDATE employees SET first_name = %s, last_name = %s, email = %s, phone_number = %s, hire_date = %s, job_title = %s, salary = %s, department_id = %s WHERE employee_id = %s;", (first_name, last_name, email, phone, hire_date, job_title, salary, dept_id, employee_id))
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        st.error(f"Error updating employee: {e}")
        return False
    finally:
        cur.close()
        conn.close()

def delete_employee(employee_id):
    conn = get_db_connection()
    if not conn: return False
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM employees WHERE employee_id = %s;", (employee_id,))
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        st.error(f"Error deleting employee: {e}")
        return False
    finally:
        cur.close()
        conn.close()

# --- HR Insights ---
def get_total_employees():
    conn = get_db_connection()
    if not conn: return 0
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) FROM employees;")
        return cur.fetchone()[0]
    except Exception as e:
        return 0
    finally:
        cur.close()
        conn.close()

def get_avg_salary():
    conn = get_db_connection()
    if not conn: return 0.0
    cur = conn.cursor()
    try:
        cur.execute("SELECT AVG(salary) FROM employees;")
        result = cur.fetchone()[0]
        return result if result else 0.0
    except Exception as e:
        return 0.0
    finally:
        cur.close()
        conn.close()

def get_employees_by_department():
    conn = get_db_connection()
    if not conn: return []
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT
                d.department_name,
                COUNT(e.employee_id) AS num_employees
            FROM departments d
            LEFT JOIN employees e ON d.department_id = e.department_id
            GROUP BY d.department_name
            ORDER BY num_employees DESC;
        """)
        return cur.fetchall()
    except Exception as e:
        return []
    finally:
        cur.close()
        conn.close()