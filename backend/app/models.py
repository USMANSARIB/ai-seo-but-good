from sqlalchemy import Column, String, Boolean, ForeignKey, Integer, Float, Text, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from .database import Base

def generate_uuid():
    return str(uuid.uuid4())

class Organization(Base):
    __tablename__ = "organizations"
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String, nullable=False)
    plan_tier = Column(String, default="starter")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Brand(Base):
    __tablename__ = "brands"
    id = Column(String, primary_key=True, default=generate_uuid)
    organization_id = Column(String, ForeignKey("organizations.id"))
    name = Column(String, nullable=False)
    domain = Column(String)
    industry = Column(String)
    is_competitor = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Prompt(Base):
    __tablename__ = "prompts"
    id = Column(String, primary_key=True, default=generate_uuid)
    organization_id = Column(String, ForeignKey("organizations.id"))
    query_text = Column(Text, nullable=False)
    industry = Column(String)
    persona = Column(String)
    funnel_stage = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ScanJob(Base):
    __tablename__ = "scan_jobs"
    id = Column(String, primary_key=True, default=generate_uuid)
    organization_id = Column(String, ForeignKey("organizations.id"))
    status = Column(String, default='pending')
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    results = relationship("ScanResult", back_populates="job")

class ScanResult(Base):
    __tablename__ = "scan_results"
    id = Column(String, primary_key=True, default=generate_uuid)
    scan_job_id = Column(String, ForeignKey("scan_jobs.id"))
    prompt_id = Column(String, ForeignKey("prompts.id"))
    model_name = Column(String, nullable=False)
    model_provider = Column(String, nullable=False)
    raw_response = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    job = relationship("ScanJob", back_populates="results")
    mentions = relationship("Mention", back_populates="scan_result")

class Mention(Base):
    __tablename__ = "mentions"
    id = Column(String, primary_key=True, default=generate_uuid)
    scan_result_id = Column(String, ForeignKey("scan_results.id"))
    brand_id = Column(String, ForeignKey("brands.id"), nullable=True)
    extracted_name = Column(String)
    rank_position = Column(Integer)
    mention_type = Column(String)
    sentiment_score = Column(Float)
    scan_result = relationship("ScanResult", back_populates="mentions")
