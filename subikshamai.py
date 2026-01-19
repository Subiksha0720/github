from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_restx import Api, Resource, fields
import pyodbc
from flask_cors import CORS
from http import HTTPStatus
import pyodbc
import pandas as pd
import smtplib
from flask_cors import cross_origin
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from apscheduler.schedulers.background import BackgroundScheduler
from werkzeug.datastructures import FileStorage
import os
from datetime import datetime


# from flask_restplus import Resource JOB_MANAGEMENT

# UPLOAD_FOLDER = r"C:/sivaraman/python/project/uploads"
UPLOAD_FOLDER = r"C:\subiksha\Job_Project_Front-end_fullly_completed\src\assets"

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'jpg', 'jpeg', 'png'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

CORS(app)
api = Api(app, version="1.0", title="API", description="A simple API for managing departments")

# Database Configuration
DB_CONFIG = {
    "server": "localhost",
    "database": "SUBIKSHA",
    "username": "sa",
    "password": "Python@2024"
}

def get_db_connection():
    """Establishes a connection to the MS SQL Server database."""
    try:
        conn = pyodbc.connect(
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={DB_CONFIG['server']};"
            f"DATABASE={DB_CONFIG['database']};"
            f"UID={DB_CONFIG['username']};"
            f"PWD={DB_CONFIG['password']};"
            f"TrustServerCertificate=yes;"
        )
        return conn
    except Exception as e:
        print("Database Connection Error:", e)
        return None

# Database Configuration
# SMTP Email Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "your-email@gmail.com"  # Replace with your Gmail
SENDER_PASSWORD = "your-app-password"  # Replace with your Gmail App Password

# Function to connect to the database
def get_db_connection():
    """Establishes a connection to the MS SQL Server database."""
    try:
        conn = pyodbc.connect(
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={DB_CONFIG['server']};"
            f"DATABASE={DB_CONFIG['database']};"
            f"UID={DB_CONFIG['username']};"
            f"PWD={DB_CONFIG['password']};"
            f"TrustServerCertificate=yes;"
        )
        return conn
    except Exception as e:
        print("Database Connection Error:", e)
        return None


# Define Namespace
department_ns = api.namespace("departments", description="Operations related to Departments")
organization_ns = api.namespace("organization", description="Organization Models")
company_ns = api.namespace("company", description="Operations related to Company")
companies_ns = api.namespace("Companies", description="Operations related to Company")
employee_ns = api.namespace("employee", description="Operations related to employee")
company_job_ns = api.namespace("job", description="Operations related to job")
login_ns = api.namespace("login", description="Login API")
user_ns = api.namespace("user",description ="users API")
apply_ns = api.namespace("apply",description ="Apply API")


candidate_ns = api.namespace("candidate", description="Candidate APIs")
api.add_namespace(candidate_ns)

candidate_ns = api.namespace("candidate", description="Candidate APIs")
api.add_namespace(candidate_ns)

# --- Parser ---
candidate_id_parser = candidate_ns.parser()
candidate_id_parser.add_argument('userid', required=True, help="User ID is required")

candidate_parser = candidate_ns.parser()
# candidate_parser.add_argument('userid', required=True)
candidate_parser.add_argument('firstname', required=True)
candidate_parser.add_argument('lastname', required=True)
candidate_parser.add_argument('age',required=True)
candidate_parser.add_argument('dob', required=True)
candidate_parser.add_argument('gender', required=True)
candidate_parser.add_argument('phonenumber', required=True)
candidate_parser.add_argument('email',  required=True)
candidate_parser.add_argument('password', required=True)
candidate_parser.add_argument('address',required=True)
candidate_parser.add_argument('educationqualification', required=True)
candidate_parser.add_argument('location', required=True)
candidate_parser.add_argument('skills', required=True)
candidate_parser.add_argument('resume', type=FileStorage, location='files', required=True)
candidate_parser.add_argument('image', type=FileStorage, location='files', required=True)


application_parser = apply_ns.parser()
application_parser.add_argument('UserID', required=True, help='Candidate ID')
application_parser.add_argument('JobID', required=True, help='Job ID')
application_parser.add_argument('CompanyID', required=True, help='Company ID')
application_parser.add_argument('SalaryExpectations', required=True)
application_parser.add_argument('Skills', required=True)
application_parser.add_argument('Location', required=True)
application_parser.add_argument('EducationQualification', required=True)
application_parser.add_argument('Resume', type=FileStorage, location='files', required=True)




get_user_appliedjobs_model=apply_ns.model(
    'getuserappliedjobs',
    {
        'userID': fields.String(required=True)
    }
)

get_company_appliedjobs_model=apply_ns.model(
    'getcompanyappliedjobs',
    {
        'CompanyID': fields.String(required=True)
    }
)


get_user_notifymodel=user_ns.model(
    'getnotify',
    {
        'userID': fields.String(required=True)
    }
)





# Define Request Models
get_organization_model = organization_ns.model(
    'Get Organization',
    {
        'ORG_ID': fields.Integer(required=True, description="Department ID"),
        'Organizationname': fields.String(required=True, description="Department Name")
    }
)

create_organization_model = organization_ns.model(
    'Create_Organization',
    {
        'Organizationname': fields.String(required=True, description="Department Name")
    }
)
update_organization_model=company_ns.model(
    'update_organization',
    {
        'ORG_ID': fields.String(required=True),
        'Organizationname': fields.String(required=True)
    }
)

delete_organization_model = organization_ns.model(
    'Delete_Organization',
    {
        'ORG_ID': fields.Integer(required=True, description="Department ID")
    }
)

# Define Request Models
department_model = department_ns.model(
    'Get_Department',
    {
        'DeptID': fields.Integer(required=True, description="Department ID"),
        'Departmentname': fields.String(required=True, description="Department Name")
    }
)

create_department_model = department_ns.model(
    'Create_Department',
    {
        'CompanyID': fields.Integer(required=True, description="CompanyID"),
        'Departmentname': fields.String(required=True, description="Department Name")
    }
)

update_department_model=company_ns.model(
    'update_department',
    {
        'DeptID': fields.Integer(required=True),
        'Departmentname': fields.String(required=True)
    }
)
delete_department_model = department_ns.model(
    'Delete_Department',
    {
        'DeptID': fields.Integer(required=True, description="Department ID")
    }
)

create_company_model=company_ns.model(
    'Create_company',
    {
        'ORG_ID': fields.Integer(required=True),
        'CompanyName': fields.String(required=True)
    }
)

update_company_model=company_ns.model(
    'Update_company',
    {
        'CompanyID': fields.String(required=True),
        'CompanyName': fields.String(required=True)
    }
)

delete_company_model=company_ns.model(
    'Delete_Company',
    {
        'CompanyID': fields.String(required=True)
        # 'CompanyName': fields.String(required=True)
    }
)

create_companies_model=companies_ns.model(
    'Create_companies',
    {
        # 'CompanyID': fields.Integer(required=True),
        'CompanyName': fields.String(required=True),
        'username': fields.String(required=True),
        'password': fields.String(required=True),
        'location': fields.String(required=True),
        'employee_count': fields.String(required=True),
        'about': fields.String(required=True),
        'startdate': fields.String(required=True)
    }
)

update_companies_model=companies_ns.model(
    'Update_companies',
    {
        'CompanyID': fields.String(required=True),
        'CompanyName': fields.String(required=True),
        'username': fields.String(required=True),
        'password': fields.String(required=True),
        'location': fields.String(required=True),
        'employee_count': fields.String(required=True),
        'about': fields.String(required=True),
        'startdate': fields.String(required=True)
    }
)

delete_companies_model=companies_ns.model(
    'Delete_companies',
    {
        'CompanyID': fields.String(required=True)
        # 'CompanyName': fields.String(required=True)
    }
)

get_companies_model=companies_ns.model(
    'Delete_companies',
    {
        'CompanyID': fields.String(required=True)
        # 'CompanyName': fields.String(required=True)
    }
)

