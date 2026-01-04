from sqlalchemy import Column, String, Boolean, ForeignKey, Integer, Float, Text, DateTime, JSON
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

class PromptTemplate(Base):
    __tablename__ = "prompt_templates"
    id = Column(String, primary_key=True, default=generate_uuid)
    category = Column(String, nullable=False)  # e.g., "Best X", "Alternatives"
    template = Column(Text, nullable=False)
    industry = Column(String, default="general")
    region = Column(String, default="global")
    weight = Column(Float, default=1.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Prompt(Base):
    __tablename__ = "prompts"
    id = Column(String, primary_key=True, default=generate_uuid)
    organization_id = Column(String, ForeignKey("organizations.id"))
    template_id = Column(String, ForeignKey("prompt_templates.id"), nullable=True)
    query_text = Column(Text, nullable=False)
    industry = Column(String)
    category = Column(String) # Derived from template
    weight = Column(Float, default=1.0)
    persona = Column(String)
    funnel_stage = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ScanJob(Base):
    __tablename__ = "scan_jobs"
    id = Column(String, primary_key=True, default=generate_uuid)
    organization_id = Column(String, ForeignKey("organizations.id"))
    status = Column(String, default='pending')  # pending, running, completed, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    results = relationship("ScanResult", back_populates="job")
    executions = relationship("ScanExecution", back_populates="job")
    snapshots = relationship("SoMSnapshot", back_populates="job")

class ScanExecution(Base):
    """Tracks individual attempts of a prompt against a model"""
    __tablename__ = "scan_executions"
    id = Column(String, primary_key=True, default=generate_uuid)
    scan_job_id = Column(String, ForeignKey("scan_jobs.id"))
    prompt_id = Column(String, ForeignKey("prompts.id"))
    model_name = Column(String, nullable=False)
    status = Column(String, default='pending')
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    job = relationship("ScanJob", back_populates="executions")

class ScanResult(Base):
    """Successful captures of model responses"""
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
    mention_type = Column(String) # recommended, cited, neutral
    sentiment_score = Column(Float)
    citation_url = Column(String, nullable=True)
    context_text = Column(Text, nullable=True) # snippet around the mention
    
    scan_result = relationship("ScanResult", back_populates="mentions")

class CompetitiveInsight(Base):
    __tablename__ = "competitive_insights"
    id = Column(String, primary_key=True, default=generate_uuid)
    organization_id = Column(String, ForeignKey("organizations.id"))
    competitor_brand_id = Column(String, ForeignKey("brands.id"), nullable=True)
    insight_type = Column(String)  # citation_advantage, feature_gap, etc.
    description = Column(Text)
    confidence = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class SoMSnapshot(Base):
    """Historical record of Share of Model metrics for a scan"""
    __tablename__ = "som_snapshots"
    id = Column(String, primary_key=True, default=generate_uuid)
    brand_id = Column(String, ForeignKey("brands.id"))
    scan_job_id = Column(String, ForeignKey("scan_jobs.id"))
    overall_som = Column(Float) # 0.0 to 1.0
    model_breakdown = Column(JSON) # e.g. {"gpt4": 0.5, "gemini": 0.2}
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    job = relationship("ScanJob", back_populates="snapshots")