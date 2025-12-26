"""
VexaCore AI - Smart AI Routing System
Test 1: Advanced FastAPI + AI Integration

This module implements a smart AI routing system that's the core of VexaCore AI's multi-model switching.
"""

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any
import time
import re
import asyncio
from datetime import datetime, timedelta
import json
from sqlalchemy.orm import Session
from sqlalchemy import text
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize router
router = APIRouter(prefix="/api/v1/ai", tags=["AI"])
security = HTTPBearer()

# Mock AI models configuration
AI_MODELS = {
    "gpt-4o-mini": {
        "cost_per_1k_tokens": 0.00015,
        "max_tokens": 4096,
        "fallback": "gpt-4o"
    },
    "gpt-4o": {
        "cost_per_1k_tokens": 0.005,
        "max_tokens": 8192,
        "fallback": "claude-sonnet"
    },
    "claude-sonnet": {
        "cost_per_1k_tokens": 0.003,
        "max_tokens": 8192,
        "fallback": "gpt-4o"
    }
}

# Rate limiting configuration
RATE_LIMITS = {
    "free": {"requests_per_minute": 5, "daily_limit": 100},
    "pro": {"requests_per_minute": 60, "daily_limit": 1000},
    "expert": {"requests_per_minute": 120, "daily_limit": 5000}
}

# Pydantic models
class AIQueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=10000, description="User query text")
    user_id: int = Field(..., gt=0, description="User ID")
    session_id: str = Field(..., min_length=1, max_length=255, description="Session identifier")
    
    @validator('query')
    def validate_query(cls, v):
        if not v.strip():
            raise ValueError('Query cannot be empty')
        return v.strip()

class AIQueryResponse(BaseModel):
    response: str
    model_used: str
    tokens_used: int
    cost_usd: float
    processing_time: float
    session_id: str
    remaining_queries: int

# Mock database functions (in real implementation, these would use SQLAlchemy)
class MockDatabase:
    def __init__(self):
        self.users = {
            1: {"id": 1, "plan_type": "free", "daily_query_count": 0},
            2: {"id": 2, "plan_type": "pro", "daily_query_count": 0},
            3: {"id": 3, "plan_type": "expert", "daily_query_count": 0}
        }
        self.queries = []
        self.rate_limits = {}
    
    def get_user(self, user_id: int):
        return self.users.get(user_id)
    
    def update_user_usage(self, user_id: int, query_count: int = 1):
        if user_id in self.users:
            self.users[user_id]["daily_query_count"] += query_count
    
    def save_query(self, query_data: Dict[str, Any]):
        self.queries.append(query_data)
    
    def get_user_queries_today(self, user_id: int) -> int:
        return self.users.get(user_id, {}).get("daily_query_count", 0)
    
    def check_rate_limit(self, user_id: int, plan_type: str) -> bool:
        current_time = time.time()
        minute_key = f"{user_id}_{int(current_time / 60)}"
        
        if minute_key not in self.rate_limits:
            self.rate_limits[minute_key] = 0
        
        limit = RATE_LIMITS[plan_type]["requests_per_minute"]
        if self.rate_limits[minute_key] >= limit:
            return False
        
        self.rate_limits[minute_key] += 1
        return True

# Initialize mock database
db = MockDatabase()

def get_db():
    """Dependency to get database session"""
    return db

def analyze_query_complexity(query: str) -> Dict[str, Any]:
    """
    Analyze query complexity to determine the best AI model to use.
    
    Returns:
        Dict with complexity score and recommended model
    """
    word_count = len(query.split())
    
    # Check for code-related queries
    code_patterns = [
        r'def\s+\w+', r'class\s+\w+', r'import\s+', r'from\s+', r'function\s+',
        r'const\s+', r'let\s+', r'var\s+', r'public\s+', r'private\s+',
        r'if\s*\(', r'for\s*\(', r'while\s*\(', r'try\s*{', r'catch\s*\(',
        r'console\.', r'print\s*\(', r'return\s+', r'async\s+', r'await\s+'
    ]
    
    is_code_query = any(re.search(pattern, query, re.IGNORECASE) for pattern in code_patterns)
    
    # Check for creative writing
    creative_patterns = [
        r'write\s+a\s+story', r'create\s+a\s+poem', r'compose\s+', r'creative\s+',
        r'narrative\s+', r'fiction\s+', r'poetry\s+', r'novel\s+', r'essay\s+',
        r'describe\s+', r'imagine\s+', r'fantasy\s+', r'science\s+fiction'
    ]
    
    is_creative_query = any(re.search(pattern, query, re.IGNORECASE) for pattern in creative_patterns)
    
    # Determine complexity and model
    if is_code_query:
        recommended_model = "gpt-4o"
        complexity = "code"
    elif is_creative_query:
        recommended_model = "claude-sonnet"
        complexity = "creative"
    elif word_count < 50:
        recommended_model = "gpt-4o-mini"
        complexity = "simple"
    else:
        recommended_model = "gpt-4o"
        complexity = "complex"
    
    return {
        "word_count": word_count,
        "complexity": complexity,
        "recommended_model": recommended_model,
        "is_code_query": is_code_query,
        "is_creative_query": is_creative_query
    }

