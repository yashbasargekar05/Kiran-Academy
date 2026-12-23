from datetime import date
import math
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from flask_wtf.csrf import CSRFProtect
from mysql.connector import connect, Error
from werkzeug.security import check_password_hash
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
csrf = CSRFProtect(app)

# Only these tables and fields are exposed to the UI. Never take table/column
# names directly from a request.
MODULES = {
    "candidates": {
        "title": "Candidates", "table": "candidates", "pk": "candidate_id",
        "roles": ["ADMIN", "RECRUITER", "PLACEMENT_OFFICER"],
        "columns": ["candidate_code", "full_name", "email", "mobile", "qualification",
                    "college", "university", "passing_year", "percentage", "cgpa",
                    "backlog_count", "primary_technology", "current_location",
                    "preferred_location", "profile_status", "placement_status"],
        "labels": {"candidate_code":"Candidate Code","full_name":"Student Name","passing_year":"Passing Year",
                   "backlog_count":"Backlogs","primary_technology":"Primary Technology",
                   "current_location":"Current Location","preferred_location":"Preferred Location",
                   "profile_status":"Profile Status","placement_status":"Placement Status"},
        "required": ["candidate_code","full_name","email","mobile","qualification","passing_year"],
        "types": {"date_of_birth":"date","passing_year":"number","percentage":"number","cgpa":"number","backlog_count":"number"},
        "defaults": {"profile_status":"ACTIVE","placement_status":"NOT_PLACED","backlog_count":"0"},
    },
    "companies": {
        "title": "Companies", "table": "companies", "pk": "company_id",
        "roles": ["ADMIN", "RECRUITER", "PLACEMENT_OFFICER"],
        "columns": ["company_code","company_name","industry","website","location","company_type","hr_name","hr_email","hr_mobile","status"],
        "labels": {"company_code":"Company Code","company_name":"Employer Name","hr_name":"HR Name","hr_email":"HR Email","hr_mobile":"HR Mobile"},
        "required": ["company_code","company_name"], "types": {},
        "defaults": {"status":"ACTIVE"},
    },
    "jobs": {
        "title": "Job Openings", "table": "jobs", "pk": "job_id",
        "roles": ["ADMIN", "RECRUITER"],
        "columns": ["job_code","company_id","job_title","employment_type","location","openings",
                    "min_package_lpa","max_package_lpa","min_percentage","min_passing_year",
                    "max_passing_year","max_backlogs","experience_min_years","qualification_rule",
                    "posted_date","application_deadline","status","created_by"],
        "labels": {"job_code":"Job Code","company_id":"Company ID","job_title":"Position Title",
                   "min_package_lpa":"Min Package (LPA)","max_package_lpa":"Max Package (LPA)",
                   "min_percentage":"Minimum Percentage","min_passing_year":"Min Passing Year",
                   "max_passing_year":"Max Passing Year","max_backlogs":"Maximum Backlogs",
                   "experience_min_years":"Minimum Experience (Years)","posted_date":"Posted Date",
                   "application_deadline":"Application Deadline","created_by":"Created By"},
        "required": ["job_code","company_id","job_title","location","openings","posted_date","application_deadline"],
        "types": {"company_id":"number","openings":"number","min_package_lpa":"number","max_package_lpa":"number",
                  "min_percentage":"number","min_passing_year":"number","max_passing_year":"number",
                  "max_backlogs":"number","experience_min_years":"number","posted_date":"date","application_deadline":"date"},
        "defaults": {"employment_type":"FULL_TIME","max_backlogs":"0","experience_min_years":"0","status":"OPEN"},
    },
    "applications": {
        "title": "Applications", "table": "applications", "pk": "application_id",
        "roles": ["ADMIN", "RECRUITER", "PLACEMENT_OFFICER"],
        "columns": ["application_code","candidate_id","job_id","eligibility_status","eligibility_reason",
                    "application_status","source","assigned_recruiter_id"],
        "labels": {"application_code":"Application Code","candidate_id":"Student ID","job_id":"Job Opening ID",
                   "eligibility_status":"Eligibility","eligibility_reason":"Eligibility Reason",
                   "application_status":"Application Status","assigned_recruiter_id":"Assigned Recruiter ID"},
        "required": ["application_code","candidate_id","job_id"],
        "types": {"candidate_id":"number","job_id":"number","assigned_recruiter_id":"number"},
        "defaults": {"eligibility_status":"PENDING","application_status":"APPLIED"},
    },
    "interviews": {
        "title": "Interview Rounds", "table": "interview_rounds", "pk": "interview_id",
        "roles": ["ADMIN", "RECRUITER", "PLACEMENT_OFFICER"],
        "columns": ["application_id","round_number","round_type","scheduled_date","scheduled_time",
                    "mode","interviewer_name","meeting_or_location","status"],
        "labels": {"application_id":"Application ID","round_number":"Round Number","round_type":"Interview Stage",
                   "scheduled_date":"Scheduled Date","scheduled_time":"Scheduled Time",
                   "meeting_or_location":"Meeting Link / Location"},
        "required": ["application_id","round_number","round_type","scheduled_date","mode"],
        "types": {"application_id":"number","round_number":"number","scheduled_date":"date","scheduled_time":"time"},
        "defaults": {"mode":"ONLINE","status":"SCHEDULED"},
    },
    "offers": {
        "title": "Offers", "table": "offers", "pk": "offer_id",
        "roles": ["ADMIN", "PLACEMENT_OFFICER"],
        "columns": ["offer_code","application_id","designation","offered_package_lpa","offer_date",
                    "expected_joining_date","offer_status","remarks"],
        "labels": {"offer_code":"Offer Code","application_id":"Application ID","designation":"Designation",
                   "offered_package_lpa":"Package (LPA)","offer_date":"Offer Date",
                   "expected_joining_date":"Expected Joining Date","offer_status":"Offer Status"},
        "required": ["offer_code","application_id","designation","offered_package_lpa","offer_date"],
        "types": {"application_id":"number","offered_package_lpa":"number","offer_date":"date","expected_joining_date":"date"},
        "defaults": {"offer_status":"OFFERED"},
    },
    "placements": {
        "title": "Placements", "table": "placements", "pk": "placement_id",
        "roles": ["ADMIN", "PLACEMENT_OFFICER"],
        "columns": ["candidate_id","company_id","job_id","offer_id","designation","final_package_lpa",
                    "expected_joining_date","actual_joining_date","joining_status","placement_status"],
        "labels": {"candidate_id":"Candidate ID","company_id":"Company ID","job_id":"Job ID","offer_id":"Offer ID",
                   "final_package_lpa":"Final Package (LPA)","expected_joining_date":"Expected Joining Date",
                   "actual_joining_date":"Actual Joining Date","joining_status":"Joining Status",
                   "placement_status":"Placement Status"},
        "required": ["candidate_id","company_id","job_id","offer_id","designation","final_package_lpa"],
        "types": {"candidate_id":"number","company_id":"number","job_id":"number","offer_id":"number",
                  "final_package_lpa":"number","expected_joining_date":"date","actual_joining_date":"date"},
        "defaults": {"joining_status":"PENDING","placement_status":"ACTIVE"},
    },
}

