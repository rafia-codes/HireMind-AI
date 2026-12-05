from sqlalchemy import String, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class Job(Base):
    __tablename__ = "jobs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(160))
    description: Mapped[str] = mapped_column(Text)
    location: Mapped[str] = mapped_column(String(100), default="Not specified")
    experience: Mapped[str] = mapped_column(String(80), default="Not specified")
    skills: Mapped[str] = mapped_column(Text, default="")
    embedding: Mapped[str] = mapped_column(Text, default="[]")

    def to_dict(self):
        return {"id": self.id, "title": self.title, "description": self.description,
                "location": self.location, "experience": self.experience, "skills": self.skills}

class Candidate(Base):
    __tablename__ = "candidates"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    skills: Mapped[str] = mapped_column(Text)
    experience: Mapped[str] = mapped_column(String(100))
    preferred_role: Mapped[str] = mapped_column(String(160))
    interests: Mapped[str] = mapped_column(Text, default="")
    location: Mapped[str] = mapped_column(String(100), default="")

    def to_dict(self):
        return {"email": self.email, "skills": self.skills, "experience": self.experience,
                "preferred_role": self.preferred_role, "interests": self.interests,
                "location": self.location}

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(200), index=True)
    role: Mapped[str] = mapped_column(String(20))
    content: Mapped[str] = mapped_column(Text)
