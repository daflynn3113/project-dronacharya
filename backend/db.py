import os
from sqlalchemy import Boolean, Column, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./dronacharya_local.db')
connect_args = {'check_same_thread': False} if DATABASE_URL.startswith('sqlite') else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class GuardianLinkModel(Base):
    __tablename__ = 'guardian_links'
    id = Column(Integer, primary_key=True, index=True)
    guardian_id = Column(String(64), index=True, nullable=False)
    student_id = Column(String(64), index=True, nullable=False)
    relationship = Column(String(32), default='parent')
    linked_by = Column(String(64), nullable=False)

class WorkflowRecordModel(Base):
    __tablename__ = 'workflow_records'
    submission_id = Column(String(64), primary_key=True, index=True)
    student_id = Column(String(64), index=True, nullable=False)
    course_code = Column(String(32), nullable=False)
    stage = Column(String(32), nullable=False)
    updated_cgpa = Column(Float, nullable=False)
    scholarship_eligible = Column(Boolean, nullable=False)
    guardian_alerts_json = Column(Text, default='[]')
    updated_at = Column(String(64), nullable=False)

def init_db() -> None:
    Base.metadata.create_all(bind=engine)
