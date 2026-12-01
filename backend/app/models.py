from sqlalchemy import Column, Date, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    owner = Column(String(100), nullable=False)
    status = Column(String(50), default="Planning", nullable=False)
    start_date = Column(Date, nullable=True)
    target_end_date = Column(Date, nullable=True)

    tasks = relationship(
        "Task",
        back_populates="project",
        cascade="all, delete-orphan",
    )


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    assigned_to = Column(String(100), nullable=True)
    status = Column(String(50), default="Not Started", nullable=False)
    priority = Column(String(20), default="Medium", nullable=False)
    due_date = Column(Date, nullable=True)

    project_id = Column(
        Integer,
        ForeignKey("projects.id"),
        nullable=False,
        index=True,
    )

    project = relationship("Project", back_populates="tasks")
