# Recruitment & Placement Management System (RPMS)

A Python Flask + MySQL web application for managing campus recruitment and placement operations. The database structure is based on the supplied RPMS MySQL 8.x schema.

## Features

- Role-based login: Administrator, Recruiter and Placement Officer
- Dashboard with candidate, company, job, application, interview, offer and placement counts
- Candidate, company and job CRUD
- Application tracking and academic eligibility checks
- Interview round management
- Offer and placement records
- Company-wise placement and application-status reports
- Activity logging
- Password hashing and CSRF protection
- Server-side candidate percentage validation (0–100)\n- Duplicate application prevention for the same candidate and job\n- Eligibility checks for active candidate profiles, open jobs, application deadlines and academic criteria

## Technology

- Python 3.11+
- Flask
- MySQL 8.x
- mysql-connector-python
- Bootstrap 5

## 1. Prerequisites

Install Python 3.11 or newer, MySQL Server 8.x, and Git. Ensure the MySQL server service is running before starting the application.

## 2. Create the database

Open MySQL Workbench or the MySQL command line and run these files in order:

1. `database/rpms_schema.sql`
2. `database/rpms_sample_data.sql`

The schema script drops and recreates the `rpms_db` database. Do not run it on a database that contains data you need to keep.

The sample data file contains demonstration records. Demo accounts have working Werkzeug password hashes in this project package.

## 3. Configure environment

Create a copy of `.env.example` named `.env` in the project root. Set your local MySQL username and password. Do not commit `.env` to GitHub.

Example:

```env
SECRET_KEY=replace-with-a-long-random-secret
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=rpms_db
```

## 4. Install dependencies (Windows)

Open a terminal in the project folder:

```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
```

## 5. Run the application

```powershell
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## 6. Candidate percentage validation

Candidate percentage is checked on the server before the candidate `INSERT` is executed. Values must be numeric and between 0 and 100, inclusive. Invalid values display a validation message and are not saved. Candidate edits use the same validation rule before the database `UPDATE`.

## 7. Run automated validation tests

The project includes unit tests for the percentage validation helper. From the Placement System project directory, activate the virtual environment and run:

```powershell
python -m unittest discover -s tests -v
```

The test suite covers 120 (rejected before the candidate INSERT is called), 75 (accepted and passed to the INSERT), the 0 and 100 boundaries, non-numeric input, non-finite values and blank optional values. It also checks duplicate candidate/job application submissions and the eligibility decision for inactive candidates, closed jobs, expired deadlines and valid candidates. Route tests use mocked database reads/writes, so they verify the Flask request path without requiring a running MySQL server. GitHub Actions also runs this suite on pushes and pull requests that change the RPMS project. Record the actual test output and the GitHub Actions run result in your project report after the workflow completes.

## Demo login accounts

| Role | Username | Password |
|---|---|---|
| Administrator | `admin` | `Admin@123` |
| Recruiter | `amit.recruiter` | `Recruiter@123` |
| Recruiter | `sneha.recruiter` | `Recruiter@123` |
| Placement Officer | `neha.placement` | `Placement@123` |
| Placement Officer | `rahul.placement` | `Placement@123` |

Change demo passwords before using this application beyond local evaluation.

## MySQL connection troubleshooting

If you see `Can't connect to MySQL server on 'localhost:3306'` / error 10061, MySQL Server is not accepting connections. Start the MySQL80 service from Windows Services (the service name may differ), confirm the port in MySQL Workbench, and check the `.env` settings. This is different from an incorrect password.

## GitHub upload

1. Extract the ZIP.
2. Open the extracted `RPMS_Python_Flask` folder in VS Code.
3. Review `.gitignore` and confirm `.env` is not included.
4. Initialize Git and push:

```bash
git init
git add .
git commit -m "Initial commit: RPMS Flask and MySQL project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the remote URL with your own GitHub repository URL.

## Important notes

- This is a Python/Flask implementation of the functionality represented by the supplied database schema. It is not a verified line-by-line conversion of the original Java application because Java source code was not provided.
- The UI exposes the core workflow tables. Supporting tables such as `skills`, `candidate_skills`, `job_skills`, `application_history` and `interview_feedback` remain present in the database for future screens and extensions.
- For production deployment, add stronger operational controls, secure secret management, HTTPS, backups and audit review.
