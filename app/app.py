from fastapi import (
    FastAPI,
    HTTPException,
    Depends,
    Request,
    Form,
    status
)

from fastapi.staticfiles import StaticFiles
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from jinja2 import Environment, FileSystemLoader, select_autoescape, pass_context

from uuid import uuid4
from datetime import datetime

from app.schemas import (
    UserAuth,
    UserOut,
    TokenSchema,
    JobCreate,
    JobApplication
)

from app.database import (
    users_db,
    jobs_db,
    applications_db
)

from app.utils import (
    get_hashed_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    calculate_score
)

from app.deps import get_current_user

app = FastAPI(title="Resume Screening Job Portal")

jinja_env = Environment(
    loader=FileSystemLoader("templates"),
    autoescape=select_autoescape(["html", "xml"]),
    cache_size=0,
)

@pass_context
def url_for(context, name, **path_params):
    request = context.get('request')
    if request is None:
        raise RuntimeError('url_for requires request in template context')
    return request.url_for(name, **path_params)

jinja_env.globals['url_for'] = url_for

app.mount("/static", StaticFiles(directory="app/static"), name="static")

# ============== PAGE ROUTES ==============

def render_template(template_name: str, context: dict):
    template = jinja_env.get_template(template_name)
    return HTMLResponse(template.render(**context))


@app.get("/")
async def home(request: Request):
    return render_template("index.html", {"request": request})


@app.get("/signup-page")
async def signup_page(request: Request):
    return render_template("signup.html", {"request": request})


@app.get("/login-page")
async def login_page(request: Request):
    return render_template("login.html", {"request": request})


@app.get("/dashboard")
async def dashboard_page(request: Request, current_user: dict = Depends(get_current_user)):
    return render_template(
        "dashboard.html",
        {
            "request": request,
            "user": current_user
        }
    )


