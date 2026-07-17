from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str
    thread_id: str = Field("default", description="Conversation thread id for multi-turn chat.")
    country: str | None = None


class ChatResponse(BaseModel):
    reply: str
    thread_id: str


class KeywordResearchRequest(BaseModel):
    topic: str
    country: str | None = None


class CompetitorAnalysisRequest(BaseModel):
    app_name: str
    country: str | None = None


class MetadataOptimizationRequest(BaseModel):
    app_name: str
    country: str | None = None


class ReviewAnalysisRequest(BaseModel):
    app_name: str
    country: str | None = None


class RankingCheckRequest(BaseModel):
    term: str
    app_name: str
    country: str | None = None


class FeatureResponse(BaseModel):
    result: str
