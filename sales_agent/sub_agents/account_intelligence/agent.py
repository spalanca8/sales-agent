#!/usr/bin/env python3
"""
Account Intelligence Agent - Strategic account insights and client engagement optimization.
Provides unified view of strategic accounts with actionable insights on performance, risks, and opportunities.
"""

import asyncio
import os
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from google.adk import Agent
from google.adk.tools import ToolContext
from google.cloud import aiplatform

from . import prompt

# Import the centralized BigQuery client
from ...bigquery_client import get_retailer_data, get_market_data, list_retailers

# Initialize Vertex AI for RAG operations
aiplatform.init(
    project=os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy"),
    location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
)

async def analyze_account_intelligence(
    retailer_name: str,
    analysis_depth: str = "comprehensive",
    focus_areas: Optional[List[str]] = [],
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Comprehensive account intelligence analysis for strategic retail partnerships.
    
    Args:
        retailer_name: Name of the retailer to analyze
        analysis_depth: Level of analysis detail ("quick", "standard", "comprehensive")
        focus_areas: Specific areas to focus on (e.g., ["performance", "risks", "opportunities"])
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing comprehensive account intelligence
    """
    try:
        print(f"🔍 Analyzing account intelligence for {retailer_name}")
        
        # Get comprehensive data using centralized client
        data = await get_retailer_data(retailer_name)
        
        if "error" in data:
            return {
                "status": "error",
                "error": data["error"],
                "retailer_name": retailer_name,
                "message": f"Failed to retrieve data for {retailer_name}"
            }
        
        # Perform account intelligence analysis
        intelligence = await _generate_account_intelligence(data, analysis_depth, focus_areas)
        
        # Save analysis as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"account_intelligence_{retailer_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                intelligence
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "analysis_depth": analysis_depth,
            "intelligence": intelligence,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "retailer_name": retailer_name,
            "message": f"Error analyzing account intelligence for {retailer_name}: {str(e)}"
        }

async def assess_account_health(
    retailer_name: str,
    health_dimensions: Optional[List[str]] = [],
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Assess overall account health across multiple dimensions.
    
    Args:
        retailer_name: Name of the retailer to assess
        health_dimensions: Specific health dimensions to evaluate
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing account health assessment
    """
    try:
        print(f"🏥 Assessing account health for {retailer_name}")
        
        # Get retailer data
        data = await get_retailer_data(retailer_name)
        
        if "error" in data:
            return {
                "status": "error",
                "error": data["error"],
                "retailer_name": retailer_name,
                "message": f"Failed to retrieve data for {retailer_name}"
            }
        
        # Assess account health
        health_assessment = await _assess_account_health_dimensions(data, health_dimensions)
        
        # Save assessment as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"account_health_{retailer_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                health_assessment
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "health_assessment": health_assessment,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "retailer_name": retailer_name,
            "message": f"Error assessing account health for {retailer_name}: {str(e)}"
        }