create_employee_model=employee_ns.model(
    'Create_Employee',
    {
        'firstname': fields.String(required=True),
        'lastname': fields.String(required=True),
        'Username': fields.String(required=True),
        'Passwords': fields.String(required=True),
        'age': fields.Integer(required=True),
        'DOB': fields.String(required=True),
        'gender': fields.String(required=True),
        'educationqualification': fields.String(required=True),
        'skills': fields.String(required=True),
        'gmail': fields.String(required=True),
        'salaryexpectations': fields.String(required=True),
        'hours': fields.Integer(required=True),
    }
)

update_employee_model=employee_ns.model(
    'Update_Employee',
    {
        'Emp_ID': fields.String(required=True),
        'firstname': fields.String(required=True),
        'lastname': fields.String(required=True),
        'age': fields.Integer(required=True),
        'DOB': fields.String(required=True),
        'gender': fields.String(required=True),
        'educationqualification': fields.String(required=True),
        'skills': fields.String(required=True),
        'gmail': fields.String(required=True),
        'salaryexpectations': fields.String(required=True),
        'hours': fields.Integer(required=True),
    }
)


get_employee_model=employee_ns.model(
    'Get_Employee',
    {
        'Emp_ID': fields.String(required=False),
        'Age': fields.String(required=False),
        'salary': fields.String(required=False),
        'hours': fields.String(required=False),
    }
)

delete_employee_model=employee_ns.model(
    'Delete_Employee',
    {
        'Emp_ID': fields.String(required=True)   
    }
)



create_job_model=company_job_ns.model(
    'Create_job',
    {
        'DeptID': fields.Integer(required=True),
        'CompanyID': fields.Integer(required=True),
        'Job_Title':fields.String(required=True),
        'gender': fields.String(required=True),
        'educationqualification': fields.String(required=True),
        'skills': fields.String(required=True),
        'salary_permonth': fields.Integer(required=True),
        'hours': fields.Integer(required=True),
    }
)

update_job_model=company_job_ns.model(
    'Update_job',
    {
        'JobID': fields.String(required=True),
        'Job_Title':fields.String(required=True),
        # 'CompanyName': fields.String(required=True),
        'gender': fields.String(required=True),
        'educationqualification': fields.String(required=True),
        'skills': fields.String(required=True),
        'salary_permonth': fields.String(required=True),
        'hours': fields.Float(required=True),
    }
)


get_job_model=company_job_ns.model(
    'Get_job',
    {
        'JobID': fields.String(required=False)
    }
)

delete_job_model=company_job_ns.model(
    'Delete_job',
    {
        'JobID': fields.String(required=True)   
    }
)

create_users=user_ns.model(
    'Create Users',
    {
        'name': fields.String(required=True),
        'password': fields.String(required=True),
        'role': fields.String(required=True)
    }
)

delete_user_model = user_ns.model(
    'Delete_Users',
    {
        'userID': fields.String(required=True)   
    }
)

get_user_model= user_ns.model(
    'Get_Users',
    {
        'userID': fields.String(required=True)   
    }
)

login_model= user_ns.model(
    'Login',
    {
        'name': fields.String(required=True),
        'password': fields.String(required=True)   
    }
)
login_modelforcompanies= companies_ns.model(
    'Login',
    {
        'username': fields.String(required=True),
        'password': fields.String(required=True)   
    }
)
login_modelforcandidate= candidate_ns.model(
    'Login',
    {
        'name': fields.String(required=True),
        'password': fields.String(required=True)   
    }
)

companies_create_job_model = companies_ns.model(
    'Create_Companies_Job',
    {
        'CompanyID': fields.Integer(required=True),
        'Job_Name': fields.String(required=True),
        'Salary': fields.String(required=True),
        'Education_Qualification': fields.String(required=True),
        'Skills': fields.String(required=True),
        'Location': fields.String(required=True),
        'Expierence': fields.String(required=True),
        'jobposteddate': fields.String(required=True)
    }
)

companies_update_job_model = companies_ns.model(
    'Update_Companies_Job',
    {
        'Job_ID': fields.Integer(required=True),
        'CompanyID': fields.Integer(required=True),
        'Job_Name': fields.String(required=True),
        'Salary': fields.String(required=True),
        'Education_Qualification': fields.String(required=True),
        'Skills': fields.String(required=True),
        'Location': fields.String(required=True),
        'Expierence': fields.String(required=True),
        'jobposteddate': fields.String(required=True)
    }
)

companies_delete_job_model = companies_ns.model(
    'Delete_Companies_Job',
    {
        'Job_ID': fields.Integer(required=True)
    }
)

companies_get_job_model = companies_ns.model(
    'Get_Companies_Job',
    {
        'Job_ID': fields.Integer(required=True)
    }
)


# ====================== GET ALL DEPARTMENTS ======================
@department_ns.route("/Get")
class DepartmentList(Resource):
    def get(self):
        """Fetch all departments"""
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM Department")
            columns = [column[0] for column in cursor.description]
            departments = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return jsonify({"data": departments})
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

# ====================== CREATE DEPARTMENT ======================
@department_ns.route("/Create")
class CreateDepartment(Resource):
    @department_ns.expect(create_department_model)
    def post(self):
        """Create a new department (DeptID auto-increments) ORG_ID"""
        data = request.json
        department_name = data.get("Departmentname")
        CompanyID = data.get("CompanyID")

        if not CompanyID and department_name :
            return {"message": "CompanyID and Departmentname is required"}, 400


        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500
        cursor = conn.cursor()
            # Check if username already exists
        cursor.execute("SELECT COUNT(*) FROM Company WHERE CompanyID = ? ", (CompanyID,))
        user_count = cursor.fetchone()[0]

        if user_count == 0:
            return {"message": f"CompanyID : '{CompanyID}' Not found."}, 400  # Return 400 if username exists
        
        cursor.execute("SELECT COUNT(*) FROM Department WHERE Departmentname = ? AND CompanyID = ? ", (department_name,CompanyID))
        user_count = cursor.fetchone()[0]

        if user_count > 0:
            return {"message": f"department_name : '{department_name}' already exists for this Company."}, 400  # Return 400 if username exists

        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO Department (Departmentname,CompanyID) VALUES (?,?)", (department_name,CompanyID))
            conn.commit()
            return {"message": "Department created successfully"}, 201
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