@app.get("/create-job")
async def create_job_page(request: Request, current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "recruiter":
        raise HTTPException(status_code=403, detail="Only recruiters can create jobs")
    return render_template("create_job.html", {"request": request})


@app.get("/jobs-page")
async def jobs_page(request: Request):
    return render_template(
        "jobs.html",
        {
            "request": request,
            "jobs": list(jobs_db.values())
        }
    )


@app.get("/apply-page")
async def apply_page(request: Request, current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can apply")
    return render_template("apply.html", {"request": request})


@app.get("/result-page")
async def result_page(request: Request, current_user: dict = Depends(get_current_user)):
    return render_template("result.html", {"request": request})


# ============== AUTHENTICATION API ENDPOINTS ==============

@app.post("/api/auth/signup")
async def signup(user_data: UserAuth):
    if user_data.email in users_db:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user_id = str(uuid4())
    hashed_password = get_hashed_password(user_data.password)
    
    users_db[user_data.email] = {
        "id": user_id,
        "username": user_data.username,
        "email": user_data.email,
        "password": hashed_password,
        "role": user_data.role,
        "created_at": datetime.utcnow().isoformat()
    }
    
    return {
        "message": "User created successfully",
        "user": {
            "id": user_id,
            "username": user_data.username,
            "email": user_data.email,
            "role": user_data.role
        }
    }


@app.post("/api/auth/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = users_db.get(form_data.username)
    
    if not user or not verify_password(form_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(form_data.username)
    refresh_token = create_refresh_token(form_data.username)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "role": user["role"]
        }
    }


@app.post("/api/auth/refresh")
async def refresh_token(token: str):
    # This is a simplified version, in production use proper token refresh logic
    new_access_token = create_access_token(token)
    return {"access_token": new_access_token, "token_type": "bearer"}


@app.post("/api/auth/logout")
async def logout():
    return {"message": "Logged out successfully"}


# ============== JOB API ENDPOINTS ==============

@app.post("/api/jobs")
async def create_job(job_data: JobCreate, current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "recruiter":
        raise HTTPException(status_code=403, detail="Only recruiters can create jobs")
    
    job_id = str(uuid4())
    jobs_db[job_id] = {
        "id": job_id,
        "title": job_data.title,
        "description": job_data.description,
        "company": job_data.company,
        "skills_required": job_data.skills_required,
        "recruiter_id": current_user["id"],
        "recruiter_email": current_user["email"],
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat()
    }
    
    return {
        "message": "Job created successfully",
        "job": jobs_db[job_id]
    }


@app.get("/api/jobs")
async def list_jobs(skip: int = 0, limit: int = 10):
    jobs_list = list(jobs_db.values())
    return {
        "total": len(jobs_list),
        "jobs": jobs_list[skip:skip + limit]
    }


@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str):
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs_db[job_id]


@app.put("/api/jobs/{job_id}")
async def update_job(job_id: str, job_data: JobCreate, current_user: dict = Depends(get_current_user)):
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if jobs_db[job_id]["recruiter_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="You can only update your own jobs")
    
    jobs_db[job_id].update({
        "title": job_data.title,
        "description": job_data.description,
        "company": job_data.company,
        "skills_required": job_data.skills_required,
        "updated_at": datetime.utcnow().isoformat()
    })
    
    return {
        "message": "Job updated successfully",
        "job": jobs_db[job_id]
    }


@app.delete("/api/jobs/{job_id}")
async def delete_job(job_id: str, current_user: dict = Depends(get_current_user)):
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if jobs_db[job_id]["recruiter_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="You can only delete your own jobs")
    
    del jobs_db[job_id]
    return {"message": "Job deleted successfully"}


# ============== JOB APPLICATION API ENDPOINTS ==============

@app.post("/api/applications")
async def create_application(app_data: JobApplication, current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can apply")
    
    if app_data.job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Check if candidate already applied for this job
    for app_id, app in applications_db.items():
        if app["job_id"] == app_data.job_id and app["candidate_email"] == current_user["email"]:
            raise HTTPException(status_code=400, detail="You already applied for this job")
    
    application_id = str(uuid4())
    job = jobs_db[app_data.job_id]
    score, matched_skills = calculate_score(app_data.candidate_skills, job["skills_required"])
    
    applications_db[application_id] = {
        "id": application_id,
        "job_id": app_data.job_id,
        "candidate_id": current_user["id"],
        "candidate_email": current_user["email"],
        "candidate_name": current_user["username"],
        "candidate_skills": app_data.candidate_skills,
        "job_title": job["title"],
        "company": job["company"],
        "score": score,
        "matched_skills": matched_skills,
        "status": "pending",
        "created_at": datetime.utcnow().isoformat()
    }
    
    return {
        "message": "Application submitted successfully",
        "application": applications_db[application_id]
    }


@app.get("/api/applications")
async def list_applications(current_user: dict = Depends(get_current_user)):
    user_applications = []
    
    if current_user.get("role") == "candidate":
        for app_id, app in applications_db.items():
            if app["candidate_email"] == current_user["email"]:
                user_applications.append(app)
    elif current_user.get("role") == "recruiter":
        for app_id, app in applications_db.items():
            if applications_db[app_id]["job_id"] in jobs_db:
                job = jobs_db[applications_db[app_id]["job_id"]]
                if job["recruiter_id"] == current_user["id"]:
                    user_applications.append(app)
    
    return {
        "total": len(user_applications),
        "applications": sorted(user_applications, key=lambda x: x["score"], reverse=True)
    }


@app.get("/api/applications/{application_id}")
async def get_application(application_id: str, current_user: dict = Depends(get_current_user)):
    if application_id not in applications_db:
        raise HTTPException(status_code=404, detail="Application not found")
    
    app = applications_db[application_id]
    
    # Check authorization
    if current_user.get("role") == "candidate" and app["candidate_email"] != current_user["email"]:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    if current_user.get("role") == "recruiter":
        job = jobs_db.get(app["job_id"])
        if not job or job["recruiter_id"] != current_user["id"]:
            raise HTTPException(status_code=403, detail="Unauthorized")
    
    return app


# ============== RESUME SCREENING API ENDPOINTS ==============

@app.post("/api/screen-resume")
async def screen_resume(app_data: JobApplication, current_user: dict = Depends(get_current_user)):
    if app_data.job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs_db[app_data.job_id]
    score, matched_skills = calculate_score(app_data.candidate_skills, job["skills_required"])
    
    return {
        "job_title": job["title"],
        "company": job["company"],
        "skills_required": job["skills_required"],
        "candidate_skills": app_data.candidate_skills,
        "matched_skills": matched_skills,
        "score_percentage": score,
        "match_status": "Qualified" if score >= 60 else "Needs Review" if score >= 40 else "Not Qualified"
    }


@app.get("/api/screen-resume/{application_id}")
async def get_screening_result(application_id: str, current_user: dict = Depends(get_current_user)):
    if application_id not in applications_db:
        raise HTTPException(status_code=404, detail="Application not found")
    
    app = applications_db[application_id]
    
    return {
        "application_id": app["id"],
        "job_title": app["job_title"],
        "company": app["company"],
        "matched_skills": app["matched_skills"],
        "score_percentage": app["score"],
        "candidate_name": app["candidate_name"],
        "status": app["status"]
    }


# ============== DASHBOARD API ENDPOINTS ==============

@app.get("/api/candidate/dashboard")
async def candidate_dashboard(current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can access this")
    
    # Get user applications
    user_applications = []
    for app_id, app in applications_db.items():
        if app["candidate_email"] == current_user["email"]:
            user_applications.append(app)
    
    # Calculate statistics
    total_applications = len(user_applications)
    pending_applications = len([a for a in user_applications if a["status"] == "pending"])
    avg_score = (sum([a["score"] for a in user_applications]) / len(user_applications)) if user_applications else 0
    
    # Get recent applications
    recent_applications = sorted(user_applications, key=lambda x: x["created_at"], reverse=True)[:5]
    
    return {
        "username": current_user["username"],
        "email": current_user["email"],
        "total_applications": total_applications,
        "pending_applications": pending_applications,
        "average_score": round(avg_score, 2),
        "recent_applications": recent_applications
    }


@app.get("/api/recruiter/dashboard")
async def recruiter_dashboard(current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "recruiter":
        raise HTTPException(status_code=403, detail="Only recruiters can access this")
    
    # Get recruiter's jobs
    recruiter_jobs = []
    for job_id, job in jobs_db.items():
        if job["recruiter_id"] == current_user["id"]:
            recruiter_jobs.append(job)
    
    # Get applications for recruiter's jobs
    recruiter_applications = []
    for app_id, app in applications_db.items():
        if app["job_id"] in [j["id"] for j in recruiter_jobs]:
            recruiter_applications.append(app)
    
    # Calculate statistics
    total_jobs = len(recruiter_jobs)
    total_applications = len(recruiter_applications)
    avg_score = (sum([a["score"] for a in recruiter_applications]) / len(recruiter_applications)) if recruiter_applications else 0
    
    # Get top candidates
    top_candidates = sorted(recruiter_applications, key=lambda x: x["score"], reverse=True)[:5]
    
    return {
        "username": current_user["username"],
        "email": current_user["email"],
        "total_jobs": total_jobs,
        "total_applications": total_applications,
        "average_score": round(avg_score, 2),
        "top_candidates": top_candidates
    }


# ============== ERROR HANDLERS ==============

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)