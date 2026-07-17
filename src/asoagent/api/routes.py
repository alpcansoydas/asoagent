from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends
from langgraph.graph.state import CompiledStateGraph

from asoagent.api.deps import get_graph
from asoagent.api.schemas import (
    ChatRequest,
    ChatResponse,
    CompetitorAnalysisRequest,
    FeatureResponse,
    KeywordResearchRequest,
    MetadataOptimizationRequest,
    RankingCheckRequest,
    ReviewAnalysisRequest,
)
from asoagent.config import get_settings

router = APIRouter()


async def _invoke(
    graph: CompiledStateGraph, prompt: str, country: str | None, thread_id: str
) -> str:
    country = country or get_settings().asoagent_default_country
    result = await graph.ainvoke(
        {"messages": [{"role": "user", "content": prompt}], "country": country},
        config={"configurable": {"thread_id": thread_id}},
    )
    return result["messages"][-1].content


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, graph: CompiledStateGraph = Depends(get_graph)) -> ChatResponse:
    reply = await _invoke(graph, req.message, req.country, req.thread_id)
    return ChatResponse(reply=reply, thread_id=req.thread_id)


@router.post("/keyword-research", response_model=FeatureResponse)
async def keyword_research(
    req: KeywordResearchRequest, graph: CompiledStateGraph = Depends(get_graph)
) -> FeatureResponse:
    prompt = (
        f"Do keyword research for this app niche/topic: '{req.topic}'. Recommend a list of "
        "candidate keywords with a competition assessment for each (do not invent search volume)."
    )
    result = await _invoke(graph, prompt, req.country, thread_id=str(uuid.uuid4()))
    return FeatureResponse(result=result)


@router.post("/competitor-analysis", response_model=FeatureResponse)
async def competitor_analysis(
    req: CompetitorAnalysisRequest, graph: CompiledStateGraph = Depends(get_graph)
) -> FeatureResponse:
    prompt = (
        f"Find and analyze the top competitors for this app: '{req.app_name}'. Compare ratings, "
        "rating counts, update cadence, and positioning."
    )
    result = await _invoke(graph, prompt, req.country, thread_id=str(uuid.uuid4()))
    return FeatureResponse(result=result)


@router.post("/metadata-optimization", response_model=FeatureResponse)
async def metadata_optimization(
    req: MetadataOptimizationRequest, graph: CompiledStateGraph = Depends(get_graph)
) -> FeatureResponse:
    prompt = (
        f"Suggest optimized App Store title, subtitle, and keyword field for: '{req.app_name}'. "
        "Respect Apple's field-length constraints exactly and show your character/byte counts."
    )
    result = await _invoke(graph, prompt, req.country, thread_id=str(uuid.uuid4()))
    return FeatureResponse(result=result)


@router.post("/review-analysis", response_model=FeatureResponse)
async def review_analysis(
    req: ReviewAnalysisRequest, graph: CompiledStateGraph = Depends(get_graph)
) -> FeatureResponse:
    prompt = (
        f"Analyze recent App Store reviews for: '{req.app_name}'. Summarize sentiment, common "
        "complaints, and feature requests."
    )
    result = await _invoke(graph, prompt, req.country, thread_id=str(uuid.uuid4()))
    return FeatureResponse(result=result)


@router.post("/ranking-check", response_model=FeatureResponse)
async def ranking_check(
    req: RankingCheckRequest, graph: CompiledStateGraph = Depends(get_graph)
) -> FeatureResponse:
    prompt = (
        f"Check the current App Store search ranking of '{req.app_name}' for the keyword "
        f"'{req.term}'."
    )
    result = await _invoke(graph, prompt, req.country, thread_id=str(uuid.uuid4()))
    return FeatureResponse(result=result)