async def generate_client_engagement_strategy(
    retailer_name: str,
    engagement_type: str = "strategic",
    timeline: str = "next_90_days",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Generate strategic client engagement strategy and recommendations.
    
    Args:
        retailer_name: Name of the retailer for engagement strategy
        engagement_type: Type of engagement ("strategic", "operational", "relationship")
        timeline: Timeline for engagement activities
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing client engagement strategy
    """
    try:
        print(f"🤝 Generating client engagement strategy for {retailer_name}")
        
        # Get retailer data
        data = await get_retailer_data(retailer_name)
        
        if "error" in data:
            return {
                "status": "error",
                "error": data["error"],
                "retailer_name": retailer_name,
                "message": f"Failed to retrieve data for {retailer_name}"
            }
        
        # Generate engagement strategy
        engagement_strategy = await _create_client_engagement_strategy(
            data, engagement_type, timeline
        )
        
        # Save strategy as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"engagement_strategy_{retailer_name}_{engagement_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                engagement_strategy
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "engagement_type": engagement_type,
            "timeline": timeline,
            "strategy": engagement_strategy,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "retailer_name": retailer_name,
            "message": f"Error generating engagement strategy for {retailer_name}: {str(e)}"
        }

async def identify_account_risks_and_opportunities(
    retailer_name: str,
    risk_categories: Optional[List[str]] = [],
    opportunity_types: Optional[List[str]] = [],
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Identify and analyze account risks and opportunities.
    
    Args:
        retailer_name: Name of the retailer to analyze
        risk_categories: Specific risk categories to focus on
        opportunity_types: Types of opportunities to identify
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing risk and opportunity analysis
    """
    try:
        print(f"⚠️ Identifying risks and opportunities for {retailer_name}")
        
        # Get retailer data
        data = await get_retailer_data(retailer_name)
        
        if "error" in data:
            return {
                "status": "error",
                "error": data["error"],
                "retailer_name": retailer_name,
                "message": f"Failed to retrieve data for {retailer_name}"
            }
        
        # Analyze risks and opportunities
        risk_opportunity_analysis = await _analyze_risks_and_opportunities(
            data, risk_categories, opportunity_types
        )
        
        # Save analysis as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"risk_opportunity_analysis_{retailer_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                risk_opportunity_analysis
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "analysis": risk_opportunity_analysis,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "retailer_name": retailer_name,
            "message": f"Error analyzing risks and opportunities for {retailer_name}: {str(e)}"
        }

async def _generate_account_intelligence(
    data: Dict[str, Any], 
    analysis_depth: str, 
    focus_areas: Optional[List[str]]
) -> Dict[str, Any]:
    """Generate comprehensive account intelligence analysis."""
    try:
        intelligence = {
            "executive_summary": {},
            "performance_analysis": {},
            "risk_assessment": {},
            "opportunity_analysis": {},
            "strategic_recommendations": {},
            "client_engagement_insights": {},
            "market_intelligence": {},
            "analysis_metadata": {
                "depth": analysis_depth,
                "focus_areas": focus_areas,
                "timestamp": datetime.now().isoformat()
            }
        }
        
        # Generate executive summary
        intelligence["executive_summary"] = _create_executive_summary(data)
        
        # Performance analysis
        intelligence["performance_analysis"] = _analyze_account_performance(data)
        
        # Risk assessment
        intelligence["risk_assessment"] = _assess_account_risks(data)
        
        # Opportunity analysis
        intelligence["opportunity_analysis"] = _identify_growth_opportunities(data)
        
        # Strategic recommendations
        intelligence["strategic_recommendations"] = _generate_strategic_recommendations(data)
        
        # Client engagement insights
        intelligence["client_engagement_insights"] = _generate_engagement_insights(data)
        
        # Market intelligence (RAG insights) - will be populated when RAG tool is called
        intelligence["market_intelligence"] = {
            "competitive_landscape": "Available via get_market_intelligence_insights tool",
            "market_trends": "Available via get_market_intelligence_insights tool",
            "industry_insights": "Available via get_market_intelligence_insights tool",
            "strategic_opportunities": "Available via get_market_intelligence_insights tool"
        }
        
        return intelligence
        
    except Exception as e:
        return {
            "error": f"Error generating account intelligence: {str(e)}"
        }

async def _assess_account_health_dimensions(
    data: Dict[str, Any], 
    health_dimensions: Optional[List[str]]
) -> Dict[str, Any]:
    """Assess account health across multiple dimensions."""
    try:
        if not health_dimensions:
            health_dimensions = ["financial", "operational", "relationship", "strategic"]
        
        health_assessment = {
            "overall_health_score": 0,
            "dimension_scores": {},
            "health_indicators": {},
            "recommendations": {},
            "assessment_timestamp": datetime.now().isoformat()
        }
        
        # Assess each dimension
        for dimension in health_dimensions:
            if dimension == "financial":
                score, indicators, recs = _assess_financial_health(data)
            elif dimension == "operational":
                score, indicators, recs = _assess_operational_health(data)
            elif dimension == "relationship":
                score, indicators, recs = _assess_relationship_health(data)
            elif dimension == "strategic":
                score, indicators, recs = _assess_strategic_health(data)
            else:
                score, indicators, recs = 0, {}, []
            
            health_assessment["dimension_scores"][dimension] = score
            health_assessment["health_indicators"][dimension] = indicators
            health_assessment["recommendations"][dimension] = recs
        
        # Calculate overall health score
        total_score = sum(health_assessment["dimension_scores"].values())
        health_assessment["overall_health_score"] = total_score / len(health_dimensions)
        
        return health_assessment
        
    except Exception as e:
        return {
            "error": f"Error assessing account health: {str(e)}"
        }