async def mock_ai_call(model: str, query: str) -> Dict[str, Any]:
    """
    Mock AI API call - in real implementation, this would call actual AI APIs
    """
    # Simulate processing time
    await asyncio.sleep(0.5)
    
    # Mock response based on model
    responses = {
        "gpt-4o-mini": f"GPT-4o-mini response to: {query[:50]}...",
        "gpt-4o": f"GPT-4o response to: {query[:50]}...",
        "claude-sonnet": f"Claude Sonnet response to: {query[:50]}..."
    }
    
    # Calculate mock tokens (roughly 1 token per 4 characters)
    tokens_used = len(query) // 4 + len(responses[model]) // 4
    
    return {
        "response": responses[model],
        "tokens_used": tokens_used,
        "success": True
    }

async def call_ai_with_fallback(model: str, query: str) -> Dict[str, Any]:
    """
    Call AI model with fallback mechanism
    """
    try:
        result = await mock_ai_call(model, query)
        if result["success"]:
            return result
    except Exception as e:
        logger.warning(f"Primary model {model} failed: {e}")
    
    # Try fallback model
    fallback_model = AI_MODELS[model]["fallback"]
    try:
        logger.info(f"Trying fallback model: {fallback_model}")
        result = await mock_ai_call(fallback_model, query)
        result["fallback_used"] = True
        return result
    except Exception as e:
        logger.error(f"Fallback model {fallback_model} also failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service temporarily unavailable"
        )

def calculate_cost(tokens_used: int, model: str) -> float:
    """Calculate cost based on tokens used and model"""
    cost_per_1k = AI_MODELS[model]["cost_per_1k_tokens"]
    return (tokens_used / 1000) * cost_per_1k

@router.post("/query", response_model=AIQueryResponse)
async def process_ai_query(
    request: AIQueryRequest,
    db: MockDatabase = Depends(get_db)
):
    """
    Process AI query with smart model selection, rate limiting, and usage tracking.
    
    Features:
    1. Rate limiting (5 requests per minute for free users, unlimited for pro)
    2. Smart model selection based on query complexity
    3. Usage tracking and cost calculation
    4. Fallback system for failed AI calls
    5. Comprehensive error handling
    """
    start_time = time.time()
    
    try:
        # Get user information
        user = db.get_user(request.user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        plan_type = user["plan_type"]
        
        # Check rate limiting
        if not db.check_rate_limit(request.user_id, plan_type):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded. Limit: {RATE_LIMITS[plan_type]['requests_per_minute']} requests per minute"
            )
        
        # Check daily usage limits
        daily_queries = db.get_user_queries_today(request.user_id)
        daily_limit = RATE_LIMITS[plan_type]["daily_limit"]
        
        if daily_queries >= daily_limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Daily limit exceeded. Limit: {daily_limit} queries per day"
            )
        
        # Analyze query complexity and select model
        complexity_analysis = analyze_query_complexity(request.query)
        selected_model = complexity_analysis["recommended_model"]
        
        logger.info(f"User {request.user_id} query complexity: {complexity_analysis}")
        
        # Call AI with fallback
        ai_result = await call_ai_with_fallback(selected_model, request.query)
        
        # Calculate cost
        cost_usd = calculate_cost(ai_result["tokens_used"], selected_model)
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        # Update user usage
        db.update_user_usage(request.user_id)
        
        # Save query to database
        query_data = {
            "user_id": request.user_id,
            "session_id": request.session_id,
            "query_text": request.query,
            "model_used": selected_model,
            "response": ai_result["response"],
            "tokens_used": ai_result["tokens_used"],
            "cost_usd": cost_usd,
            "processing_time": processing_time,
            "created_at": datetime.now()
        }
        db.save_query(query_data)
        
        # Calculate remaining queries
        remaining_queries = daily_limit - (daily_queries + 1)
        
        # Prepare response
        response_data = {
            "response": ai_result["response"],
            "model_used": selected_model,
            "tokens_used": ai_result["tokens_used"],
            "cost_usd": round(cost_usd, 6),
            "processing_time": round(processing_time, 2),
            "session_id": request.session_id,
            "remaining_queries": remaining_queries
        }
        
        # Add fallback indicator if used
        if ai_result.get("fallback_used"):
            response_data["fallback_model"] = AI_MODELS[selected_model]["fallback"]
        
        logger.info(f"Query processed successfully for user {request.user_id}. "
                   f"Model: {selected_model}, Cost: ${cost_usd:.6f}, "
                   f"Tokens: {ai_result['tokens_used']}")
        
        return AIQueryResponse(**response_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing query for user {request.user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.get("/models")
async def get_available_models():
    """Get available AI models and their configurations"""
    return {
        "models": AI_MODELS,
        "rate_limits": RATE_LIMITS
    }

@router.get("/usage/{user_id}")
async def get_user_usage(user_id: int, db: MockDatabase = Depends(get_db)):
    """Get current user usage statistics"""
    user = db.get_user(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    plan_type = user["plan_type"]
    daily_queries = user["daily_query_count"]
    daily_limit = RATE_LIMITS[plan_type]["daily_limit"]
    
    return {
        "user_id": user_id,
        "plan_type": plan_type,
        "daily_queries_used": daily_queries,
        "daily_limit": daily_limit,
        "remaining_queries": daily_limit - daily_queries,
        "rate_limit_per_minute": RATE_LIMITS[plan_type]["requests_per_minute"]
    } 