def db_connection():
    return connect(**app.config["DB_CONFIG"])

def query(sql, params=(), one=False):
    conn = db_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        result = cur.fetchone() if one else cur.fetchall()
        return result
    finally:
        cur.close()
        conn.close()

def execute(sql, params=()):
    conn = db_connection()
    cur = conn.cursor()
    try:
        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()

def log_activity(module, action, record_id=None, description=None):
    if session.get("user_id"):
        try:
            execute("""INSERT INTO activity_logs
                (user_id,module_name,action_name,record_id,description)
                VALUES (%s,%s,%s,%s,%s)""",
                (session["user_id"], module.upper(), action.upper(),
                 str(record_id) if record_id is not None else None, description))
        except Error:
            pass

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

def roles_required(*allowed):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("user_id"):
                return redirect(url_for("login"))
            if session.get("role_code") not in allowed:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator

@app.context_processor
def inject_globals():
    return {"current_user": session.get("full_name"), "current_role": session.get("role_code")}

@app.route("/")
def index():
    return redirect(url_for("dashboard") if session.get("user_id") else url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        try:
            user = query("""SELECT u.user_id,u.username,u.password_hash,u.full_name,
                                   u.status,r.role_code
                            FROM users u JOIN roles r ON r.role_id=u.role_id
                            WHERE u.username=%s LIMIT 1""", (username,), one=True)
            if user and user["status"] == "ACTIVE" and check_password_hash(user["password_hash"], password):
                session.clear()
                session.update(user_id=user["user_id"], username=user["username"],
                               full_name=user["full_name"], role_code=user["role_code"])
                execute("UPDATE users SET last_login_at=NOW() WHERE user_id=%s", (user["user_id"],))
                log_activity("USER", "LOGIN", user["user_id"], "User logged in")
                return redirect(url_for("dashboard"))
            flash("Invalid username or password, or account is inactive.", "danger")
        except Error as exc:
            flash(f"Database connection failed: {exc}. Check that MySQL is running and .env is configured.", "danger")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    log_activity("USER", "LOGOUT", session.get("user_id"), "User logged out")
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    counts = {}
    for table, label in [("candidates","Candidates"),("companies","Companies"),("jobs","Jobs"),
                         ("applications","Applications"),("interview_rounds","Interviews"),
                         ("offers","Offers"),("placements","Placements")]:
        counts[label] = query(f"SELECT COUNT(*) AS n FROM {table}", one=True)["n"]
    recent = query("""SELECT log_id,module_name,action_name,description,logged_at
                      FROM activity_logs ORDER BY logged_at DESC LIMIT 8""")
    status_rows = query("""SELECT application_status,COUNT(*) AS total
                           FROM applications GROUP BY application_status ORDER BY total DESC""")
    return render_template("dashboard.html", counts=counts, recent=recent, status_rows=status_rows)

@app.route("/<module>")
@login_required
def module_list(module):
    cfg = MODULES.get(module)
    if not cfg: abort(404)
    if session.get("role_code") not in cfg["roles"]: abort(403)
    rows = query(f"SELECT * FROM {cfg['table']} ORDER BY {cfg['pk']} DESC LIMIT 300")
    return render_template("module_list.html", module=module, cfg=cfg, rows=rows)

@app.route("/<module>/new", methods=["GET", "POST"])
@login_required
def module_new(module):
    cfg = MODULES.get(module)
    if not cfg: abort(404)
    if session.get("role_code") not in cfg["roles"]: abort(403)
    if request.method == "POST":
        data = collect_form_data(cfg)
        missing = [x for x in cfg["required"] if not data.get(x)]
        if missing:
            flash("Please complete required fields: " + ", ".join(missing), "warning")
        else:
            if module == "candidates":
                percentage_error = validate_candidate_percentage(data)
                if percentage_error:
                    flash(percentage_error, "danger")
                    return render_template("module_form.html", module=module, cfg=cfg, row=None)
            if module == "jobs":
                data["created_by"] = session["user_id"]
            try:
                if module == "applications":
                    existing = query(
                        "SELECT application_id FROM applications WHERE candidate_id=%s AND job_id=%s LIMIT 1",
                        (data["candidate_id"], data["job_id"]), one=True
                    )
                    if existing:
                        flash("This candidate has already applied for this job.", "warning")
                        return render_template("module_form.html", module=module, cfg=cfg, row=None)
                cols = list(data.keys())
                sql = f"INSERT INTO {cfg['table']} ({','.join(cols)}) VALUES ({','.join(['%s']*len(cols))})"
                new_id = execute(sql, tuple(data[c] for c in cols))
                log_activity(module, "CREATE", new_id, f"Created {cfg['title']} record")
                flash(f"{cfg['title']} record created successfully.", "success")
                return redirect(url_for("module_list", module=module))
            except Error as exc:
                flash(f"Could not save record: {exc}", "danger")
    return render_template("module_form.html", module=module, cfg=cfg, row=None)

@app.route("/<module>/<int:record_id>/edit", methods=["GET", "POST"])
@login_required
def module_edit(module, record_id):
    cfg = MODULES.get(module)
    if not cfg: abort(404)
    if session.get("role_code") not in cfg["roles"]: abort(403)
    row = query(f"SELECT * FROM {cfg['table']} WHERE {cfg['pk']}=%s", (record_id,), one=True)
    if not row: abort(404)
    if request.method == "POST":
        data = collect_form_data(cfg)
        missing = [x for x in cfg["required"] if not data.get(x)]
        percentage_error = validate_candidate_percentage(data) if module == "candidates" else None
        if missing:
            flash("Please complete required fields: " + ", ".join(missing), "warning")
        elif percentage_error:
            flash(percentage_error, "danger")
        else:
            try:
                assignments = ",".join(f"{col}=%s" for col in data)
                execute(f"UPDATE {cfg['table']} SET {assignments} WHERE {cfg['pk']}=%s",
                        tuple(data.values()) + (record_id,))
                log_activity(module, "UPDATE", record_id, f"Updated {cfg['title']} record")
                flash("Record updated successfully.", "success")
                return redirect(url_for("module_list", module=module))
            except Error as exc:
                flash(f"Could not update record: {exc}", "danger")
    return render_template("module_form.html", module=module, cfg=cfg, row=row)

@app.route("/<module>/<int:record_id>/delete", methods=["POST"])
@login_required
def module_delete(module, record_id):
    cfg = MODULES.get(module)
    if not cfg: abort(404)
    if session.get("role_code") not in cfg["roles"]: abort(403)
    try:
        execute(f"DELETE FROM {cfg['table']} WHERE {cfg['pk']}=%s", (record_id,))
        log_activity(module, "DELETE", record_id, f"Deleted {cfg['title']} record")
        flash("Record deleted.", "success")
    except Error as exc:
        flash(f"Cannot delete this record because it may be linked to other records: {exc}", "danger")
    return redirect(url_for("module_list", module=module))

def collect_form_data(cfg):
    data = {}
    for col in cfg["columns"]:
        if col == "created_by":
            continue
        value = request.form.get(col, "").strip()
        if value == "":
            data[col] = None
        else:
            data[col] = value
    return data

def validate_candidate_percentage(data):
    """Return a clear validation message when a candidate percentage is invalid."""
    value = data.get("percentage")
    if value in (None, ""):
        return None
    try:
        percentage = float(value)
    except (TypeError, ValueError):
        return "Percentage must be a number between 0 and 100."
    if not math.isfinite(percentage) or not 0 <= percentage <= 100:
        return "Percentage must be between 0 and 100."
    return None

@app.route("/applications/<int:application_id>/check-eligibility", methods=["POST"])
@login_required
@roles_required("ADMIN", "RECRUITER", "PLACEMENT_OFFICER")
def check_eligibility(application_id):
    row = query("""SELECT a.application_id,c.profile_status,c.percentage,c.passing_year,c.backlog_count,
                          j.status AS job_status,j.application_deadline,j.min_percentage,
                          j.min_passing_year,j.max_passing_year,j.max_backlogs
                   FROM applications a JOIN candidates c ON c.candidate_id=a.candidate_id
                   JOIN jobs j ON j.job_id=a.job_id WHERE a.application_id=%s""",
                (application_id,), one=True)
    if not row: abort(404)
    reasons = []

    # Follow the original Java EligibilityService rules and apply them server-side.
    if (row.get("profile_status") or "").upper() != "ACTIVE":
        reasons.append("Candidate profile is not ACTIVE")
    if (row.get("job_status") or "").upper() != "OPEN":
        reasons.append("Job is not OPEN")

    deadline = row.get("application_deadline")
    if isinstance(deadline, str):
        deadline = date.fromisoformat(deadline)
    if deadline and date.today() > deadline:
        reasons.append("Application deadline has passed")

    if row["min_percentage"] is not None and (
        row["percentage"] is None or float(row["percentage"]) < float(row["min_percentage"])
    ):
        reasons.append(f"Percentage below minimum ({row['min_percentage']}%)")
    if row["min_passing_year"] is not None and row["passing_year"] < row["min_passing_year"]:
        reasons.append("Passing year is earlier than allowed")
    if row["max_passing_year"] is not None and row["passing_year"] > row["max_passing_year"]:
        reasons.append("Passing year is later than allowed")
    if row["max_backlogs"] is not None and row["backlog_count"] > row["max_backlogs"]:
        reasons.append("Backlog count exceeds allowed limit")

    status = "NOT_ELIGIBLE" if reasons else "ELIGIBLE"
    reason = "; ".join(reasons) if reasons else "Candidate meets all configured eligibility criteria."
    execute("UPDATE applications SET eligibility_status=%s,eligibility_reason=%s WHERE application_id=%s",
            (status, reason, application_id))
    log_activity("APPLICATION", "ELIGIBILITY_CHECK", application_id, reason)
    flash(f"Eligibility checked: {status}. {reason}", "info" if reasons else "success")
    return redirect(url_for("module_list", module="applications"))

@app.route("/reports")
@login_required
@roles_required("ADMIN", "PLACEMENT_OFFICER")
def reports():
    company = query("""SELECT c.company_name,COUNT(p.placement_id) AS placed_count,
                              ROUND(AVG(p.final_package_lpa),2) AS avg_package
                       FROM placements p JOIN companies c ON c.company_id=p.company_id
                       WHERE p.joining_status='JOINED'
                       GROUP BY c.company_id,c.company_name ORDER BY placed_count DESC""")
    apps = query("SELECT application_status,COUNT(*) AS total FROM applications GROUP BY application_status")
    return render_template("reports.html", company=company, apps=apps)

@app.errorhandler(403)
def forbidden(_):
    return render_template("error.html", code=403, message="You do not have permission to access this page."), 403

@app.errorhandler(404)
def not_found(_):
    return render_template("error.html", code=404, message="The requested page or record was not found."), 404

if __name__ == "__main__":
    app.run(debug=True)
