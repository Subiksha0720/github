import pyodbc
import pandas as pd
from datetime import datetime
import schedule
import time

# Database Configuration
DB_CONFIG = {
    "server": "localhost",
    "database": "SUBIKSHA",
    "username": "sa",
    "password": "Python@2024"
}

# Establish DB connection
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
        print("[❌] Database Connection Error:", e)
        return None

# Fetch jobs and user profiles
def fetch_data():
    conn = get_db_connection()
    if conn is None:
        return None, None

    try:
        job_query = """
        SELECT 
            cj.Job_ID,
            cj.Job_Name,
            cj.Skills,
            cj.Job_posted_date,
            c.CompanyID,
            c.CompanyName
        FROM 
            CompaniesJob cj
        JOIN 
            Companies c ON cj.CompanyID = c.CompanyID;
        """
        
        user_query = "SELECT  userID,firstname, skills  FROM UserProfiles;"

        job_df = pd.read_sql(job_query, conn)
        user_df = pd.read_sql(user_query, conn)

        print("\n✅ Fetched Job Listings:")
        print(job_df)

        print("\n✅ Fetched User Profiles:")
        print(user_df)

        return job_df, user_df
    except Exception as e:
        print("[❌] Error fetching data:", e)
        return None, None
    finally:
        conn.close()

# Insert notification into DB
def insert_notification(user_id, message):
    conn = get_db_connection()
    if conn is None:
        return

    try:
        cursor = conn.cursor()
        insert_query = """
        INSERT INTO Notifications (userID, notificationText, created_at)
        VALUES (?, ?, ?)
        """
        cursor.execute(insert_query, (user_id, message, datetime.now()))
        conn.commit()
        print(f"[📩] Notification inserted for User ID {user_id}: {message}")
    except Exception as e:
        print(f"[❌] Error inserting notification for User ID {user_id}:", e)
    finally:
        conn.close()

# Match employees to jobs based on skills
def match_employees_to_jobs():
    print(f"\n🔄 Starting job match process at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    job_df, user_df = fetch_data()

    if job_df is None or user_df is None:
        print("[⚠️] Skipping job match due to data error.")
        return

    for _, job in job_df.iterrows():
        job_skills = set(str(job["Skills"]).replace(" ", "").lower().split(","))

        for _, user in user_df.iterrows():
            user_skills = set(str(user["skills"]).replace(" ", "").lower().split(","))
            common_skills = job_skills & user_skills

            if common_skills:
                message = (
                    f"You have a new job match for the role of '{job['Job_Name']}' at {job['CompanyName']} "
                    f"based on your skills: {', '.join(common_skills)}"
                )
                insert_notification(user["userID"], message)

                print(f"[✅] Match Found: {user['firstname']} ↔ {job['Job_Name']} at {job['CompanyName']} "
                    f"({', '.join(common_skills)})")


# Schedule to run daily at 12:00 PM
schedule.every().day.at("19:22").do(match_employees_to_jobs)

# Run the scheduler loop
if __name__ == "__main__":
    print("📅 Job Matcher Scheduler Started. Waiting for 12:00 PM daily...")
    while True:
        schedule.run_pending()
        time.sleep(30)
