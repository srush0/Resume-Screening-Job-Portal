from pydantic import BaseModel
from typing import List


class UserAuth(BaseModel):
    username: str
    email: str
    password: str
    role: str


class UserOut(BaseModel):
    id: str
    username: str
    email: str
    role: str


class TokenSchema(BaseModel):
    access_token: str
    refresh_token: str


class TokenPayload(BaseModel):
    sub: str
    exp: int


class JobCreate(BaseModel):
    title: str
    description: str
    company: str
    skills_required: List[str]


class JobApplication(BaseModel):
    job_id: str
    candidate_skills: List[str]