# ====================== UPDATE DEPARTMENT ======================
@department_ns.route("/Update")
class UpdateDepartment(Resource):
    @department_ns.expect(update_department_model)
    def post(self):
        """Update company details"""
        data = request.json
        DeptID = data.get("DeptID")
        Departmentname = data.get("Departmentname")

        if not Departmentname or not DeptID:
            return {"message": "DeptID and Departmentname are required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM  Department WHERE DeptID = ? ", (DeptID,))
        user_count = cursor.fetchone()[0]

        if user_count == 0:
            return {"message": f"DeptID : '{DeptID}' not found."}, 400  # Return 400 if username exists
        
        cursor.execute("SELECT COUNT(*) FROM Department WHERE DepartmentName = ? ", (Departmentname,))
        user_count = cursor.fetchone()[0]

        if user_count > 0:
            return {"message": f"Departmentname : '{Departmentname}' already exists."}, 400  # Return 400 if username exists


        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE Department SET DepartmentName = ? WHERE DeptID = ?",
                (Departmentname, DeptID),
            )
            if cursor.rowcount == 0:
                return {"message": "Department not found"}, 404

            conn.commit()
            return {"message": "Department updated successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()
# ====================== DELETE DEPARTMENT ======================
@department_ns.route("/Delete")
class DeleteDepartment(Resource):
    @department_ns.expect(delete_department_model)
    def post(self):
        """Delete a department by DeptID"""
        data = request.json
        dept_id = data.get("DeptID")

        if not dept_id:
            return {"message": "DeptID is required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM Department WHERE DeptID = ? ", (dept_id))
            user_count = cursor.fetchone()[0]

            if user_count == 0:
                return {"message": f" Given DepartmentID :{dept_id} was not found"}, 404  # If no user found
            
            cursor.execute("DELETE FROM Department WHERE DeptID = ?", (dept_id,))
            if cursor.rowcount == 0:
                return {"message": "Department not found"}, 404

            conn.commit()
            return {"message": "Department deleted successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

# ====================== GET ALL ORGANIZATIONS ======================
@organization_ns.route("/Get")
class OrganizationList(Resource):
    def get(self):
        """Fetch all Organizations"""
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM Organization")
            columns = [column[0] for column in cursor.description]
            departments = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return jsonify({"data": departments})
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

# ====================== CREATE ORGANIZATIONS ======================
@organization_ns.route("/Create")
class CreateOrganizations(Resource):
    @organization_ns.expect(create_organization_model)
    def post(self):
        """Create a new department (DeptID auto-increments) ORG_ID"""
        data = request.json
        Organization_Name = data.get("Organizationname")
        # ORG_ID = data.get("ORG_ID")

        # if not ORG_ID:
        #     return {"message": "ORG_ID is required"}, 400
        if not Organization_Name:
            return {"message": "Organization_Name is required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500
        cursor = conn.cursor()
            # Check if username already exists
        cursor.execute("SELECT COUNT(*) FROM Organization WHERE Organization_Name = ? ", (Organization_Name,))
        user_count = cursor.fetchone()[0]

        if user_count > 0:
            return {"message": f"Organization_Name : '{Organization_Name}' already exists for this Organization."}, 400  # Return 400 if username exists


        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO Organization (Organization_Name) VALUES (?)", (Organization_Name))
            conn.commit()
            return {"message": "Organization created successfully"}, 201
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

# ====================== UPDATE ORGANIZATIONS ======================
@organization_ns.route("/Update")
class UpdateOrganization(Resource):
    @organization_ns.expect(update_organization_model)
    def post(self):
        """Update company details"""
        data = request.json
        ORG_ID = data.get("ORG_ID")
        Organizationname = data.get("Organizationname")

        if not Organizationname or not ORG_ID:
            return {"message": "CompanyID and CompanyName are required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM  Organization WHERE ORG_ID = ? ", (ORG_ID,))
        user_count = cursor.fetchone()[0]

        if user_count == 0:
            return {"message": f"ORG_ID : '{ORG_ID}' not found."}, 400  # Return 400 if username exists
        
        cursor.execute("SELECT COUNT(*) FROM Organization WHERE Organization_Name = ? ", (Organizationname,))
        user_count = cursor.fetchone()[0]

        if user_count > 0:
            return {"message": f"Organization_Name : '{Organizationname}' already exists."}, 400  # Return 400 if username exists


        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE Organization SET Organization_Name = ? WHERE ORG_ID = ?",
                (Organizationname, ORG_ID),
            )
            if cursor.rowcount == 0:
                return {"message": "Organization not found"}, 404

            conn.commit()
            return {"message": "Organization updated successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

# ====================== DELETE ORGANIZATIONS ======================
@organization_ns.route("/Delete")
class DeleteOrganization(Resource):
    @organization_ns.expect(delete_organization_model)
    def post(self):
        """Delete a department by DeptID"""
        data = request.json
        ORG_ID = data.get("ORG_ID")

        if not ORG_ID:
            return {"message": "ORG_ID is required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM Organization WHERE ORG_ID = ? ", (ORG_ID))
            user_count = cursor.fetchone()[0]

            if user_count == 0:
                return {"message": f" Given OrganizationID :{ORG_ID} was not found"}, 404  # If no user found
            
            cursor.execute("DELETE FROM Organization WHERE ORG_ID = ?", (ORG_ID,))
            if cursor.rowcount == 0:
                return {"message": "Organization not found"}, 404

            conn.commit()
            return {"message": "Department deleted successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


# ====================== COMPANY LIST ======================
@company_ns.route("/Get")
class CompanyList(Resource):
    def get(self):
        """Fetch all companies"""
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM Company")
            columns = [column[0] for column in cursor.description]
            companies = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return jsonify({"data": companies})
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


# ====================== CREATE COMPANY ======================
@company_ns.route("/Create")
class CreateCompany(Resource):
    @company_ns.expect(create_company_model)
    def post(self):
        """Create a new company (CompanyID auto-increments)"""
        data = request.json
        # dept_id = data.get("DeptID")
        # dept_name = data.get("DeptName")
        company_name = data.get("CompanyName")
        ORG_ID = data.get("ORG_ID")


        if not ORG_ID or not company_name:
            return {"message": "ORG_ID and CompanyName are required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM Organization WHERE ORG_ID = ? ", (ORG_ID))
        user_count = cursor.fetchone()[0]

        if user_count == 0:
            return {"message": f"ORG_ID : '{ORG_ID}' not  exists."}, 400  # Return 400 if username exists
        
        cursor.execute("SELECT COUNT(*) FROM Company WHERE CompanyName = ?  AND ORG_ID = ? ", (company_name,ORG_ID))
        user_count = cursor.fetchone()[0]

        if user_count > 0:
            return {"message": f"company_name : '{company_name}' already  exists for this Department."}, 400  # Return 400 if username exists
        
        try:
            cursor.execute(
                "INSERT INTO Company (ORG_ID, CompanyName) VALUES (?, ?)",
                (ORG_ID, company_name),
            )
            conn.commit()
            return {"message": "Company created successfully"}, 201
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


# ====================== UPDATE COMPANY ======================
@company_ns.route("/Update")
class UpdateCompany(Resource):
    @company_ns.expect(update_company_model)
    def post(self):
        """Update company details"""
        data = request.json
        company_id = data.get("CompanyID")
        company_name = data.get("CompanyName")

        if not company_id or not company_name:
            return {"message": "CompanyID and CompanyName are required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM  Company WHERE CompanyID = ? ", (company_id,))
        user_count = cursor.fetchone()[0]

        if user_count == 0:
            return {"message": f"CompanyID : '{company_id}' not found."}, 400  # Return 400 if username exists
        
        cursor.execute("SELECT COUNT(*) FROM Company WHERE CompanyName = ? ", (company_name,))
        user_count = cursor.fetchone()[0]

        if user_count > 0:
            return {"message": f"company_name : '{company_name}' already exists."}, 400  # Return 400 if username exists


        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE Company SET CompanyName = ? WHERE CompanyID = ?",
                (company_name, company_id),
            )
            if cursor.rowcount == 0:
                return {"message": "Company not found"}, 404

            conn.commit()
            return {"message": "Company updated successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


# ====================== DELETE COMPANY ======================
@company_ns.route("/Delete")
class DeleteCompany(Resource):
    @company_ns.expect(delete_company_model)
    def post(self):
        """Delete a company by CompanyID"""
        data = request.json
        company_id = data.get("CompanyID")
        # company_name = data.get("CompanyName")

        if not company_id :
            return {"message": "CompanyID  are required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM Company WHERE CompanyID = ?", (company_id))
            user_count = cursor.fetchone()[0]

            if user_count == 0:
                return {"message": f" Given CompanyID not found"}, 404  # If no user found
            cursor.execute(
                "DELETE FROM Company WHERE CompanyID = ?",
                (company_id),
            )
            if cursor.rowcount == 0:
                return {"message": "Company not found"}, 404

            conn.commit()
            return {"message": "Company deleted successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


@employee_ns.route("/Get")
class EmployeeList(Resource):
    def get(self):
        """Fetch all employees"""
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM Employee")
            columns = [column[0] for column in cursor.description]
            employees = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return jsonify({"data": employees})
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

@employee_ns.route("/Create")
class CreateEmployee(Resource):
    @employee_ns.expect(create_employee_model)
    def post(self):
        try:
            """Create a new employee (Emp_ID auto-increments)"""
            data = request.json
            first_name = data.get("firstname")
            last_name = data.get("lastname")
            Username = data.get("Username")
            Passwords = data.get("Passwords")            
            age = data.get("age")
            dob = data.get("DOB")
            gender = data.get("gender")
            education_qualification = data.get("educationqualification")
            skills = data.get("skills")
            gmail = data.get("gmail")
            salary_expectations = data.get("salaryexpectations")
            hours = data.get("hours")

            if not all([first_name, last_name,Username, Passwords,age, dob, gender, education_qualification, skills, gmail, salary_expectations, hours]):
                return {"message": "All fields are required"}, 400

            conn = get_db_connection()
            if not conn:
                return {"message": "Database connection failed"}, 500

            cursor = conn.cursor()
            try:
                cursor.execute("SELECT COUNT(*) FROM users WHERE Username = ? and Passwords = ? ", (Username,Passwords))
                user_exists = cursor.fetchone()[0]

                if user_exists==0:
                    return {"message": f"Invalid '{Username}' or Password : '{Passwords}'"}, 400  # Return 400 if employee already exists
                
                cursor.execute("SELECT COUNT(*) FROM Employee WHERE Username = ?", (Username,))
                user_exists = cursor.fetchone()[0]

                if user_exists > 0:
                    return {"message": f"Employee with Username '{Username}' already exists."}, 400  # Return 400 if employee already exists


                cursor.execute(
                    "INSERT INTO Employee (FirstName, LastName,Username,Passwords, Age, DOB, Gender, Education_Qualification, Skills, Gmail, Salary_Expectations, Hours) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?,?,?, ?, ?, ?)",
                    (first_name, last_name,Username,Passwords, age, dob, gender, education_qualification, skills, gmail, salary_expectations, hours),
                )
                conn.commit()
                return {"message": "Employee created successfully"}, 201
            except Exception as e:
                conn.rollback()
                return {"message": str(e)}, 500
            finally:
                cursor.close()
                conn.close()
        except Exception as e :
            return { "result":{"message": "Exception while Creating Employeee"}}, HTTPStatus.BAD_REQUEST

@employee_ns.route("/Update")
class UpdateEmployee(Resource):
    @employee_ns.expect(update_employee_model)
    def post(self):
        try:
            """Update employee details"""
            data = request.json
            emp_id = data.get("Emp_ID")
            first_name = data.get("firstname")
            last_name = data.get("lastname")
            age = data.get("age")
            dob = data.get("DOB")
            gender = data.get("gender")
            education_qualification = data.get("educationqualification")
            skills = data.get("skills")
            gmail = data.get("gmail")
            salary_expectations = data.get("salaryexpectations")
            hours = data.get("hours")

            if not emp_id or not first_name or not last_name:
                return {"message": "EmpID, FirstName, and LastName are required"}, 400

            conn = get_db_connection()
            if not conn:
                return {"message": "Database connection failed"}, 500

            cursor = conn.cursor()
            try: # Gender, Education_Qualification, Skills, Gmail, Salary_Expectations, Hours
                cursor.execute(
                    "UPDATE Employee SET FirstName = ?, LastName = ?, Age = ?, DOB = ?, Gender = ?, Education_Qualification = ?, Skills = ?, "
                    "Gmail = ?, Salary_Expectations = ?, Hours = ? WHERE EmpID = ?",
                    (first_name, last_name, age, dob, gender, education_qualification, skills, gmail, salary_expectations, hours, emp_id),
                )
                if cursor.rowcount == 0:
                    return {"message": "Employee not found"}, 404

                conn.commit()
                return {"message": "Employee updated successfully"}, 200
            except Exception as e:
                conn.rollback()
                return {"message": str(e)}, 500
            finally:
                cursor.close()
                conn.close()
        except Exception as e :
            return { "result":{"message": "Exception while Updating Employeee"}}, HTTPStatus.BAD_REQUEST

@employee_ns.route("/Delete")
class DeleteEmployee(Resource):
    @employee_ns.expect(delete_employee_model)
    def post(self):
        try: 
            """Delete an employee by Emp_ID"""
            data = request.json
            emp_id = data.get("Emp_ID")

            if emp_id == '':
                return {"message": "Emp_ID is required"}, 400

            conn = get_db_connection()
            if not conn:
                return {"message": "Database connection failed"}, 500

            cursor = conn.cursor()
            try:
                cursor.execute("SELECT COUNT(*) FROM Employee WHERE EmpID = ?", (emp_id,))
                user_count = cursor.fetchone()[0]

                if user_count == 0:
                    return {"message": f"Employee with EmpID : {emp_id} not found"}, 404  # If no user found
                cursor.execute(
                    "DELETE FROM Employee WHERE EmpID = ?",
                    (emp_id,),
                )
                if cursor.rowcount == 0:
                    return {"message": "Employee not found"}, 404

                conn.commit()
                return {"message": "Employee deleted successfully"}, 200
            except Exception as e:
                conn.rollback()
                return {"message": str(e)}, 500
            finally:
                cursor.close()
                conn.close()
        except Exception as e :
            return { "result":{"message": "Exception while deleting Employeee"}}, HTTPStatus.BAD_REQUEST


@employee_ns.route("/GetDetails")
class GetEmployeeDetails(Resource):
    @employee_ns.expect(get_employee_model)
    def post(self):
        try:
            """Fetch employee details based on filters"""
            data = request.args
            emp_id = data.get("Emp_ID")
            age = data.get("Age")
            salary_expectations = data.get("salary")
            hours = data.get("hours")

            # Initialize filters list to dynamically build the query
            filters = []
            query = "SELECT * FROM Employee WHERE 1=1"

            # Append conditions to query if the filters are provided
            if emp_id !='':
                query += " AND EmpID = ?"
                filters.append(emp_id)
            if age !='':
                query += " AND Age = ?"
                filters.append(age)
            if salary_expectations!='':
                query += " AND Salary_expectations = ?"
                filters.append(salary_expectations)
            if hours!='':
                query += " AND Hours = ?"
                filters.append(hours)

            # Establish the database connection
            conn = get_db_connection()
            if not conn:
                return {"message": "Database connection failed"}, 500

            cursor = conn.cursor()

            try:
                # Execute the query with dynamic filters
                cursor.execute(query, tuple(filters))
                columns = [column[0] for column in cursor.description]
                employees = [dict(zip(columns, row)) for row in cursor.fetchall()]
                
                # If no employees found, return empty list
                if not employees:
                    return {"message": "No matching employees found"}, 404

                return jsonify({"data": employees})

            except Exception as e:
                # If there's an error in executing the query, return it
                return {"message": f"Error: {str(e)}"}, 500

            finally:
                # Clean up: close the cursor and the database connection
                cursor.close()
                conn.close()

        except Exception as e:
            # Return generic exception message for unexpected errors
            return {"message": "Exception while fetching employee details. Please try again."}, HTTPStatus.BAD_REQUEST

@company_job_ns.route("/Get")
class JobList(Resource):
    def get(self):
        """Fetch all jobs"""
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM Job")
            columns = [column[0] for column in cursor.description]
            jobs = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return jsonify({"data": jobs})
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

@company_job_ns.route("/Create")
class CreateJob(Resource):
    @company_job_ns.expect(create_job_model)
    def post(self):
        """Create a new job (JobID auto-increments)"""
        data = request.json
        dept_id = data.get("DeptID")
        company_id = data.get("CompanyID")
        Job_Title = data.get("Job_Title")
        gender = data.get("gender")
        education_qualification = data.get("educationqualification")
        skills = data.get("skills")
        salary_expectations = data.get("salary_permonth")
        hours = data.get("hours")

        if not all([dept_id, company_id,Job_Title, gender, education_qualification, skills, salary_expectations, hours]):
            return {"message": "All fields are required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM Department WHERE DeptID = ? AND CompanyID = ?  ", (dept_id,company_id))
            user_count = cursor.fetchone()[0]

            if user_count == 0:
                return {"message": f"dept_id : '{dept_id}' and company_id : '{company_id}' Not match for this Company."}, 400  # Return 400 if username exists

            cursor.execute("SELECT COUNT(*) FROM Job WHERE Job_Title = ? ", (Job_Title,))
            user_count = cursor.fetchone()[0]

            if user_count > 0:
                return {"message": f"Job_Title : '{Job_Title}' already exists for this Company."}, 400  # Return 400 if username exists
            
            cursor.execute(
                "INSERT INTO Job (DeptID, CompanyID,Job_Title, Gender, Education_qualification, Skills, Salary_expectations, Working_Hours) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (dept_id, company_id,Job_Title, gender, education_qualification, skills, salary_expectations, hours),
            )
            conn.commit()
            return {"message": "Job created successfully"}, 201
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

@company_job_ns.route("/Update")
class UpdateJob(Resource):
    @company_job_ns.expect(update_job_model)
    def post(self):
        """Update job details"""
        data = request.json
        job_id = data.get("JobID")
        Job_Title = data.get("Job_Title")
        # company_name = data.get("CompanyName")
        gender = data.get("gender")
        education_qualification = data.get("educationqqualification")
        skills = data.get("skills")
        salary_expectations = data.get("salary_permonth")
        hours = data.get("hours")

        if not job_id  :
            return {"message": "JobID is required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM Job WHERE JobID = ? ", (job_id))
            user_count = cursor.fetchone()[0]

            if user_count == 0:
                return {"message": f"job_id : '{job_id}' Not Found for this Company."}, 400  # Return 400 if username exists
            
            cursor.execute(
                "UPDATE Job SET Gender = ?, Education_qualification = ?, Skills = ?, "
                "salary_expectations = ?, Job_Title = ? ,Working_Hours = ? WHERE JobID = ?",
                ( gender, education_qualification, skills, salary_expectations,Job_Title, hours, job_id),
            )
            if cursor.rowcount == 0:
                return {"message": "Job not found"}, 404

            conn.commit()
            return {"message": "Job updated successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


@company_job_ns.route("/Delete")
class DeleteJob(Resource):
    @company_job_ns.expect(delete_job_model)
    def post(self):
        """Delete a job by JobID"""
        data = request.json
        job_id = data.get("JobID")

        if not job_id:
            return {"message": "JobID is required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) FROM Job WHERE JobID = ?", (job_id,))
            user_count = cursor.fetchone()[0]

            if user_count == 0:
                return {"message": f"JOB with job_id : {job_id} not found"}, 404  # If no user found
            
            cursor.execute(
                "DELETE FROM Job WHERE JobID = ?",
                (job_id,),
            )
            if cursor.rowcount == 0:
                return {"message": "Job not found"}, 404

            conn.commit()
            return {"message": "Job deleted successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


@user_ns.route("/CreateUser")
class CreateUser(Resource):
    @user_ns.expect(create_users)
    def post(self):
        """Create a new user (UserID auto-increments)"""
        data = request.json
        username = data.get("name")
        password = data.get("password")
        role = data.get("role", "user")  # Default role is 'user' if not provided

        if not username or not password:
            return {"message": "Username and password are required"}, 400
        
        # No password hashing, storing plain text password directly
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500
        
        cursor = conn.cursor()
        try:
            # Check if username already exists
            cursor.execute("SELECT COUNT(*) FROM users WHERE Username = ? ", (username,))
            user_count = cursor.fetchone()[0]

            if user_count > 0:
                return {"message": f"Username '{username}' already exists."}, 400  # Return 400 if username exists

            # Insert the new user
            cursor.execute("INSERT INTO users (Username, Passwords, role) VALUES (?, ?, ?)", 
                           (username, password, role))  # Store plain password
            conn.commit()
            return {"message": "User created successfully"}, 201
        
        except Exception as e:
            conn.rollback()
            return {"message": f"Error creating user: {str(e)}"}, 500
        finally:
            cursor.close()
            conn.close()

@user_ns.route("/DeleteUser")
class DeleteUser(Resource):
    @user_ns.expect(delete_user_model)
    def post(self):
        """Delete a user by UserID"""
        data = request.json
        user_id = data.get("userID")

        if not user_id:
            return {"message": "UserID is required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            # Check if user exists
            cursor.execute("SELECT COUNT(*) FROM users WHERE userID = ?", (user_id,))
            user_count = cursor.fetchone()[0]

            if user_count == 0:
                return {"message": f"User with UserID {user_id} not found"}, 404  # If no user found

            # Proceed to delete the user
            cursor.execute("DELETE FROM users WHERE userID = ?", (user_id,))
            conn.commit()

            if cursor.rowcount == 0:
                return {"message": "Error deleting user"}, 500  # If deletion didn't affect any rows

            return {"message": "User deleted successfully"}, 200

        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


@user_ns.route("/GetAllUsers")
class GetAllUsers(Resource):
    def get(self):
        """Get all users"""
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            # Fetch all users
            cursor.execute("SELECT * FROM users")
            users = cursor.fetchall()

            if not users:
                return {"message": "No users found"}, 404  # If no users found

            # Format user details
            all_users = []
            for user in users:
                user_details = {
                    "id": user[0],
                    "name": user[1],
                    "role": user[3]
                    # "password": user[3]  # Assuming plain text password for now
                }
                all_users.append(user_details)

            return {"message": "Users found", "data": all_users}, 200

        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


@user_ns.route("/GetUser")
class GetUser(Resource):
    @user_ns.expect(get_user_model)  # Expect the model for validation
    def post(self):
        """Get a user by UserID using a model for inpost validation"""
        # Get the userID from the query parameters
        user_id = request.args.get("userID")  # Get 'userID' from the query string

        if user_id  == '':
            return {"message": "UserID is required"}, 400  # If userID is not provided, return an error

        # Database connection
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500  # If database connection fails
        
        cursor = conn.cursor()
        try:
            # Query to fetch user details by userID
            cursor.execute("SELECT * FROM users WHERE userID = ?", (user_id,))
            print(cursor)
            user = cursor.fetchone()
            print(user)

            if  len(user) == 0:
                return {"message": f"User with UserID {user_id} not found"}, 404  # If no user found with the provided userID

            # Format the user details (adjust based on your table structure)
            user_details = {
                "userID": user[0],
                "username": user[1],
                "role": user[2]
                # Password is not included in the response for security reasons
            }

            return {"message": "User found", "data": user_details}, 200

        except Exception as e:
            return {"message": f"An error occurred: {str(e)}"}, 500  # Return error message if something goes wrong
        finally:
            cursor.close()
            conn.close()

# Login API
@login_ns.route("/login")
class Login(Resource):
    @user_ns.expect(login_model)  # Expect the model for validation
    def post(self):
        """Login a user and return role if credentials are correct"""
        # Get the username and password from the request body (in JSON format)
        data = request.json
        username = data.get('name')
        password = data.get('password')

        if not username or not password:
            return {"message": "Username and password are required"}, 400

        # Database connection
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            # Query to fetch user by username and password (simple example, consider hashing passwords in real-world apps)
            cursor.execute("SELECT userID, username, role FROM users WHERE Username = ? AND Passwords = ?", (username, password))
            user = cursor.fetchone()

            if not user:
                return {"message": "Invalid username or password"}, 401  # Invalid login credentials

            # Prepare the response with user details (role included)
            user_details = {
                "id": user[0],
                "name": user[1],
                "role": user[2]  # "user" or "admin"
            }

            return {"message": " Login successful", "user": user_details}, 200

        except Exception as e:
            return {"message": f"An error occurred: {str(e)}"}, 500  # Return error message if something goes wrong
        finally:
            cursor.close()
            conn.close()

@login_ns.route("/GetCountsForCompanyData")
class GetCountsForCompanyData(Resource):
    def get(self):
        """Fetch counts from multiple tables related to company data"""
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            # Query to fetch count from multiple tables
            cursor.execute("SELECT COUNT(*) FROM Company")
            company_count = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM Department")
            department_count = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM Employee")
            employee_count = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM Job")
            job_count = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM Organization")
            organization_count = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM users")
            users_count = cursor.fetchone()[0]

            # Aggregating the results
            counts = {
                "Company": company_count,
                "Department": department_count,
                "Employee": employee_count,
                "Job": job_count,
                "Organization": organization_count,
                "Users": users_count
            }

            return {"data": counts}, 200
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

# =================== CRUD Routes ===================

@companies_ns.route("/Create")
class CreateCompanie(Resource):
    @companies_ns.expect(create_companies_model)
    def post(self):
        data = request.json
        company_name = data.get("CompanyName")
        username = data.get("username")
        password = data.get("password")
        location = data.get("location")
        employee_count = data.get("employee_count")
        about = data.get("about")
        startdate = data.get("startdate")
        print(company_name,username,password,location,employee_count,about,startdate)

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM Companies WHERE username = ?  AND password = ? ", (username,password))
            user_count = cursor.fetchone()[0]

            if user_count > 0:
                return {"message": f"Username '{username}' and Password '{password}' already exists."}, 400
            cursor.execute("""
                INSERT INTO Companies 
                (CompanyName, username, password, location, employee_count, about, startdate)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (company_name, username, password, location, employee_count, about, startdate))
            conn.commit()
            return {"message": "Company created successfully"}, 201
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

@companies_ns.route("/Update")
class UpdateCompanie(Resource):
    @companies_ns.expect(update_companies_model)
    def post(self):
        data = request.json
        company_id = data.get("CompanyID")
        company_name = data.get("CompanyName")
        username = data.get("username")
        password = data.get("password")
        location = data.get("location")
        employee_count = data.get("employee_count")
        about = data.get("about")
        startdate = data.get("startdate")

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM Companies WHERE CompanyID = ?", (company_id,))
            if cursor.fetchone()[0] == 0:
                return {"message": f"CompanyID {company_id} not found"}, 404

            cursor.execute("""
                UPDATE Companies
                SET CompanyName = ?, username = ?, password = ?, location = ?, employee_count = ?, about = ?, startdate = ?
                WHERE CompanyID = ?
            """, (company_name, username, password, location, employee_count, about, startdate, company_id))
            conn.commit()
            return {"message": "Company updated successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

@companies_ns.route("/Delete")
class DeleteCompanie(Resource):
    @companies_ns.expect(delete_companies_model)
    def post(self):
        data = request.json
        company_id = data.get("CompanyID")

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM Companies WHERE CompanyID = ?", (company_id,))
            if cursor.fetchone()[0] == 0:
                return {"message": f"CompanyID {company_id} not found"}, 404

            cursor.execute("DELETE FROM Companies WHERE CompanyID = ?", (company_id,))
            conn.commit()
            return {"message": "Company deleted successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

@companies_ns.route("/Get")
class Getompanie(Resource):
    @companies_ns.expect(get_companies_model)
    def post(self):
        data = request.json
        company_id = data.get("CompanyID")

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Companies WHERE CompanyID = ?", (company_id,))
            row = cursor.fetchone()

            if not row:
                return {"message": f"CompanyID {company_id} not found"}, 404

            columns = [col[0] for col in cursor.description]
            return {"data": dict(zip(columns, row))}, 200
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

@companies_ns.route("/Getjobbycompany")
class GetCompaniesJobByCompany(Resource):
    @companies_ns.expect(get_companies_model)
    def post(self):
        data = request.json
        company_id = data.get("CompanyID")

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM CompaniesJob WHERE CompanyID = ?", (company_id,))
            rows = cursor.fetchall()

            if not rows:
                return {"message": f"No jobs found for CompanyID {company_id}"}, 404

            columns = [col[0] for col in cursor.description]
            jobs = [dict(zip(columns, row)) for row in rows]

            return {"data": jobs}, 200
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

@companies_ns.route("/GetAll")
class GetAllCompanies(Resource):
    def get(self):
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Companies")
            rows = cursor.fetchall()

            if not rows:
                return {"message": "No companies found."}, 404

            columns = [col[0] for col in cursor.description]
            return {"data": [dict(zip(columns, row)) for row in rows]}, 200
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()



# Function to fetch Job and Employee data as DataFrames
def fetch_data():
    conn = get_db_connection()
    if conn is None:
        return None, None

    try:
        job_query = "SELECT DeptID, CompanyID, Job_Title, Education_qualification, Skills FROM Job"
        employee_query = "SELECT FirstName, Education_qualification, Skills, Gmail FROM Employee"

        job_df = pd.read_sql(job_query, conn)
        employee_df = pd.read_sql(employee_query, conn)

        return job_df, employee_df
    except Exception as e:
        print("Error fetching data:", e)
        return None, None
    finally:
        conn.close()


@candidate_ns.route('/Create')
class CreateCandidate(Resource):
    @candidate_ns.expect(candidate_parser)
    def post(self):
        form = request.form
        resume = request.files.get('resume')
        image = request.files.get('image')

        # if not form or not resume or not image:
        #     return {"message": "Missing form data or files."}, 400

        # firstname = request.values.get("firstname")
        # lastname = request.values.get("lastname")
        # age = request.values.get("age")
        # dob = request.values.get("dob")
        # gender = request.values.get("gender")
        # phonenumber = request.values.get("phonenumber")
        # email = request.values.get("email")
        # password = request.values.get("password")
        # address = request.values.get("address")
        # education = request.values.get("educationqualification")
        # location = request.values.get("location")
        # skills = request.values.get("skills")

        firstname = request.values.get("firstname")
        lastname = request.values.get("lastname")
        age = request.values.get("age")
        dob = request.values.get("dob")
        gender = request.values.get("gender")
        phonenumber = request.values.get("phonenumber")
        email = request.values.get("email")
        password = request.values.get("password")
        address = request.values.get("address")
        education = request.values.get("educationqualification")
        location = request.values.get("location")
        skills = request.values.get("skills")

        # Save files
        # if not allowed_file(resume.filename) or not allowed_file(image.filename):
        #     return {"message": "Unsupported file type."}, 400

        # resume_path = os.path.join(UPLOAD_FOLDER, resume.filename)
        # image_path = os.path.join(UPLOAD_FOLDER, image.filename)
        # resume.save(resume_path)
        # image.save(image_path)

        # Save files
        resume_path = os.path.join(UPLOAD_FOLDER, resume.filename)
        image_path = os.path.join(UPLOAD_FOLDER, image.filename)
        resume.save(resume_path)
        image.save(image_path)

        # Store only filenames in DB
        resume_filename = resume.filename
        image_filename = image.filename


        # Insert into DB
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM UserProfiles WHERE email = ?  AND password = ? ", (email,password))
            user_count = cursor.fetchone()[0]

            if user_count > 0:
                return {"message": f"Username '{email}' and Password '{password}' already exists."}, 400
        
            cursor.execute("""
                INSERT INTO UserProfiles 
                (firstname, lastname,age, dob,gender,phonenumber,email,password,address,location,
                education, skills, resume_path, image_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?,?, ?, ?, ?, ?, ?)
            """, (
                firstname, lastname,age, dob,gender,phonenumber,email,password,address,location,
                education, skills, resume_filename, image_filename
            ))
            conn.commit()
            return {"message": "Candidate created successfully"}, 201
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

# --- GET ALL CANDIDATES API ---
@candidate_ns.route("/GetAllCandidates")
class GetAllCandidates(Resource):
    def get(self):
        """Fetch all candidates"""
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT * FROM UserProfiles;
            """)
            candidates = cursor.fetchall()

            if not candidates:
                return {"message": "No candidates found"}, 404

            candidate_list = []
            for cand in candidates:
                print(cand)
                candidate_list.append({
                    "id": cand[0],
                    "firstname": cand[1],
                    "lastname": cand[2],
                    "age": cand[3],
                    "dob": cand[4],
                    "gender": cand[5],
                    "phonenumber": cand[6],
                    "email": cand[7],
                    "password": cand[8],
                    "address": cand[9],
                    "location":cand[10],
                    "educationqualification": cand[11],
                    "skills": cand[12],
                    "resumepath": cand[13],
                    "imagepath": cand[14]
                })

            return {"data": candidate_list}, 200
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

@candidate_ns.route("/Update")
class UpdateCandidate(Resource):
    @candidate_ns.expect(candidate_parser,candidate_id_parser)
    def post(self):
        form = request.form
        resume = request.files.get('resume')
        image = request.files.get('image')
        userid = request.values.get('userid')

        firstname = request.values.get("firstname")
        lastname = request.values.get("lastname")
        age = request.values.get("age")
        dob = request.values.get("dob")
        gender = request.values.get("gender")
        phonenumber = request.values.get("phonenumber")
        email = request.values.get("email")
        password = request.values.get("password")
        address = request.values.get("address")
        education = request.values.get("educationqualification")
        location = request.values.get("location")
        skills = request.values.get("skills")

        # Save files
        # resume_path = os.path.join(UPLOAD_FOLDER, resume.filename)
        # image_path = os.path.join(UPLOAD_FOLDER, image.filename)
        # resume.save(resume_path)
        # image.save(image_path)

        # Save files
        resume_path = os.path.join(UPLOAD_FOLDER, resume.filename)
        image_path = os.path.join(UPLOAD_FOLDER, image.filename)
        resume.save(resume_path)
        image.save(image_path)

        # Store only filenames in DB
        resume_filename = resume.filename
        image_filename = image.filename


        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM UserProfiles WHERE userid = ?", (userid,))
            if cursor.fetchone()[0] == 0:
                return {"message": f"User ID {userid} not found"}, 404

            cursor.execute("""
                UPDATE UserProfiles SET
                    firstname = ?, lastname = ?, age = ?, dob = ?, gender = ?, phonenumber = ?,
                    email = ?, password = ?, address = ?, location = ?, education = ?, skills = ?,
                    resume_path = ?, image_path = ?
                WHERE userid = ?
            """, (
                firstname, lastname, age, dob, gender, phonenumber, email, password,
                address, location, education, skills, resume_filename, image_filename, userid
            ))
            conn.commit()
            return {"message": "Candidate updated successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

@candidate_ns.route("/Delete")
class DeleteCandidate(Resource):
    @candidate_ns.expect(candidate_id_parser)
    def post(self):
        userid = request.values.get('userid')

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM UserProfiles WHERE userid = ?", (userid,))
            if cursor.fetchone()[0] == 0:
                return {"message": f"User ID {userid} not found"}, 404

            cursor.execute("DELETE FROM UserProfiles WHERE userid = ?", (userid,))
            conn.commit()
            return {"message": "Candidate deleted successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

@candidate_ns.route("/GetByID")
class GetCandidateByID(Resource):
    @candidate_ns.expect(candidate_id_parser )
    def post(self):
        userid = request.values.get('userid')

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM UserProfiles WHERE userid = ?", (userid,))
            cand = cursor.fetchone()
            if not cand:
                return {"message": f"No candidate found with ID {userid}"}, 404

            columns = [col[0] for col in cursor.description]
            candidate_data = dict(zip(columns, cand))

            return {"data": candidate_data}, 200
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


@candidate_ns.route("/login")
class Logins(Resource):
    @candidate_ns.expect(login_modelforcandidate)
    def post(self):
        """Login a user and return profile if credentials are correct"""

        data = request.json
        username = data.get('name')  # expected to be email
        password = data.get('password')

        if not username or not password:
            return {"message": "Username and password are required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()

            # Get user by email
            cursor.execute("SELECT * FROM UserProfiles WHERE email = ?", (username,))
            user = cursor.fetchone()

            if not user:
                return {"message": "Invalid username or password"}, 401

            # Check password (plaintext, not secure)
            if user[8] != password:
                return {"message": "Invalid username or password"}, 401

            # Convert result to dict using column names
            columns = [col[0] for col in cursor.description]
            user_data = dict(zip(columns, user))

            return {"message": "Login successful", "data": user_data}, 200

        except Exception as e:
            return {"message": f"An error occurred: {str(e)}"}, 500
        finally:
            cursor.close()
            conn.close()

# Login API
@companies_ns.route("/login")
class Getompanie(Resource):
    @companies_ns.expect(login_modelforcompanies)
    def post(self):
        data = request.json
        username = data.get("username")
        password = data.get("password")

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT CompanyID,CompanyName,username,location,employee_count,about,startdate FROM Companies WHERE username = ? AND password = ? ", (username,password))
            row = cursor.fetchone()

            if not row:
                return {"message": f" Invalid  Username {username} And  password {password}"}, 404

            columns = [col[0] for col in cursor.description]
            return {"data": dict(zip(columns, row))}, 200
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()# Function to send email notifications


@companies_ns.route("/Job/Create")
class CreateCompaniesJob(Resource):
    @companies_ns.expect(companies_create_job_model)
    def post(self):
        data = request.json
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO CompaniesJob
                (CompanyID ,Job_Name, Salary, Education_Qualification, Skills, Location, Expierence,Job_posted_date)
                VALUES (?,?, ?, ?, ?, ?, ?,?)
            """, (
                data["CompanyID"],
                data["Job_Name"],
                data["Salary"],
                data["Education_Qualification"],
                data["Skills"],
                data["Location"],
                data["Expierence"],
                data["jobposteddate"]
            ))
            conn.commit()
            return {"message": "Job created successfully"}, 201
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


@companies_ns.route("/Job/Update")
class UpdateCompaniesJob(Resource):
    @companies_ns.expect(companies_update_job_model)
    def post(self):
        data = request.json
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM CompaniesJob WHERE Job_ID = ?", (data["Job_ID"],))
            if cursor.fetchone()[0] == 0:
                return {"message": f"Job_ID {data['Job_ID']} not found"}, 404

            cursor.execute("""
                UPDATE CompaniesJob
                SET CompanyID = ?, Job_Name = ?, Salary = ?, Education_Qualification = ?, Skills = ?, Location = ?, Expierence = ?,Job_posted_date = ?
                WHERE Job_ID = ?
            """, (
                data["CompanyID"],
                data["Job_Name"],
                data["Salary"],
                data["Education_Qualification"],
                data["Skills"],
                data["Location"],
                data["Expierence"],
                data["jobposteddate"],
                data["Job_ID"],
            ))
            conn.commit()
            return {"message": "Job updated successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


@companies_ns.route("/Job/Delete")
class DeleteCompaniesJob(Resource):
    @companies_ns.expect(companies_delete_job_model)
    def post(self):
        data = request.json
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM CompaniesJob WHERE Job_ID = ?", (data["Job_ID"],))
            if cursor.fetchone()[0] == 0:
                return {"message": f"Job_ID {data['Job_ID']} not found"}, 404

            cursor.execute("DELETE FROM CompaniesJob WHERE Job_ID = ?", (data["Job_ID"],))
            conn.commit()
            return {"message": "Job deleted successfully"}, 200
        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


@companies_ns.route("/Job/Get")
class GetCompaniesJob(Resource):
    @companies_ns.expect(companies_get_job_model)
    def post(self):
        data = request.json
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM CompaniesJob WHERE Job_ID = ?", (data["Job_ID"],))
            row = cursor.fetchone()
            if not row:
                return {"message": f"Job_ID {data['Job_ID']} not found"}, 404
            columns = [col[0] for col in cursor.description]
            return {"data": dict(zip(columns, row))}, 200
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()


@companies_ns.route("/Job/GetAll")
class GetAllCompaniesJobs(Resource):
    def get(self):
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500
        try:
            cursor = conn.cursor()
            cursor.execute("""SELECT 
                            cj.Job_ID,
                            cj.CompanyID,
                            cj.Job_Name,
                            cj.Salary,
                            cj.Education_Qualification,
                            cj.Skills,
                            cj.Location,
                            cj.Expierence,
                            cj.Job_posted_date,
                            c.CompanyName
                        FROM 
                            CompaniesJob cj
                        JOIN 
                            Companies c ON cj.CompanyID = c.CompanyID """)
            rows = cursor.fetchall()
            if not rows:
                return {"message": "No jobs found."}, 404
            columns = [col[0] for col in cursor.description]
            return {"data": [dict(zip(columns, row)) for row in rows]}, 200
        except Exception as e:
            return {"message": str(e)}, 500
        finally:
            cursor.close()
            conn.close()

@apply_ns.route('/apply')
class JobApplicationCreate(Resource):
    @apply_ns.expect(application_parser)
    def post(self):
        form = request.form
        resume = request.files.get('Resume')
        print("Form Data:", form)
        print("Files:", request.files)

        if not resume:
            return {"message": "Resume file is required."}, 400

        # Extract form data
        user_id = request.values.get('UserID')
        job_id = request.values.get('JobID')
        company_id = request.values.get('CompanyID')
        salary = request.values.get('SalaryExpectations')
        skills = request.values.get('Skills')
        location = request.values.get('Location')
        education = request.values.get('EducationQualification')
        app_date = datetime.now().strftime('%Y-%m-%d')

        # Save the resume file
        resume_filename = f"user_{user_id}_job_{job_id}_{resume.filename}"
        resume_path = os.path.join(UPLOAD_FOLDER, resume_filename)
        resume.save(resume_path)

        # Insert into the database
        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO JobApplications (
                    UserID, JobID, CompanyID, SalaryExpectations,
                    Skills, ResumePath, Location, EducationQualification, ApplicationDate
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id, job_id, company_id, salary, skills,
                resume_path, location, education, app_date
            ))
            conn.commit()
            return {"message": "Job application submitted successfully"}, 201

        except Exception as e:
            conn.rollback()
            return {"message": str(e)}, 500

        finally:
            cursor.close()
            conn.close()



@apply_ns.route('/GetUserAppliedJobs')
class GetUserAppliedJobs(Resource):
    @apply_ns.expect(get_user_appliedjobs_model, validate=True)
    def post(self):
        """Fetch jobs applied by a user"""
        data = request.json
        user_id = data.get("userID") 
        # user_id = request.args.get('userID')
        print(user_id)
        if not user_id:
            return {"message": "userID is required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT ja.ApplicationID, cj.Job_Name, cj.Salary, cj.Location, ja.ApplicationDate, c.CompanyName
                FROM JobApplications ja
                INNER JOIN CompaniesJob cj ON ja.JobID = cj.Job_ID
                INNER JOIN Companies c ON ja.CompanyID = c.CompanyID
                WHERE ja.UserID = ?
            """, (user_id,))
            columns = [column[0] for column in cursor.description]
            result = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return {"data": result}, 200

        except Exception as e:
            return {"message": str(e)}, 500

        finally:
            cursor.close()
            conn.close()


@apply_ns.route('/GetCompanyAppliedJobs')
class GetCompanyAppliedJobs(Resource):
    @apply_ns.expect(get_company_appliedjobs_model)
    def post(self):
        """Fetch users who applied to this company's jobs"""
        data = request.json
        company_id = data.get("CompanyID")
        # company_id = request.args.get('companyID')
        if not company_id:
            return {"message": "companyID is required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    ja.ApplicationID, up.firstname, up.lastname, up.email,
                    cj.Job_Name, ja.SalaryExpectations, ja.ApplicationDate
                FROM JobApplications ja
                INNER JOIN UserProfiles up ON ja.UserID = up.userID
                INNER JOIN CompaniesJob cj ON ja.JobID = cj.Job_ID
                WHERE ja.CompanyID = ?
            """, (company_id,))
            columns = [column[0] for column in cursor.description]
            result = [dict(zip(columns, row)) for row in cursor.fetchall()]
            return {"data": result}, 200

        except Exception as e:
            return {"message": str(e)}, 500

        finally:
            cursor.close()
            conn.close()


# @user_ns.route("/GetUserNotification")
# class GetUserNotification(Resource):
#     @user_ns.expect(get_user_notifymodel)  # Validate input model
#     def post(self):
#         """Fetch all notifications for a user by userID"""
#         data = request.get_json()
#         user_id = data.get("userID")

#         if not user_id or user_id.strip() == "":
#             return {"message": "userID is required"}, 400

#         conn = get_db_connection()
#         if not conn:
#             return {"message": "Database connection failed"}, 500

#         cursor = conn.cursor()
#         try:
#             # Query to fetch notifications for the given userID
#             cursor.execute("""
#                 SELECT userID, notificationText, created_at 
#                 FROM Notifications 
#                 WHERE userID = ? 
#                 ORDER BY created_at DESC
#             """, (user_id,))
#             notifications = cursor.fetchall()

#             if not notifications:
#                 return {"message": f"No notifications found for userID {user_id}"}, 404

#             # Format response data
#             notification_list = []
#             for row in notifications:
#                 notification_list.append({
#                     "userID": row[0],
#                     "notificationText": row[1],
#                     "created_at": row[2].strftime("%Y-%m-%d %H:%M:%S")
#                 })

#             return {
#                 "message": "Notifications retrieved successfully",
#                 "data": notification_list
#             }, 200

#         except Exception as e:
#             return {"message": f"An error occurred: {str(e)}"}, 500

#         finally:
#             cursor.close()
#             conn.close()



@user_ns.route("/GetUserNotification")
class GetUserNotification(Resource):
    @user_ns.expect(get_user_notifymodel)
    def post(self):
        """Fetch user notifications (POST method)"""
        data = request.get_json()
        user_id = data.get("userID")

        return self._fetch_notifications(user_id)

    # def get(self):
    #     """Fetch user notifications (GET method using query params)"""
    #     user_id = request.args.get("userID")
    #     return self._fetch_notifications(user_id)

    def _fetch_notifications(self, user_id):
        if not user_id or user_id.strip() == "":
            return {"message": "userID is required"}, 400

        conn = get_db_connection()
        if not conn:
            return {"message": "Database connection failed"}, 500

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT userID, notificationText, created_at 
                FROM Notifications 
                WHERE userID = ? 
                ORDER BY created_at DESC
            """, (user_id,))
            rows = cursor.fetchall()

            if not rows:
                return {"message": f"No notifications found for userID {user_id}"}, 404

            notifications = []
            for row in rows:
                notifications.append({
                    "userID": row[0],
                    "notificationText": row[1],
                    "created_at": row[2].strftime("%Y-%m-%d %H:%M:%S")
                })

            return {"message": "Notifications retrieved successfully", "data": notifications}, 200

        except Exception as e:
            return {"message": f"An error occurred: {str(e)}"}, 500

        finally:
            cursor.close()
            conn.close()


def send_email(to_email, employee_name, job_title, matched_skills):
    try:
        subject = "Job Matching Notification"
        body = f"""
        Dear {employee_name},

        We are pleased to inform you that you have a job match based on your skills.

        🏢 Job Title: {job_title}
        ✅ Matching Skills: {matched_skills}

        Please check your email for further details.

        Regards,  
        HR Team
        """

        msg = MIMEMultipart()
        msg["From"] = SENDER_EMAIL
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, to_email, msg.as_string())
        server.quit()

        print(f"✅ Email sent successfully to {to_email}")
    except Exception as e:
        print(f"❌ Error sending email to {to_email}: {e}")

# Function to match employees to jobs based on Skills and Education
def match_employees_to_jobs():
    job_df, employee_df = fetch_data()
    
    if job_df is None or employee_df is None:
        print("Error fetching data, skipping matching process.")
        return

    matched_skills = []

    # Compare Skills
    for _, job in job_df.iterrows():
        job_skills = set(str(job["Skills"]).replace(" ", "").split(","))  # Normalize skills

        for _, emp in employee_df.iterrows():
            emp_skills = set(str(emp["Skills"]).replace(" ", "").split(","))  # Normalize skills
            
            # Find intersection (matching skills)
            common_skills = job_skills & emp_skills  # Set intersection
            match_count = len(common_skills)

            # If at least one skill matches, store in DataFrame
            if match_count > 0:
                matched_skills.append({
                    "Employee Name": emp["FirstName"],
                    "Employee Gmail": emp["Gmail"],
                    "CompanyID": job["CompanyID"],
                    "DeptID": job["DeptID"],
                    "Job_Title": job["Job_Title"],
                    "Matching Skills Count": match_count,  # New column
                    "Matching Skills": ", ".join(common_skills)  # Save matched skills
                })

                # Send email notification to employee
                send_email(emp["Gmail"], emp["FirstName"], job["Job_Title"], ", ".join(common_skills))

    # Convert results to DataFrame
    matched_skills_df = pd.DataFrame(matched_skills)

    # Print results
    print("\n🔹 Matched Employees Based on Skills:")
    print(matched_skills_df)

# Schedule the job at 12:00 AM daily
# scheduler = BackgroundScheduler()
# scheduler.add_job(match_employees_to_jobs, "cron", hour=0, minute=0)
# scheduler.start()

# print("✅ Scheduler started.")

# Keep script running
# try:
#     while True:
#         pass
# except (KeyboardInterrupt, SystemExit):
#     scheduler.shutdown()

# Add namespace to API
api.add_namespace(company_ns, path="/api/companies")
api.add_namespace(organization_ns, path="/api/organizations")
api.add_namespace(department_ns, path="/api/departments")
api.add_namespace(employee_ns, path="/api/employee")
api.add_namespace(company_job_ns, path="/api/employee")
api.add_namespace(companies_ns, path="/api/companies")
api.add_namespace(user_ns, path="/api/users")
api.add_namespace(login_ns, path="/api/users")



if __name__ == "__main__":
    app.run(debug=True)
    # try:
    #     app.run(debug=True)
    # except (KeyboardInterrupt, SystemExit):
    #     scheduler.shutdown()