from pydantic import BaseModel, Field, EmailStr

class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    description: str = Field(min_length=10)
    location: str = "Not specified"
    experience: str = "Not specified"
    skills: str = ""

class CandidateInput(BaseModel):
    email: EmailStr
    skills: str
    experience: str
    preferred_role: str
    interests: str = ""
    location: str = ""

class ChatInput(BaseModel):
    email: EmailStr
    message: str = Field(min_length=2, max_length=2000)
