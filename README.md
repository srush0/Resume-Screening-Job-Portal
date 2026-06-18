# Resume-Screening-Job-Portal
A FastAPI-based Resume Screening and Job Portal system with JWT Authentication, CRUD operations, job management, candidate applications, and automated resume skill matching.



# Resume Screening and Job Portal

## Introduction
A FastAPI-based job portal that allows users to register, authenticate using JWT, manage jobs, and perform resume screening through skill matching.

## Features
- JWT Authentication
- User Signup/Login
- Job CRUD Operations
- Resume Screening
- Job Applications
- Swagger Documentation

## Technologies
- FastAPI
- Python
- JWT
- Passlib
- Uvicorn
- Pydantic

## API Endpoints
GET /
POST /signup
POST /login
GET /jobs
POST /jobs
PUT /jobs/{job_id}
DELETE /jobs/{job_id}
POST /apply
GET /applications
