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
    settings = Column(JSON, default={})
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

class CitationContent(Base):
    """
    Stores cached content of cited URLs for overlay analysis.
    Overlay reads this, but does not fetch it (separation of concerns).
    """
    __tablename__ = "citation_contents"
    url = Column(String, primary_key=True)
    domain = Column(String)
    text_content = Column(Text) # Extracted text
    html_content = Column(Text) # Raw HTML (truncated if needed)
    fetched_at = Column(DateTime(timezone=True), server_default=func.now())

class OverlayAnalysis(Base):
    """
    Stores the output of the Causal Overlay engines.
    Strictly additive, explanatory, and non-authoritative.
    """
    __tablename__ = "overlay_analyses"
    id = Column(String, primary_key=True, default=generate_uuid)
    scan_result_id = Column(String, ForeignKey("scan_results.id"))
    
    # Engine Identity
    engine_name = Column(String, nullable=False) # information_gain, structural_bias, etc.
    
    # Target Context (what is being explained?)
    target_brand_name = Column(String, nullable=True) # e.g., "Competitor A"
    target_url = Column(String, nullable=True) # If analysis is specific to a URL
    
    # The Analysis Output (JSON)
    # Must strictly follow the engine output schemas
    output_payload = Column(JSON, nullable=False)
    
    # Mandatory Compliance Field
    classification = Column(String, default="explanatory_not_authoritative", nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship
    scan_result = relationship("ScanResult")

class AttributionReport(Base):
    """
    Stores the output of the Revenue Attribution Engine.
    Correlates SoM with Traffic and Revenue.
    """
    __tablename__ = "attribution_reports"
    id = Column(String, primary_key=True, default=generate_uuid)
    scan_job_id = Column(String, ForeignKey("scan_jobs.id"))
    organization_id = Column(String, ForeignKey("organizations.id"))
    
    # High-level Metrics
    total_revenue = Column(Float)
    pipeline_generated = Column(Float)
    attribution_score = Column(Float)
    
    # Detailed Breakdown (JSON)
    # Includes: hidden_journey, referrals, leads, halo_effect
    details = Column(JSON, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    scan_job = relationship("ScanJob")