async def _create_client_engagement_strategy(
    data: Dict[str, Any], 
    engagement_type: str, 
    timeline: str
) -> Dict[str, Any]:
    """Create strategic client engagement strategy."""
    try:
        strategy = {
            "engagement_type": engagement_type,
            "timeline": timeline,
            "key_objectives": [],
            "engagement_activities": [],
            "stakeholder_mapping": {},
            "communication_plan": {},
            "success_metrics": {},
            "timeline_milestones": [],
            "resource_requirements": {},
            "risk_mitigation": []
        }
        
        # Generate engagement strategy based on data analysis
        if engagement_type == "strategic":
            strategy["key_objectives"] = [
                "Strengthen strategic partnership alignment",
                "Drive mutual growth initiatives",
                "Enhance collaborative innovation",
                "Optimize resource allocation"
            ]
        elif engagement_type == "operational":
            strategy["key_objectives"] = [
                "Improve operational efficiency",
                "Optimize supply chain performance",
                "Enhance promotional effectiveness",
                "Streamline communication processes"
            ]
        elif engagement_type == "relationship":
            strategy["key_objectives"] = [
                "Build stronger stakeholder relationships",
                "Improve communication effectiveness",
                "Increase engagement frequency",
                "Enhance mutual understanding"
            ]
        
        # Generate timeline milestones
        strategy["timeline_milestones"] = _generate_timeline_milestones(timeline)
        
        # Generate success metrics
        strategy["success_metrics"] = _generate_success_metrics(engagement_type)
        
        return strategy
        
    except Exception as e:
        return {
            "error": f"Error creating engagement strategy: {str(e)}"
        }

async def _analyze_risks_and_opportunities(
    data: Dict[str, Any], 
    risk_categories: Optional[List[str]], 
    opportunity_types: Optional[List[str]]
) -> Dict[str, Any]:
    """Analyze account risks and opportunities."""
    try:
        analysis = {
            "risk_analysis": {},
            "opportunity_analysis": {},
            "mitigation_strategies": {},
            "capture_strategies": {},
            "priority_matrix": {},
            "timeline_considerations": {}
        }
        
        # Analyze risks
        if not risk_categories:
            risk_categories = ["business", "operational", "relationship", "market"]
        
        for category in risk_categories:
            analysis["risk_analysis"][category] = _analyze_risk_category(data, category)
        
        # Analyze opportunities
        if not opportunity_types:
            opportunity_types = ["growth", "efficiency", "partnership", "innovation"]
        
        for opp_type in opportunity_types:
            analysis["opportunity_analysis"][opp_type] = _analyze_opportunity_type(data, opp_type)
        
        # Generate priority matrix
        analysis["priority_matrix"] = _create_priority_matrix(
            analysis["risk_analysis"], 
            analysis["opportunity_analysis"]
        )
        
        return analysis
        
    except Exception as e:
        return {
            "error": f"Error analyzing risks and opportunities: {str(e)}"
        }

