"""
VexaCore AI - Analytics and Subscription Service
Test 3: Complex Database & Business Logic

This service handles user analytics, subscription management, and business intelligence
for the VexaCore AI platform.
"""

from datetime import datetime, timedelta, date
from typing import Dict, List, Optional, Any, Tuple
from decimal import Decimal
import json
import logging
from enum import Enum
from dataclasses import dataclass
from sqlalchemy.orm import Session
from sqlalchemy import text, func, and_, desc, asc
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PlanType(Enum):
    FREE = "free"
    PRO = "pro"
    EXPERT = "expert"

class SubscriptionStatus(Enum):
    ACTIVE = "active"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    PENDING = "pending"

@dataclass
class UsageMetrics:
    query_count: int
    premium_query_count: int
    total_tokens: int
    total_cost: Decimal
    models_used: Dict[str, int]

@dataclass
class BillingSummary:
    period_start: date
    period_end: date
    total_queries: int
    total_cost: Decimal
    plan_cost: Decimal
    overage_cost: Decimal
    total_bill: Decimal

class AnalyticsService:
    """
    Comprehensive analytics and subscription management service for VexaCore AI.
    
    Features:
    1. User Analytics Dashboard Data
    2. Subscription Management
    3. Business Intelligence Queries
    4. Usage Limit Enforcement
    5. Billing and Cost Tracking
    """
    
    def __init__(self, db_session: Session):
        self.db = db_session
        
        # Plan configurations
        self.plan_configs = {
            PlanType.FREE: {
                "monthly_cost": Decimal("0.00"),
                "daily_limit": 100,
                "premium_models": False,
                "support_level": "community"
            },
            PlanType.PRO: {
                "monthly_cost": Decimal("29.99"),
                "daily_limit": 1000,
                "premium_models": True,
                "support_level": "email"
            },
            PlanType.EXPERT: {
                "monthly_cost": Decimal("99.99"),
                "daily_limit": 5000,
                "premium_models": True,
                "support_level": "priority"
            }
        }
    
    def get_user_analytics(self, user_id: int, date_range: str = "30d") -> Dict[str, Any]:
        """
        Get comprehensive user analytics for dashboard display.
        
        Args:
            user_id: User identifier
            date_range: Time range ("7d", "30d", "90d", "1y")
        
        Returns:
            Dictionary containing user analytics data
        """
        try:
            # Calculate date range
            end_date = date.today()
            if date_range == "7d":
                start_date = end_date - timedelta(days=7)
            elif date_range == "30d":
                start_date = end_date - timedelta(days=30)
            elif date_range == "90d":
                start_date = end_date - timedelta(days=90)
            elif date_range == "1y":
                start_date = end_date - timedelta(days=365)
            else:
                start_date = end_date - timedelta(days=30)
            
            # Get user information
            user_query = text("""
                SELECT id, email, name, plan_type, created_at
                FROM users WHERE id = :user_id
            """)
            user_result = self.db.execute(user_query, {"user_id": user_id}).fetchone()
            
            if not user_result:
                raise ValueError(f"User {user_id} not found")
            
            user_data = dict(user_result)
            
            # Get usage analytics
            usage_query = text("""
                SELECT 
                    date,
                    query_count,
                    premium_query_count,
                    total_tokens,
                    total_cost,
                    models_used
                FROM usage_analytics 
                WHERE user_id = :user_id 
                AND date BETWEEN :start_date AND :end_date
                ORDER BY date ASC
            """)
            
            usage_results = self.db.execute(usage_query, {
                "user_id": user_id,
                "start_date": start_date,
                "end_date": end_date
            }).fetchall()
            
            # Process usage data
            daily_usage = []
            total_queries = 0
            total_premium_queries = 0
            total_tokens = 0
            total_cost = Decimal("0.00")
            model_usage = {}
            
            for row in usage_results:
                daily_data = dict(row)
                daily_usage.append(daily_data)
                
                total_queries += daily_data["query_count"]
                total_premium_queries += daily_data["premium_query_count"]
                total_tokens += daily_data["total_tokens"]
                total_cost += daily_data["total_cost"]
                
                # Aggregate model usage
                if daily_data["models_used"]:
                    models = json.loads(daily_data["models_used"])
                    for model, count in models.items():
                        model_usage[model] = model_usage.get(model, 0) + count
            
            # Get performance metrics
            performance_query = text("""
                SELECT 
                    AVG(processing_time) as avg_processing_time,
                    COUNT(*) as total_queries,
                    SUM(tokens_used) as total_tokens,
                    SUM(cost_usd) as total_cost
                FROM ai_queries 
                WHERE user_id = :user_id 
                AND created_at >= :start_date
            """)
            
            performance_result = self.db.execute(performance_query, {
                "user_id": user_id,
                "start_date": datetime.combine(start_date, datetime.min.time())
            }).fetchone()
            
            performance_data = dict(performance_result) if performance_result else {}
            
            # Calculate trends
            if len(daily_usage) > 1:
                first_day = daily_usage[0]["query_count"]
                last_day = daily_usage[-1]["query_count"]
                query_trend = ((last_day - first_day) / first_day * 100) if first_day > 0 else 0
            else:
                query_trend = 0
            
            return {
                "user_info": user_data,
                "date_range": {
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat(),
                    "period": date_range
                },
                "usage_summary": {
                    "total_queries": total_queries,
                    "total_premium_queries": total_premium_queries,
                    "total_tokens": total_tokens,
                    "total_cost": float(total_cost),
                    "avg_queries_per_day": total_queries / len(daily_usage) if daily_usage else 0
                },
                "daily_usage": daily_usage,
                "model_usage": model_usage,
                "performance_metrics": {
                    "avg_processing_time": float(performance_data.get("avg_processing_time", 0)),
                    "total_queries": performance_data.get("total_queries", 0),
                    "total_tokens": performance_data.get("total_tokens", 0),
                    "total_cost": float(performance_data.get("total_cost", 0))
                },
                "trends": {
                    "query_trend_percentage": query_trend,
                    "cost_trend": "increasing" if query_trend > 0 else "decreasing"
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting user analytics for user {user_id}: {e}")
            raise
    
    def check_usage_limits(self, user_id: int) -> Dict[str, Any]:
        """
        Check current user usage against their plan limits.
        
        Args:
            user_id: User identifier
        
        Returns:
            Dictionary with usage limit information
        """
        try:
            # Get user plan
            user_query = text("SELECT plan_type FROM users WHERE id = :user_id")
            user_result = self.db.execute(user_query, {"user_id": user_id}).fetchone()
            
            if not user_result:
                raise ValueError(f"User {user_id} not found")
            
            plan_type = user_result[0]
            plan_config = self.plan_configs[PlanType(plan_type)]
            
            # Get today's usage
            today = date.today()
            usage_query = text("""
                SELECT query_count, premium_query_count, total_cost
                FROM usage_analytics 
                WHERE user_id = :user_id AND date = :today
            """)
            
            usage_result = self.db.execute(usage_query, {
                "user_id": user_id,
                "today": today
            }).fetchone()
            
            if usage_result:
                daily_usage = dict(usage_result)
                queries_used = daily_usage["query_count"]
                premium_used = daily_usage["premium_query_count"]
                cost_today = daily_usage["total_cost"]
            else:
                queries_used = 0
                premium_used = 0
                cost_today = Decimal("0.00")
            
            daily_limit = plan_config["daily_limit"]
            remaining_queries = daily_limit - queries_used
            is_over_limit = queries_used >= daily_limit
            
            return {
                "user_id": user_id,
                "plan_type": plan_type,
                "daily_limit": daily_limit,
                "queries_used_today": queries_used,
                "premium_queries_used_today": premium_used,
                "remaining_queries": max(0, remaining_queries),
                "is_over_limit": is_over_limit,
                "cost_today": float(cost_today),
                "can_use_premium_models": plan_config["premium_models"]
            }
            
        except Exception as e:
            logger.error(f"Error checking usage limits for user {user_id}: {e}")
            raise
    
    def process_plan_change(self, user_id: int, new_plan: str) -> Dict[str, Any]:
        """
        Process user plan upgrade/downgrade with proper billing logic.
        
        Args:
            user_id: User identifier
            new_plan: New plan type ("free", "pro", "expert")
        
        Returns:
            Dictionary with plan change results
        """
        try:
            # Validate plan
            if new_plan not in [plan.value for plan in PlanType]:
                raise ValueError(f"Invalid plan type: {new_plan}")
            
            # Get current user and subscription
            user_query = text("""
                SELECT u.id, u.plan_type, u.email, u.name,
                       s.id as subscription_id, s.status, s.current_period_end
                FROM users u
                LEFT JOIN subscriptions s ON u.id = s.user_id AND s.status = 'active'
                WHERE u.id = :user_id
            """)
            
            user_result = self.db.execute(user_query, {"user_id": user_id}).fetchone()
            
            if not user_result:
                raise ValueError(f"User {user_id} not found")
            
            user_data = dict(user_result)
            current_plan = user_data["plan_type"]
            
            if current_plan == new_plan:
                return {
                    "success": True,
                    "message": f"User already on {new_plan} plan",
                    "plan_unchanged": True
                }
            
            # Calculate billing adjustments
            current_config = self.plan_configs[PlanType(current_plan)]
            new_config = self.plan_configs[PlanType(new_plan)]
            
            # Handle subscription changes
            now = datetime.now()
            
            if new_plan == "free":
                # Downgrading to free
                if user_data["subscription_id"]:
                    # Cancel current subscription
                    cancel_query = text("""
                        UPDATE subscriptions 
                        SET status = 'cancelled', current_period_end = :now
                        WHERE id = :subscription_id
                    """)
                    self.db.execute(cancel_query, {
                        "subscription_id": user_data["subscription_id"],
                        "now": now
                    })
                
                # Update user plan
                update_user_query = text("""
                    UPDATE users 
                    SET plan_type = :new_plan, daily_query_count = 0, daily_premium_count = 0
                    WHERE id = :user_id
                """)
                self.db.execute(update_user_query, {
                    "new_plan": new_plan,
                    "user_id": user_id
                })
                
            else:
                # Upgrading to paid plan
                if user_data["subscription_id"]:
                    # Update existing subscription
                    update_sub_query = text("""
                        UPDATE subscriptions 
                        SET plan_name = :new_plan, current_period_end = :period_end
                        WHERE id = :subscription_id
                    """)
                    
                    period_end = now + timedelta(days=30)
                    self.db.execute(update_sub_query, {
                        "new_plan": new_plan,
                        "period_end": period_end,
                        "subscription_id": user_data["subscription_id"]
                    })
                else:
                    # Create new subscription
                    insert_sub_query = text("""
                        INSERT INTO subscriptions (user_id, plan_name, status, current_period_start, current_period_end)
                        VALUES (:user_id, :plan_name, 'active', :start_date, :end_date)
                    """)
                    
                    period_start = now
                    period_end = now + timedelta(days=30)
                    
                    self.db.execute(insert_sub_query, {
                        "user_id": user_id,
                        "plan_name": new_plan,
                        "start_date": period_start,
                        "end_date": period_end
                    })
                
                # Update user plan
                update_user_query = text("""
                    UPDATE users 
                    SET plan_type = :new_plan
                    WHERE id = :user_id
                """)
                self.db.execute(update_user_query, {
                    "new_plan": new_plan,
                    "user_id": user_id
                })
            
            self.db.commit()
            
            return {
                "success": True,
                "user_id": user_id,
                "old_plan": current_plan,
                "new_plan": new_plan,
                "plan_cost": float(new_config["monthly_cost"]),
                "daily_limit": new_config["daily_limit"],
                "premium_models": new_config["premium_models"],
                "support_level": new_config["support_level"],
                "effective_date": now.isoformat()
            }
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error processing plan change for user {user_id}: {e}")
            raise
    
    def get_billing_summary(self, user_id: int, billing_period: str = "current") -> BillingSummary:
        """
        Get comprehensive billing summary for a user.
        
        Args:
            user_id: User identifier
            billing_period: Billing period ("current", "previous", or specific month "YYYY-MM")
        
        Returns:
            BillingSummary object with billing details
        """
        try:
            # Determine billing period dates
            now = datetime.now()
            
            if billing_period == "current":
                period_start = now.replace(day=1)
                period_end = (period_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            elif billing_period == "previous":
                period_start = (now.replace(day=1) - timedelta(days=1)).replace(day=1)
                period_end = now.replace(day=1) - timedelta(days=1)
            else:
                # Specific month format "YYYY-MM"
                try:
                    year, month = map(int, billing_period.split("-"))
                    period_start = datetime(year, month, 1)
                    if month == 12:
                        period_end = datetime(year + 1, 1, 1) - timedelta(days=1)
                    else:
                        period_end = datetime(year, month + 1, 1) - timedelta(days=1)
                except ValueError:
                    raise ValueError("Invalid billing period format. Use 'current', 'previous', or 'YYYY-MM'")
            
            # Get user plan
            user_query = text("SELECT plan_type FROM users WHERE id = :user_id")
            user_result = self.db.execute(user_query, {"user_id": user_id}).fetchone()
            
            if not user_result:
                raise ValueError(f"User {user_id} not found")
            
            plan_type = user_result[0]
            plan_config = self.plan_configs[PlanType(plan_type)]
            
            # Get usage for billing period
            usage_query = text("""
                SELECT 
                    SUM(query_count) as total_queries,
                    SUM(premium_query_count) as premium_queries,
                    SUM(total_cost) as total_cost
                FROM usage_analytics 
                WHERE user_id = :user_id 
                AND date BETWEEN :start_date AND :end_date
            """)
            
            usage_result = self.db.execute(usage_query, {
                "user_id": user_id,
                "start_date": period_start.date(),
                "end_date": period_end.date()
            }).fetchone()
            
            if usage_result:
                usage_data = dict(usage_result)
                total_queries = usage_data["total_queries"] or 0
                premium_queries = usage_data["premium_query_count"] or 0
                total_cost = usage_data["total_cost"] or Decimal("0.00")
            else:
                total_queries = 0
                premium_queries = 0
                total_cost = Decimal("0.00")
            
            # Calculate billing components
            plan_cost = plan_config["monthly_cost"]
            
            # Calculate overage (if applicable)
            daily_limit = plan_config["daily_limit"]
            days_in_period = (period_end - period_start).days + 1
            total_allowed_queries = daily_limit * days_in_period
            
            if total_queries > total_allowed_queries:
                overage_queries = total_queries - total_allowed_queries
                # Assume $0.01 per overage query
                overage_cost = Decimal(str(overage_queries * 0.01))
            else:
                overage_cost = Decimal("0.00")
            
            total_bill = plan_cost + overage_cost
            
            return BillingSummary(
                period_start=period_start.date(),
                period_end=period_end.date(),
                total_queries=total_queries,
                total_cost=total_cost,
                plan_cost=plan_cost,
                overage_cost=overage_cost,
                total_bill=total_bill
            )
            
        except Exception as e:
            logger.error(f"Error getting billing summary for user {user_id}: {e}")
            raise
    
    def generate_admin_dashboard_data(self) -> Dict[str, Any]:
        """
        Generate comprehensive admin dashboard data with business intelligence.
        
        Returns:
            Dictionary containing admin dashboard metrics
        """
        try:
            # Get overall platform metrics
            platform_query = text("""
                SELECT 
                    COUNT(DISTINCT u.id) as total_users,
                    COUNT(DISTINCT CASE WHEN u.plan_type != 'free' THEN u.id END) as paid_users,
                    COUNT(DISTINCT CASE WHEN u.plan_type = 'free' THEN u.id END) as free_users,
                    SUM(ua.query_count) as total_queries,
                    SUM(ua.total_cost) as total_revenue,
                    AVG(ua.query_count) as avg_queries_per_user
                FROM users u
                LEFT JOIN usage_analytics ua ON u.id = ua.user_id
                WHERE ua.date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
            """)
            
            platform_result = self.db.execute(platform_query).fetchone()
            platform_data = dict(platform_result) if platform_result else {}
            
            # Get model performance metrics
            model_query = text("""
                SELECT 
                    model_used,
                    COUNT(*) as usage_count,
                    AVG(processing_time) as avg_processing_time,
                    SUM(tokens_used) as total_tokens,
                    SUM(cost_usd) as total_cost
                FROM ai_queries 
                WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                GROUP BY model_used
                ORDER BY usage_count DESC
            """)
            
            model_results = self.db.execute(model_query).fetchall()
            model_performance = [dict(row) for row in model_results]
            
            # Get user retention data
            retention_query = text("""
                SELECT 
                    DATE(created_at) as signup_date,
                    COUNT(*) as new_users,
                    COUNT(CASE WHEN last_login >= DATE_SUB(CURDATE(), INTERVAL 7 DAY) THEN 1 END) as active_users
                FROM users 
                WHERE created_at >= DATE_SUB(CURDATE(), INTERVAL 90 DAY)
                GROUP BY DATE(created_at)
                ORDER BY signup_date DESC
            """)
            
            retention_results = self.db.execute(retention_query).fetchall()
            retention_data = [dict(row) for row in retention_results]
            
            # Get revenue trends
            revenue_query = text("""
                SELECT 
                    DATE(created_at) as date,
                    SUM(cost_usd) as daily_revenue,
                    COUNT(*) as daily_queries
                FROM ai_queries 
                WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                GROUP BY DATE(created_at)
                ORDER BY date ASC
            """)
            
            revenue_results = self.db.execute(revenue_query).fetchall()
            revenue_trends = [dict(row) for row in revenue_results]
            
            # Calculate key metrics
            total_revenue = sum(float(row["daily_revenue"]) for row in revenue_trends)
            total_queries = sum(row["daily_queries"] for row in revenue_trends)
            avg_revenue_per_query = total_revenue / total_queries if total_queries > 0 else 0
            
            # Calculate user retention rate
            if retention_data:
                recent_users = sum(row["new_users"] for row in retention_data[:7])
                active_recent_users = sum(row["active_users"] for row in retention_data[:7])
                retention_rate = (active_recent_users / recent_users * 100) if recent_users > 0 else 0
            else:
                retention_rate = 0
            
            return {
                "platform_metrics": {
                    "total_users": platform_data.get("total_users", 0),
                    "paid_users": platform_data.get("paid_users", 0),
                    "free_users": platform_data.get("free_users", 0),
                    "conversion_rate": (platform_data.get("paid_users", 0) / platform_data.get("total_users", 1) * 100) if platform_data.get("total_users", 0) > 0 else 0,
                    "total_queries_30d": platform_data.get("total_queries", 0),
                    "total_revenue_30d": float(platform_data.get("total_revenue", 0)),
                    "avg_queries_per_user": float(platform_data.get("avg_queries_per_user", 0))
                },
                "model_performance": model_performance,
                "retention_data": retention_data,
                "revenue_trends": revenue_trends,
                "key_metrics": {
                    "total_revenue_30d": total_revenue,
                    "total_queries_30d": total_queries,
                    "avg_revenue_per_query": avg_revenue_per_query,
                    "retention_rate_7d": retention_rate,
                    "top_performing_model": model_performance[0]["model_used"] if model_performance else None
                },
                "generated_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating admin dashboard data: {e}")
            raise
    
    def get_cost_optimization_insights(self) -> Dict[str, Any]:
        """
        Generate cost optimization insights for the platform.
        
        Returns:
            Dictionary with cost optimization recommendations
        """
        try:
            # Analyze model costs vs performance
            model_analysis_query = text("""
                SELECT 
                    model_used,
                    COUNT(*) as query_count,
                    AVG(processing_time) as avg_processing_time,
                    AVG(tokens_used) as avg_tokens,
                    SUM(cost_usd) as total_cost,
                    AVG(cost_usd) as avg_cost_per_query
                FROM ai_queries 
                WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                GROUP BY model_used
                ORDER BY total_cost DESC
            """)
            
            model_analysis = self.db.execute(model_analysis_query).fetchall()
            
            # Find expensive queries
            expensive_query = text("""
                SELECT 
                    user_id,
                    model_used,
                    tokens_used,
                    cost_usd,
                    processing_time,
                    LEFT(query_text, 100) as query_preview
                FROM ai_queries 
                WHERE cost_usd > 0.01
                AND created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                ORDER BY cost_usd DESC
                LIMIT 10
            """)
            
            expensive_queries = self.db.execute(expensive_query).fetchall()
            
            # Calculate optimization opportunities
            total_cost = sum(float(row["total_cost"]) for row in model_analysis)
            gpt4o_cost = next((float(row["total_cost"]) for row in model_analysis if row["model_used"] == "gpt-4o"), 0)
            gpt4o_mini_cost = next((float(row["total_cost"]) for row in model_analysis if row["model_used"] == "gpt-4o-mini"), 0)
            
            # Estimate savings if more queries used gpt-4o-mini
            potential_savings = gpt4o_cost * 0.7  # Assuming 70% of gpt-4o queries could use gpt-4o-mini
            
            return {
                "model_cost_analysis": [dict(row) for row in model_analysis],
                "expensive_queries": [dict(row) for row in expensive_queries],
                "optimization_insights": {
                    "total_cost_30d": total_cost,
                    "gpt4o_cost": gpt4o_cost,
                    "gpt4o_mini_cost": gpt4o_mini_cost,
                    "potential_savings": potential_savings,
                    "savings_percentage": (potential_savings / total_cost * 100) if total_cost > 0 else 0,
                    "recommendations": [
                        "Route simple queries to gpt-4o-mini to reduce costs",
                        "Implement better query complexity detection",
                        "Set cost alerts for expensive queries",
                        "Optimize token usage through better prompting"
                    ]
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating cost optimization insights: {e}")
            raise 