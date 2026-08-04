from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String)
    priority = Column(String, default="medium")
    status = Column(String, default="pending")
    due_date = Column(String)

    project_id = Column(Integer, ForeignKey("projects.id") , nullable=False)

    project = relationship("Project", back_populates="tasks")