from fastapi import (
    FastAPI,
    HTTPException,
    Depends
)

from uuid import uuid4

from fastapi.security import OAuth2PasswordRequestForm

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

app = FastAPI()

@app.get("/")
async def home():
    return {
        "message": "Resume Screening & Job Portal API"
    }

# ======================
# AUTH
# ======================

@app.post("/signup")
async def signup(user: UserAuth):

    if user.email in users_db:
        raise HTTPException(
            status_code=400,
            detail="User exists"
        )

    users_db[user.email] = {
        "id": str(uuid4()),
        "username": user.username,
        "email": user.email,
        "password": get_hashed_password(
            user.password
        ),
        "role": user.role
    }

    return users_db[user.email]


@app.post(
    "/login",
    response_model=TokenSchema
)
async def login(
    form_data:
    OAuth2PasswordRequestForm = Depends()
):

    user = users_db.get(
        form_data.username
    )

    if not user:
        raise HTTPException(
            status_code=400,
            detail="User not found"
        )

    if not verify_password(
        form_data.password,
        user["password"]
    ):
        raise HTTPException(
            status_code=400,
            detail="Wrong Password"
        )

    return {
        "access_token":
        create_access_token(
            user["email"]
        ),

        "refresh_token":
        create_refresh_token(
            user["email"]
        )
    }

# ======================
# JOB CRUD
# ======================

@app.post("/jobs")
async def create_job(
    job: JobCreate,
    current_user=Depends(
        get_current_user
    )
):

    job_id = str(uuid4())

    jobs_db[job_id] = {
        "id": job_id,
        **job.dict()
    }

    return jobs_db[job_id]


@app.get("/jobs")
async def get_jobs():
    return list(
        jobs_db.values()
    )


@app.put("/jobs/{job_id}")
async def update_job(
    job_id: str,
    job: JobCreate,
    current_user=Depends(
        get_current_user
    )
):

    jobs_db[job_id] = {
        "id": job_id,
        **job.dict()
    }

    return jobs_db[job_id]


@app.delete("/jobs/{job_id}")
async def delete_job(
    job_id: str,
    current_user=Depends(
        get_current_user
    )
):

    jobs_db.pop(job_id)

    return {
        "message": "Deleted"
    }

# ======================
# RESUME SCREENING
# ======================

@app.post("/apply")
async def apply_job(
    application: JobApplication,
    current_user=Depends(
        get_current_user
    )
):

    job = jobs_db.get(
        application.job_id
    )

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    score, matched = calculate_score(
        application.candidate_skills,
        job["skills_required"]
    )

    application_id = str(uuid4())

    applications_db[
        application_id
    ] = {
        "application_id":
        application_id,
        "candidate":
        current_user["email"],
        "job_id":
        application.job_id,
        "matched_skills":
        matched,
        "score":
        score
    }

    return applications_db[
        application_id
    ]


@app.get("/applications")
async def get_applications(
    current_user=Depends(
        get_current_user
    )
):
    return list(
        applications_db.values()
    )