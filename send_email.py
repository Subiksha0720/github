import pyodbc
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from apscheduler.schedulers.background import BackgroundScheduler

# Database Configuration
DB_CONFIG = {
    "server": "localhost",
    "database": "SUBIKSHA",
    "username": "sa",
    "password": "Python@2024"
}

# SMTP Email Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "jobproject394@gmail.com"  # Replace with your Gmail
SENDER_PASSWORD = "zyxp zopp bxsl ucbl"   # Replace with your Gmail App Password

# Function to connect to the database
def get_db_connection():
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

# Function to fetch job and user data
def fetch_data():
    conn = get_db_connection()
    if conn is None:
        return None, None

    try:
        job_query = """
            SELECT 
                cj.Job_Name, 
                cj.CompanyID, 
                cj.Education_Qualification, 
                cj.Skills,
                c.CompanyName,
                c.location AS CompanyLocation
            FROM CompaniesJob cj
            JOIN Companies c ON cj.CompanyID = c.CompanyID
        """
        
        user_query = """
            SELECT 
                firstname, 
                email, 
                education, 
                skills 
            FROM UserProfiles
        """

        job_df = pd.read_sql(job_query, conn)
        user_df = pd.read_sql(user_query, conn)

        return job_df, user_df
    except Exception as e:
        print("Error fetching data:", e)
        return None, None
    finally:
        conn.close()

# Function to send email notifications
def send_email(to_email, employee_name, job_title, matched_skills, company_name, company_location):
    try:
        subject = "Job Matching Notification"
        body = f"""
        Dear {employee_name},

        We are pleased to inform you that you have a job match based on your skills.

        🏢 Job Title: {job_title}
        🏙️ Company: {company_name}
        📍 Location: {company_location}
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

# Function to match users to jobs
def match_employees_to_jobs():
    job_df, user_df = fetch_data()
    print(job_df)
    print("JOB QUERY RESULT:")
    print(user_df)
    print("USER QUERY RESULT:")
    
    if job_df is None or user_df is None:
        print("Error fetching data, skipping matching process.")
        return

    matched_skills = []

    for _, job in job_df.iterrows():
        job_skills = set(str(job["Skills"]).replace(" ", "").split(","))

        for _, user in user_df.iterrows():
            user_skills = set(str(user["skills"]).replace(" ", "").split(","))
            common_skills = job_skills & user_skills
            match_count = len(common_skills)

            if match_count > 0:
                matched_skills.append({
                    "Employee Name": user["firstname"],
                    "Employee Gmail": user["email"],
                    "Job_Title": job["Job_Name"],
                    "Company Name": job["CompanyName"],
                    "Company Location": job["CompanyLocation"],
                    "Matching Skills Count": match_count,
                    "Matching Skills": ", ".join(common_skills)
                })

                send_email(
                    user["email"],
                    user["firstname"],
                    job["Job_Name"],
                    ", ".join(common_skills),
                    job["CompanyName"],
                    job["CompanyLocation"]
                )

    matched_skills_df = pd.DataFrame(matched_skills)
    print("\n🔹 Matched Employees Based on Skills:")
    print(matched_skills_df)

# Schedule the job to run daily at 12:00 AM (server time)
scheduler = BackgroundScheduler()
scheduler.add_job(match_employees_to_jobs, "cron", hour=14, minute=59)
scheduler.start()

print("✅ Scheduler started. The job will run daily at 12:00 AM.")

# Keep the script running
try:
    while True:
        pass
except (KeyboardInterrupt, SystemExit):
    scheduler.shutdown()
    