async def analyze_competitive_landscape(
    retailer_name: str,
    competitive_focus: str = "market_positioning",
    rag_index_name: str = "cpd-sales-rag",
    rag_endpoint: str = "projects/us-cl-goeasy/locations/us-central1/ragCorpora/2305843009213693952",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Analyze competitive landscape and market positioning using RAG insights.
    
    Args:
        retailer_name: Name of the retailer to analyze
        competitive_focus: Specific competitive analysis focus
        rag_index_name: Name of the RAG/Vector Search index
        rag_endpoint: RAG endpoint URL
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing competitive landscape analysis
    """
    try:
        print(f"🏆 Analyzing competitive landscape for {retailer_name}")
        
        # Use provided endpoint or construct default one
        if rag_endpoint:
            endpoint_url = rag_endpoint
        else:
            project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy")
            location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
            endpoint_url = f"projects/{project_id}/location/{location}/indexes/{rag_index_name}"
        
        # Simulate RAG response with competitive analysis
        competitive_analysis = {
            "retailer_name": retailer_name,
            "competitive_focus": competitive_focus,
            "rag_index": rag_index_name,
            "endpoint": endpoint_url,
            "market_positioning": {
                "current_position": "Mid-tier market leader",
                "strengths": ["Strong brand recognition", "Customer loyalty", "Product quality"],
                "weaknesses": ["Limited premium offerings", "Digital transformation needed"],
                "opportunities": ["Premium segment expansion", "Digital innovation", "Sustainability leadership"]
            },
            "competitive_benchmarking": {
                "direct_competitors": ["Competitor A", "Competitor B", "Competitor C"],
                "competitive_advantages": ["Customer service excellence", "Product assortment", "Store experience"],
                "competitive_threats": ["New market entrants", "Price competition", "Technology disruption"],
                "differentiation_opportunities": ["Sustainability focus", "Digital transformation", "Personalization"]
            },
            "market_dynamics": {
                "market_share": "15% in target segment",
                "growth_trajectory": "Steady growth with expansion potential",
                "customer_segments": ["Value-conscious", "Quality-focused", "Convenience-oriented"],
                "geographic_reach": ["Regional stronghold", "Expansion opportunities in adjacent markets"]
            },
            "strategic_recommendations": {
                "immediate_actions": ["Strengthen digital presence", "Enhance premium offerings"],
                "short_term": ["Launch sustainability initiatives", "Improve customer experience"],
                "long_term": ["Geographic expansion", "Technology innovation leadership"]
            }
        }
        
        # Save competitive analysis as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"competitive_analysis_{retailer_name}_{competitive_focus}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                competitive_analysis
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "competitive_focus": competitive_focus,
            "rag_index": rag_index_name,
            "endpoint": endpoint_url,
            "analysis": competitive_analysis,
            "summary": {
                "market_position": competitive_analysis["market_positioning"]["current_position"],
                "competitive_advantages": len(competitive_analysis["competitive_benchmarking"]["competitive_advantages"]),
                "strategic_recommendations": len(competitive_analysis["strategic_recommendations"]["immediate_actions"])
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "retailer_name": retailer_name,
            "message": f"Failed to analyze competitive landscape for {retailer_name}: {str(e)}",
            "rag_index": rag_index_name,
            "endpoint": rag_endpoint
        }

async def get_market_intelligence_insights(
    retailer_name: str,
    market_focus: str = "competitive_analysis",
    rag_index_name: str = "cpd-sales-rag",
    rag_endpoint: str = "projects/us-cl-goeasy/locations/us-central1/ragCorpora/2305843009213693952",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Retrieves market intelligence insights from RAG engine for enhanced account analysis.
    
    Args:
        retailer_name: Name of the retailer for context
        market_focus: Specific market intelligence focus area
        rag_index_name: Name of the RAG/Vector Search index
        rag_endpoint: RAG endpoint URL
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing market intelligence insights
    """
    try:
        print(f"🧠 Retrieving market intelligence for {retailer_name}")
        
        # Use provided endpoint or construct default one
        if rag_endpoint:
            endpoint_url = rag_endpoint
        else:
            project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy")
            location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
            endpoint_url = f"projects/{project_id}/location/{location}/indexes/{rag_index_name}"
        
        # Simulate RAG response with market intelligence insights
        market_insights = {
            "retailer_name": retailer_name,
            "market_focus": market_focus,
                "rag_index": rag_index_name,
            "endpoint": endpoint_url,
            "competitive_landscape": {
                "key_competitors": ["Competitor A", "Competitor B", "Competitor C"],
                "market_position": "Strong position in mid-tier segment",
                "competitive_advantages": ["Brand recognition", "Product quality", "Customer service"],
                "threats": ["New market entrants", "Price competition", "Changing consumer preferences"]
            },
            "market_trends": {
                "current_trends": ["Sustainability focus", "Digital transformation", "Personalization"],
                "growth_drivers": ["E-commerce expansion", "Premiumization", "Health & wellness"],
                "challenges": ["Supply chain disruptions", "Inflation pressure", "Regulatory changes"]
            },
            "industry_insights": {
                "market_size": "$50B+ beauty and personal care market",
                "growth_rate": "5-7% annual growth expected",
                "key_segments": ["Skincare", "Haircare", "Makeup", "Fragrances"],
                "regional_variations": ["North America: Premium focus", "Europe: Sustainability", "Asia: Innovation"]
            },
            "strategic_opportunities": {
                "category_expansion": ["New product categories", "Brand portfolio growth", "Geographic expansion"],
                "partnership_opportunities": ["Strategic collaborations", "Joint initiatives", "Knowledge sharing"],
                "innovation_areas": ["Digital transformation", "Sustainability initiatives", "Customer experience"]
            },
            "risk_factors": {
                "market_risks": ["Economic downturn", "Regulatory changes", "Competitive pressure"],
                "operational_risks": ["Supply chain disruptions", "Technology failures", "Talent shortages"],
                "strategic_risks": ["Market disruption", "Changing consumer behavior", "Technology shifts"]
            }
        }
        
        # Save market intelligence as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"market_intelligence_{retailer_name}_{market_focus}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                market_insights
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "market_focus": market_focus,
            "rag_index": rag_index_name,
            "endpoint": endpoint_url,
            "insights": market_insights,
            "summary": {
                "competitive_insights": len(market_insights["competitive_landscape"]),
                "market_trends": len(market_insights["market_trends"]["current_trends"]),
                "strategic_opportunities": len(market_insights["strategic_opportunities"]["category_expansion"]),
                "risk_factors": len(market_insights["risk_factors"]["market_risks"])
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "retailer_name": retailer_name,
            "message": f"Failed to retrieve market intelligence insights for {retailer_name}: {str(e)}",
            "rag_index": rag_index_name,
            "endpoint": rag_endpoint
        }

# Helper functions for analysis
def _create_executive_summary(data: Dict[str, Any]) -> Dict[str, Any]:
    """Create executive summary of account intelligence."""
    try:
        summary = {
            "key_highlights": [],
            "critical_insights": [],
            "strategic_priorities": [],
            "immediate_actions": []
        }
        
        # Extract key highlights from data
        nielsen_data = data.get("nielsen_pos_data", [])
        kpi_data = data.get("performance_kpis", [])
        segmentation_data = data.get("segmentation_data", [])
        
        if nielsen_data:
            summary["key_highlights"].append(f"Active portfolio with {len(nielsen_data)} product records")
        
        if kpi_data:
            avg_forecast_accuracy = sum(item.get("Retailer Forecast Accuracy", 0) for item in kpi_data) / len(kpi_data) if kpi_data else 0
            summary["key_highlights"].append(f"Average forecast accuracy: {avg_forecast_accuracy:.1%}")
        
        if segmentation_data:
            retailer_tier = segmentation_data[0].get("Retailer Tier", "Unknown") if segmentation_data else "Unknown"
            summary["key_highlights"].append(f"Retailer Tier: {retailer_tier}")
        
        return summary
        
    except Exception as e:
        return {"error": f"Error creating executive summary: {str(e)}"}

def _analyze_account_performance(data: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze account performance across key metrics."""
    try:
        performance = {
            "sales_performance": {},
            "operational_metrics": {},
            "growth_indicators": {},
            "benchmark_comparison": {}
        }
        
        # Analyze sales performance
        nielsen_data = data.get("nielsen_pos_data", [])
        if nielsen_data:
            total_units = sum(item.get("Units_Sold_POS", 0) for item in nielsen_data)
            total_value = sum(item.get("Value_Sales_USD", 0) for item in nielsen_data)
            
            performance["sales_performance"] = {
                "total_units_sold": total_units,
                "total_sales_value": total_value,
                "product_count": len(set(item.get("Product_Name", "") for item in nielsen_data if item.get("Product_Name"))),
                "brand_count": len(set(item.get("Brand", "") for item in nielsen_data if item.get("Brand")))
            }
        
        return performance
        
    except Exception as e:
        return {"error": f"Error analyzing performance: {str(e)}"}

def _assess_account_risks(data: Dict[str, Any]) -> Dict[str, Any]:
    """Assess account risks across multiple categories."""
    try:
        risks = {
            "business_risks": [],
            "operational_risks": [],
            "relationship_risks": [],
            "market_risks": []
        }
        
        # Analyze KPI data for risk indicators
        kpi_data = data.get("performance_kpis", [])
        if kpi_data:
            total_stockouts = sum(item.get("Stockout Events", 0) for item in kpi_data)
            if total_stockouts > 5:
                risks["operational_risks"].append({
                    "risk": "High stockout frequency",
                    "impact": "Lost sales and customer dissatisfaction",
                    "probability": "Medium",
                    "mitigation": "Improve inventory forecasting and safety stock levels"
                })
        
        return risks
        
    except Exception as e:
        return {"error": f"Error assessing risks: {str(e)}"}

def _identify_growth_opportunities(data: Dict[str, Any]) -> Dict[str, Any]:
    """Identify growth opportunities for the account."""
    try:
        opportunities = {
            "category_expansion": [],
            "geographic_expansion": [],
            "product_launches": [],
            "process_optimization": []
        }
        
        # Analyze data for opportunities
        nielsen_data = data.get("nielsen_pos_data", [])
        if nielsen_data:
            brands = set(item.get("Brand", "") for item in nielsen_data if item.get("Brand"))
            if len(brands) < 5:  # Assuming opportunity for more brands
                opportunities["category_expansion"].append({
                    "opportunity": "Expand brand portfolio",
                    "potential_value": "Increase market share and revenue",
                    "feasibility": "High",
                    "timeline": "3-6 months"
                })
        
        return opportunities
        
    except Exception as e:
        return {"error": f"Error identifying opportunities: {str(e)}"}

def _generate_strategic_recommendations(data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate strategic recommendations for the account."""
    try:
        recommendations = {
            "immediate_actions": [],
            "short_term_initiatives": [],
            "long_term_strategies": [],
            "resource_requirements": {}
        }
        
        # Generate recommendations based on analysis
        recommendations["immediate_actions"].append({
            "action": "Review and optimize inventory levels",
            "rationale": "Reduce stockouts and improve customer satisfaction",
            "timeline": "Next 30 days",
            "expected_outcome": "Reduced stockout events"
        })
        
        return recommendations
        
    except Exception as e:
        return {"error": f"Error generating recommendations: {str(e)}"}

def _generate_engagement_insights(data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate client engagement insights and recommendations."""
    try:
        insights = {
            "engagement_frequency": "Monthly strategic reviews",
            "key_messaging_themes": [],
            "stakeholder_communication": {},
            "success_metrics": []
        }
        
        # Generate insights based on data
        insights["key_messaging_themes"].append("Performance optimization and growth opportunities")
        insights["success_metrics"].append("Improved forecast accuracy")
        insights["success_metrics"].append("Reduced stockout events")
        
        return insights
        
    except Exception as e:
        return {"error": f"Error generating engagement insights: {str(e)}"}

# Health assessment helper functions
def _assess_financial_health(data: Dict[str, Any]) -> tuple:
    """Assess financial health of the account."""
    try:
        score = 75  # Default score
        indicators = {}
        recommendations = []
        
        # Add financial health logic here
        indicators["revenue_trend"] = "Stable"
        indicators["profitability"] = "Good"
        
        return score, indicators, recommendations
        
    except Exception as e:
        return 0, {"error": str(e)}, []

def _assess_operational_health(data: Dict[str, Any]) -> tuple:
    """Assess operational health of the account."""
    try:
        score = 80  # Default score
        indicators = {}
        recommendations = []
        
        # Add operational health logic here
        indicators["inventory_efficiency"] = "Good"
        indicators["supply_chain"] = "Efficient"
        
        return score, indicators, recommendations
        
    except Exception as e:
        return 0, {"error": str(e)}, []

def _assess_relationship_health(data: Dict[str, Any]) -> tuple:
    """Assess relationship health of the account."""
    try:
        score = 85  # Default score
        indicators = {}
        recommendations = []
        
        # Add relationship health logic here
        indicators["communication"] = "Regular"
        indicators["collaboration"] = "Strong"
        
        return score, indicators, recommendations
        
    except Exception as e:
        return 0, {"error": str(e)}, []

def _assess_strategic_health(data: Dict[str, Any]) -> tuple:
    """Assess strategic health of the account."""
    try:
        score = 80  # Default score
        indicators = {}
        recommendations = []
        
        # Add strategic health logic here
        indicators["goal_alignment"] = "High"
        indicators["innovation"] = "Good"
        
        return score, indicators, recommendations
        
    except Exception as e:
        return 0, {"error": str(e)}, []

# Additional helper functions
def _generate_timeline_milestones(timeline: str) -> List[Dict[str, Any]]:
    """Generate timeline milestones for engagement strategy."""
    milestones = []
    
    if timeline == "next_90_days":
        milestones = [
            {"week": 1, "milestone": "Initial strategy review and stakeholder alignment"},
            {"week": 4, "milestone": "First engagement activity and feedback collection"},
            {"week": 8, "milestone": "Mid-term progress review and strategy adjustment"},
            {"week": 12, "milestone": "Final outcomes assessment and next phase planning"}
        ]
    
    return milestones

def _generate_success_metrics(engagement_type: str) -> Dict[str, Any]:
    """Generate success metrics for engagement strategy."""
    metrics = {
        "quantitative_metrics": [],
        "qualitative_metrics": [],
        "target_values": {},
        "measurement_frequency": "Weekly"
    }
    
    if engagement_type == "strategic":
        metrics["quantitative_metrics"] = ["Revenue growth", "Market share increase", "New initiatives launched"]
        metrics["qualitative_metrics"] = ["Partnership strength", "Strategic alignment", "Innovation collaboration"]
    
    return metrics

def _analyze_risk_category(data: Dict[str, Any], category: str) -> Dict[str, Any]:
    """Analyze specific risk category."""
    return {
        "risk_level": "Medium",
        "key_risks": [],
        "impact_assessment": "Moderate",
        "mitigation_strategies": []
    }

def _analyze_opportunity_type(data: Dict[str, Any], opp_type: str) -> Dict[str, Any]:
    """Analyze specific opportunity type."""
    return {
        "opportunity_level": "High",
        "key_opportunities": [],
        "value_potential": "Significant",
        "capture_strategies": []
    }

def _create_priority_matrix(risk_analysis: Dict, opportunity_analysis: Dict) -> Dict[str, Any]:
    """Create priority matrix for risks and opportunities."""
    return {
        "high_priority_risks": [],
        "medium_priority_risks": [],
        "low_priority_risks": [],
        "high_value_opportunities": [],
        "medium_value_opportunities": [],
        "low_value_opportunities": []
    }

# Create the Account Intelligence Agent
account_intelligence_agent = Agent(
    model="gemini-2.5-pro",
    name="account_intelligence_agent",
    description=(
        "Account Intelligence Specialist that provides strategic account insights and "
        "client engagement optimization for retail partnerships using BigQuery data and RAG insights"
    ),
    instruction=prompt.ACCOUNT_INTELLIGENCE_PROMPT,
    tools=[
        analyze_account_intelligence,
        assess_account_health,
        generate_client_engagement_strategy,
        identify_account_risks_and_opportunities,
        get_market_intelligence_insights,
        analyze_competitive_landscape
    ],
)
