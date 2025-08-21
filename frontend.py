# frontend_hr.py
import streamlit as st
import pandas as pd
import backend_hr as db
import datetime

st.set_page_config(page_title="HR Management System", layout="wide")
st.title("👨‍💼 HR Management System")

# --- Navigation ---
menu = ["Employee Management", "HR Insights"]
choice = st.sidebar.selectbox("Select a section", menu)

# --- Employee Management Section ---
if choice == "Employee Management":
    st.header("Employee Records")

    # Display employee records in a table
    employees = db.get_employees()
    if employees:
        df = pd.DataFrame(employees, columns=['ID', 'First Name', 'Last Name', 'Email', 'Phone', 'Hire Date', 'Job Title', 'Salary', 'Department'])
        st.dataframe(df)
    else:
        st.info("No employees found. Add a new employee below.")

    st.subheader("Add a New Employee")
    with st.form("add_employee_form"):
        col1, col2 = st.columns(2)
        with col1:
            first_name = st.text_input("First Name")
            email = st.text_input("Email")
            hire_date = st.date_input("Hire Date", datetime.date.today())
            salary = st.number_input("Salary", min_value=0.0, format="%.2f")
        with col2:
            last_name = st.text_input("Last Name")
            phone = st.text_input("Phone Number")
            job_title = st.text_input("Job Title")
            
            departments = db.get_departments()
            dept_dict = {dept[1]: dept[0] for dept in departments}
            department_name = st.selectbox("Department", list(dept_dict.keys()))
            dept_id = dept_dict.get(department_name)

        submitted = st.form_submit_button("Add Employee")
        if submitted:
            if first_name and last_name and email and dept_id:
                if db.create_employee(first_name, last_name, email, phone, hire_date, job_title, salary, dept_id):
                    st.success("Employee added successfully!")
                    st.experimental_rerun()
                else:
                    st.error("Failed to add employee. Email might already exist.")
            else:
                st.warning("Please fill in all required fields (First Name, Last Name, Email, Department).")

    st.subheader("Update or Delete an Employee")
    with st.form("update_delete_form"):
        employee_ids = [emp[0] for emp in employees]
        if employee_ids:
            selected_id = st.selectbox("Select Employee ID", employee_ids)
            selected_emp = next((emp for emp in employees if emp[0] == selected_id), None)
            
            if selected_emp:
                col1, col2 = st.columns(2)
                with col1:
                    new_first_name = st.text_input("First Name", value=selected_emp[1])
                    new_email = st.text_input("Email", value=selected_emp[3])
                    new_hire_date = st.date_input("Hire Date", value=selected_emp[5])
                    new_salary = st.number_input("Salary", value=float(selected_emp[7]), format="%.2f")
                with col2:
                    new_last_name = st.text_input("Last Name", value=selected_emp[2])
                    new_phone = st.text_input("Phone Number", value=selected_emp[4])
                    new_job_title = st.text_input("Job Title", value=selected_emp[6])
                    
                    departments = db.get_departments()
                    dept_dict = {dept[1]: dept[0] for dept in departments}
                    current_dept = selected_emp[8] if selected_emp[8] else "N/A"
                    new_department_name = st.selectbox("Department", list(dept_dict.keys()), index=list(dept_dict.keys()).index(current_dept) if current_dept in dept_dict else 0)
                    new_dept_id = dept_dict.get(new_department_name)

                col_b1, col_b2 = st.columns(2)
                with col_b1:
                    update_button = st.form_submit_button("Update Employee")
                with col_b2:
                    delete_button = st.form_submit_button("Delete Employee")
                
                if update_button:
                    if db.update_employee(selected_id, new_first_name, new_last_name, new_email, new_phone, new_hire_date, new_job_title, new_salary, new_dept_id):
                        st.success("Employee updated successfully!")
                        st.experimental_rerun()
                    else:
                        st.error("Failed to update employee.")
                
                if delete_button:
                    if db.delete_employee(selected_id):
                        st.success("Employee deleted successfully!")
                        st.experimental_rerun()
                    else:
                        st.error("Failed to delete employee.")
        else:
            st.info("No employees to update or delete.")

# --- HR Insights Section ---
elif choice == "HR Insights":
    st.header("HR Analytics & Insights")
    
    total_employees = db.get_total_employees()
    avg_salary = db.get_avg_salary()
    employees_by_dept = db.get_employees_by_department()
    
    st.subheader("Company Overview")
    col1, col2 = st.columns(2)
    col1.metric("Total Employees", total_employees)
    col2.metric("Average Salary", f"${avg_salary:,.2f}")
    
    st.subheader("Employees by Department")
    if employees_by_dept:
        df_dept = pd.DataFrame(employees_by_dept, columns=["Department", "Number of Employees"])
        st.bar_chart(df_dept.set_index("Department"))
        st.dataframe(df_dept)
    else:
        st.info("No department data available. Add departments and employees to see insights.")

    st.subheader("Manage Departments")
    new_dept_name = st.text_input("Add a New Department")
    if st.button("Add Department"):
        if new_dept_name:
            if db.create_department(new_dept_name):
                st.success(f"Department '{new_dept_name}' added successfully!")
                st.experimental_rerun()
            else:
                st.error("Failed to add department. It may already exist.")
        else:
            st.warning("Please enter a department name.")