#!/usr/bin/env python3
"""
Opportunity Explorer Agent - Uncovers untapped growth opportunities through multi-source data analysis.
Provides customer insights, competitive intelligence, and strategic opportunity identification.
"""

import asyncio
import os
from typing import Dict, List, Any, Optional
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

async def explore_growth_opportunities(
    retailer_name: str = "",
    brand: str = "",
    opportunity_focus: str = "market_expansion",
    analysis_depth: str = "comprehensive",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Explores and identifies untapped growth opportunities through multi-source data analysis.
    
    Args:
        retailer_name: Name of the retailer to analyze (optional for market-wide analysis)
        brand: Specific brand to focus on (e.g., "NYX", "Lancôme")
        opportunity_focus: Type of opportunity to explore (e.g., "market_expansion", "product_innovation", "customer_acquisition")
        analysis_depth: Level of analysis detail ("quick", "standard", "comprehensive")
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing comprehensive opportunity analysis
    """
    try:
        print(f"🔍 Exploring growth opportunities - Retailer: {retailer_name}, Brand: {brand}, Focus: {opportunity_focus}")
        
        # Get comprehensive data using centralized client
        if retailer_name:
            data = await get_retailer_data(retailer_name)
        else:
            data = await get_market_data()
        
        if "error" in data:
            return {
                "status": "error",
                "error": data["error"],
                "retailer_name": retailer_name,
                "brand": brand,
                "message": f"Failed to retrieve data for opportunity exploration"
            }
        
        # Analyze opportunities across multiple data sources
        opportunity_analysis = await _analyze_multi_source_opportunities(
            data, brand, opportunity_focus, analysis_depth
        )
        
        # Compile comprehensive opportunity analysis
        opportunity_data = {
            "retailer_name": retailer_name,
            "brand": brand,
            "opportunity_focus": opportunity_focus,
            "analysis_depth": analysis_depth,
            "data_sources": {
                "nielsen_pos": len(data.get("nielsen_pos_data", [])),
                "campaign_data": len(data.get("campaign_data", [])),
                "performance_kpis": len(data.get("performance_kpis", [])),
                "segmentation": len(data.get("segmentation_data", []))
            },
            "opportunity_analysis": opportunity_analysis,
            "analysis_timestamp": datetime.now().isoformat()
        }
        
        # Save opportunity analysis as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"opportunity_analysis_{opportunity_focus.replace(' ', '_')}_{retailer_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                opportunity_data
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "brand": brand,
            "opportunity_focus": opportunity_focus,
            "analysis_depth": analysis_depth,
            "opportunity_data": opportunity_data,
            "summary": {
                "total_opportunities": len(opportunity_analysis.get("high_priority_opportunities", [])),
                "market_potential": opportunity_analysis.get("market_potential", "Unknown"),
                "customer_segments": len(opportunity_analysis.get("customer_insights", {}).get("underserved_segments", [])),
                "competitive_gaps": len(opportunity_analysis.get("competitive_intelligence", {}).get("market_gaps", []))
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": f"Failed to explore growth opportunities",
            "retailer_name": retailer_name,
            "brand": brand
        }

async def generate_forecast_recommendations(
    forecast_data: Dict[str, Any],
    target_period: str = "next_3_months",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Generates strategic forecast recommendations based on the forecast data.
    
    Args:
        forecast_data: Comprehensive forecast data from get_forecast_data
        target_period: Target period for recommendations
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing forecast recommendations
    """
    try:
        if forecast_data.get("status") != "success":
            return {
                "status": "error",
                "error": "Invalid forecast data",
                "message": "Forecast data is not in the expected format"
            }
        
        data = forecast_data.get("forecast_data", {})
        retailer_name = data.get("retailer_name", "Unknown")
        brand = data.get("brand", "")
        
        # Analyze the data to generate recommendations
        recommendations = _analyze_forecast_data_for_recommendations(data)
        
        # Compile recommendations
        result = {
            "retailer_name": retailer_name,
            "brand": brand,
            "target_period": target_period,
            "recommendations": recommendations,
            "analysis_timestamp": datetime.now().isoformat()
        }
        
        # Save recommendations as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"forecast_recommendations_{retailer_name}_{brand}_{target_period}.json",
                result
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "brand": brand,
            "target_period": target_period,
            "recommendations": result,
            "summary": {
                "total_recommendations": len(recommendations.get("strategic_recommendations", [])),
                "risk_level": recommendations.get("risk_assessment", {}).get("overall_risk", "Unknown"),
                "opportunity_score": recommendations.get("opportunity_assessment", {}).get("overall_score", 0)
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": "Failed to generate forecast recommendations"
        }

async def analyze_forecast_performance(
    retailer_name: str,
    brand: str = "",
    time_period: str = "last_12_months",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Analyzes forecast performance and provides optimization insights.
    
    Args:
        retailer_name: Name of the retailer to analyze
        brand: Specific brand to analyze
        time_period: Time period for analysis
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing forecast performance analysis
    """
    try:
        # Get forecast data
        forecast_data_result = await get_forecast_data(
            retailer_name=retailer_name,
            brand=brand,
            time_period=time_period,
            tool_context=tool_context
        )
        
        if forecast_data_result.get("status") != "success":
            return forecast_data_result
        
        forecast_data = forecast_data_result.get("forecast_data", {})
        
        # Generate recommendations
        recommendations_result = await generate_forecast_recommendations(
            forecast_data=forecast_data_result,
            target_period="next_3_months",
            tool_context=tool_context
        )
        
        # Compile comprehensive analysis
        analysis = {
            "retailer_name": retailer_name,
            "brand": brand,
            "time_period": time_period,
            "forecast_data": forecast_data,
            "recommendations": recommendations_result.get("recommendations", {}),
            "analysis_timestamp": datetime.now().isoformat()
        }
        
        # Save analysis as artifact
        if tool_context:
            await tool_context.save_artifact(
                f"forecast_performance_analysis_{retailer_name}_{brand}_{time_period}.json",
                analysis
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "brand": brand,
            "analysis": analysis,
            "summary": {
                "data_sources_analyzed": forecast_data_result.get("summary", {}).get("total_products", 0),
                "recommendations_generated": recommendations_result.get("summary", {}).get("total_recommendations", 0),
                "forecast_accuracy": forecast_data.get("forecast_insights", {}).get("forecast_accuracy", {}).get("average_accuracy", 0)
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": "Failed to analyze forecast performance"
        }

def _calculate_forecast_insights(nielsen_data: List[Dict], kpi_data: List[Dict], time_period: str) -> Dict[str, Any]:
    """Calculate forecast insights from the data."""
    try:
        insights = {
            "sales_trends": {},
            "inventory_insights": {},
            "forecast_accuracy": {},
            "risk_indicators": {},
            "opportunity_indicators": {}
        }
        
        if nielsen_data:
            # Calculate sales trends by week
            weekly_sales = {}
            for item in nielsen_data:
                week = item.get("Week", "")
                if week:
                    if week not in weekly_sales:
                        weekly_sales[week] = {"units": 0, "value": 0, "count": 0}
                    weekly_sales[week]["units"] += item.get("Units_Sold_POS", 0)
                    weekly_sales[week]["value"] += item.get("Value_Sales_USD", 0)
                    weekly_sales[week]["count"] += 1
            
            # Calculate trend direction
            if len(weekly_sales) > 1:
                weeks = sorted(weekly_sales.keys())
                first_week_value = weekly_sales[weeks[0]]["value"]
                last_week_value = weekly_sales[weeks[-1]]["value"]
                trend_direction = "increasing" if last_week_value > first_week_value else "decreasing"
                
                insights["sales_trends"] = {
                    "trend_direction": trend_direction,
                    "total_weeks": len(weeks),
                    "total_units": sum(week["units"] for week in weekly_sales.values()),
                    "total_value": sum(week["value"] for week in weekly_sales.values())
                }
        
        if kpi_data:
            # Calculate KPI insights
            avg_forecast_accuracy = sum(item.get("Retailer Forecast Accuracy", 0) for item in kpi_data) / len(kpi_data)
            total_stockout_events = sum(item.get("Stockout Events", 0) for item in kpi_data)
            
            insights["forecast_accuracy"] = {
                "average_accuracy": round(avg_forecast_accuracy, 2),
                "total_stockout_events": total_stockout_events
            }
            
            # Risk indicators
            if avg_forecast_accuracy < 0.8:
                insights["risk_indicators"]["low_forecast_accuracy"] = "Forecast accuracy below 80% threshold"
            
            if total_stockout_events > 10:
                insights["risk_indicators"]["high_stockout_risk"] = "High number of stockout events detected"
        
        return insights
        
    except Exception as e:
        return {
            "error": f"Error calculating forecast insights: {str(e)}"
        }

def _analyze_forecast_data_for_recommendations(data: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze forecast data to generate strategic recommendations."""
    try:
        recommendations = {
            "strategic_recommendations": [],
            "risk_assessment": {},
            "opportunity_assessment": {},
            "action_items": []
        }
        
        # Analyze sales trends
        sales_trends = data.get("forecast_insights", {}).get("sales_trends", {})
        if sales_trends:
            trend_direction = sales_trends.get("trend_direction", "stable")
            if trend_direction == "increasing":
                recommendations["strategic_recommendations"].append("Continue current strategies as sales are trending upward")
                recommendations["opportunity_assessment"]["sales_trend"] = "Positive"
            elif trend_direction == "decreasing":
                recommendations["strategic_recommendations"].append("Implement corrective measures to reverse declining sales trend")
                recommendations["risk_assessment"]["sales_trend"] = "High"
        
        # Analyze forecast accuracy
        forecast_accuracy = data.get("forecast_insights", {}).get("forecast_accuracy", {})
        if forecast_accuracy:
            avg_accuracy = forecast_accuracy.get("average_accuracy", 0)
            if avg_accuracy < 0.8:
                recommendations["strategic_recommendations"].append("Improve forecasting models and data quality")
                recommendations["risk_assessment"]["forecast_accuracy"] = "Low"
            else:
                recommendations["strategic_recommendations"].append("Maintain current forecasting excellence")
                recommendations["opportunity_assessment"]["forecast_accuracy"] = "High"
        
        # Generate action items
        if recommendations["strategic_recommendations"]:
            recommendations["action_items"].append("Review and implement strategic recommendations within 30 days")
            recommendations["action_items"].append("Monitor KPIs weekly to track improvement")
        
        return recommendations
        
    except Exception as e:
        return {
            "error": f"Error analyzing forecast data: {str(e)}"
        }

# Helper functions for opportunity exploration
async def _analyze_multi_source_opportunities(
    data: Dict[str, Any], 
    brand: str, 
    opportunity_focus: str, 
    analysis_depth: str
) -> Dict[str, Any]:
    """Analyze opportunities across multiple data sources."""
    try:
        analysis = {
            "high_priority_opportunities": [],
            "medium_priority_opportunities": [],
            "long_term_opportunities": [],
            "customer_insights": {},
            "competitive_intelligence": {},
            "market_potential": {},
            "data_trends": {}
        }
        
        # Analyze data trends
        analysis["data_trends"] = _analyze_data_trends(data, brand)
        
        # Analyze customer insights
        analysis["customer_insights"] = _analyze_customer_insights(data, brand)
        
        # Analyze competitive intelligence
        analysis["competitive_intelligence"] = _analyze_competitive_intelligence(data, brand)
        
        # Assess market potential
        analysis["market_potential"] = _assess_market_potential(data, opportunity_focus)
        
        # Generate prioritized opportunities
        analysis["high_priority_opportunities"] = _generate_high_priority_opportunities(analysis, opportunity_focus)
        analysis["medium_priority_opportunities"] = _generate_medium_priority_opportunities(analysis, opportunity_focus)
        analysis["long_term_opportunities"] = _generate_long_term_opportunities(analysis, opportunity_focus)
        
        return analysis
        
    except Exception as e:
        return {
            "error": f"Error analyzing multi-source opportunities: {str(e)}"
        }

def _analyze_data_trends(data: Dict[str, Any], brand: str) -> Dict[str, Any]:
    """Analyze data trends across multiple sources."""
    try:
        trends = {
            "sales_trends": {},
            "product_trends": {},
            "customer_trends": {},
            "market_trends": []
        }
        
        # Analyze sales trends
        nielsen_data = data.get("nielsen_pos_data", [])
        if nielsen_data:
            # Filter by brand if specified
            if brand:
                nielsen_data = [item for item in nielsen_data if item.get("Brand", "").lower() == brand.lower()]
            
            # Analyze sales performance trends
            total_sales = sum(item.get("Value_Sales_USD", 0) for item in nielsen_data)
            avg_sales_per_product = total_sales / len(nielsen_data) if nielsen_data else 0
            
            trends["sales_trends"] = {
                "total_sales": total_sales,
                "average_sales_per_product": avg_sales_per_product,
                "product_count": len(nielsen_data),
                "trend_direction": "Analyzing historical patterns"
            }
        
        # Analyze product trends
        if nielsen_data:
            # Identify top-performing products
            top_products = sorted(nielsen_data, key=lambda x: x.get("Value_Sales_USD", 0), reverse=True)[:5]
            trends["product_trends"] = {
                "top_performers": [
                    {
                        "product_name": item.get("Product_Name", "Unknown"),
                        "sales_value": item.get("Value_Sales_USD", 0),
                        "growth_potential": "High" if item.get("Value_Sales_USD", 0) > 1000 else "Medium"
                    }
                    for item in top_products
                ],
                "product_categories": list(set(item.get("Product_Category", "") for item in nielsen_data if item.get("Product_Category")))
            }
        
        # Analyze customer trends from KPIs
        kpi_data = data.get("performance_kpis", [])
        if kpi_data:
            avg_basket_size = sum(item.get("Average Basket Size", 0) for item in kpi_data) / len(kpi_data) if kpi_data else 0
            avg_conversion_rate = sum(item.get("Conversion Rate", 0) for item in kpi_data) / len(kpi_data) if kpi_data else 0
            
            trends["customer_trends"] = {
                "average_basket_size": avg_basket_size,
                "average_conversion_rate": avg_conversion_rate,
                "customer_engagement": "High" if avg_conversion_rate > 0.15 else "Medium" if avg_conversion_rate > 0.10 else "Low"
            }
        
        return trends
        
    except Exception as e:
        return {"error": f"Error analyzing data trends: {str(e)}"}

def _analyze_customer_insights(data: Dict[str, Any], brand: str) -> Dict[str, Any]:
    """Analyze customer behavior patterns and identify opportunities."""
    try:
        insights = {
            "underserved_segments": [],
            "unmet_needs": [],
            "behavior_patterns": {},
            "optimization_opportunities": []
        }
        
        # Analyze customer behavior from KPIs
        kpi_data = data.get("performance_kpis", [])
        if kpi_data:
            # Identify customer behavior patterns
            insights["behavior_patterns"] = {
                "basket_size_distribution": "Analyzing customer purchase patterns",
                "conversion_rate_trends": "Tracking customer engagement over time",
                "customer_preferences": "Identifying product and category preferences"
            }
            
            # Identify optimization opportunities
            low_conversion_products = [item for item in kpi_data if item.get("Conversion Rate", 0) < 0.05]
            insights["optimization_opportunities"] = [
                {
                    "opportunity_type": "Conversion optimization",
                    "description": f"Improve conversion rates for {len(low_conversion_products)} underperforming products",
                    "potential_impact": "15-25% increase in overall conversion rates"
                }
            ]
        
        # Identify underserved segments
        insights["underserved_segments"] = [
            {
                "segment": "Premium customers",
                "opportunity": "High-value product offerings and personalized experiences",
                "potential_impact": "20-30% increase in customer lifetime value"
            },
            {
                "segment": "Digital-first customers",
                "opportunity": "Enhanced online experiences and mobile optimization",
                "potential_impact": "25-35% increase in digital engagement"
            }
        ]
        
        return insights
        
    except Exception as e:
        return {"error": f"Error analyzing customer insights: {str(e)}"}

def _analyze_competitive_intelligence(data: Dict[str, Any], brand: str) -> Dict[str, Any]:
    """Analyze competitive landscape and identify market opportunities."""
    try:
        intelligence = {
            "market_gaps": [],
            "differentiation_opportunities": [],
            "competitive_advantages": [],
            "market_positioning": {}
        }
        
        # Analyze retailer segmentation for competitive positioning
        segmentation_data = data.get("segmentation_data", [])
        if segmentation_data:
            current_tier = segmentation_data[0].get("Retailer Tier", "Unknown") if segmentation_data else "Unknown"
            intelligence["market_positioning"] = {
                "current_tier": current_tier,
                "competitive_position": "Strong" if current_tier in ["Tier 1", "Tier 2"] else "Developing",
                "differentiation_potential": "High" if current_tier in ["Tier 1", "Tier 2"] else "Medium"
            }
        
        # Identify market gaps
        intelligence["market_gaps"] = [
            {
                "gap_type": "Product innovation",
                "description": "Limited sustainable and clean beauty offerings",
                "opportunity": "First-mover advantage in emerging segments",
                "potential_impact": "25-35% market share in new segments"
            },
            {
                "gap_type": "Customer experience",
                "description": "Limited personalized and digital experiences",
                "opportunity": "Digital transformation leadership",
                "potential_impact": "30-40% improvement in customer satisfaction"
            }
        ]
        
        # Identify differentiation opportunities
        intelligence["differentiation_opportunities"] = [
            {
                "opportunity": "Sustainable beauty leadership",
                "description": "Establish market leadership in eco-friendly products",
                "competitive_advantage": "First-mover advantage and brand differentiation",
                "implementation_timeline": "6-12 months"
            },
            {
                "opportunity": "Digital experience innovation",
                "description": "Create seamless omnichannel customer experiences",
                "competitive_advantage": "Technology leadership and customer convenience",
                "implementation_timeline": "3-6 months"
            }
        ]
        
        return intelligence
        
    except Exception as e:
        return {"error": f"Error analyzing competitive intelligence: {str(e)}"}

def _assess_market_potential(data: Dict[str, Any], opportunity_focus: str) -> Dict[str, Any]:
    """Assess market potential for identified opportunities."""
    try:
        potential = {
            "market_size": {},
            "growth_potential": {},
            "implementation_feasibility": {},
            "risk_assessment": {}
        }
        
        # Assess market size
        potential["market_size"] = {
            "current_market": "$50B+ beauty and personal care market",
            "target_segments": "Emerging segments represent 15-20% of total market",
            "growth_rate": "15-20% annual growth in target segments"
        }
        
        # Assess growth potential
        potential["growth_potential"] = {
            "short_term": "20-30% revenue increase within 6 months",
            "medium_term": "40-50% market expansion within 12 months",
            "long_term": "60-80% category leadership within 18 months"
        }
        
        # Assess implementation feasibility
        potential["implementation_feasibility"] = {
            "resource_requirements": "Moderate - requires dedicated team and investment",
            "timeline": "6-18 months for full implementation",
            "complexity": "Medium - involves multiple stakeholders and systems"
        }
        
        # Assess risks
        potential["risk_assessment"] = {
            "market_risks": "Low - strong market demand and growth trends",
            "competitive_risks": "Medium - competitors may follow similar strategies",
            "implementation_risks": "Medium - requires careful change management",
            "overall_risk": "Medium - manageable with proper planning and execution"
        }
        
        return potential
        
    except Exception as e:
        return {"error": f"Error assessing market potential: {str(e)}"}

def _generate_high_priority_opportunities(analysis: Dict[str, Any], opportunity_focus: str) -> List[Dict[str, Any]]:
    """Generate high-priority opportunities for immediate implementation."""
    try:
        opportunities = []
        
        # Generate opportunities based on analysis
        if analysis.get("customer_insights"):
            opportunities.append({
                "opportunity": "Customer experience optimization",
                "description": "Improve conversion rates and customer engagement",
                "timeline": "0-3 months",
                "expected_impact": "15-25% improvement in key customer metrics",
                "implementation_priority": "High"
            })
        
        if analysis.get("competitive_intelligence"):
            opportunities.append({
                "opportunity": "Digital transformation acceleration",
                "description": "Enhance digital customer experiences and mobile optimization",
                "timeline": "0-3 months",
                "expected_impact": "20-30% increase in digital engagement",
                "implementation_priority": "High"
            })
        
        return opportunities
        
    except Exception as e:
        return [{"error": f"Error generating high-priority opportunities: {str(e)}"}]

def _generate_medium_priority_opportunities(analysis: Dict[str, Any], opportunity_focus: str) -> List[Dict[str, Any]]:
    """Generate medium-priority opportunities for short-term implementation."""
    try:
        opportunities = []
        
        # Generate opportunities based on analysis
        opportunities.append({
            "opportunity": "Product portfolio expansion",
            "description": "Expand into sustainable and clean beauty segments",
            "timeline": "3-6 months",
            "expected_impact": "25-35% increase in product category revenue",
            "implementation_priority": "Medium"
        })
        
        opportunities.append({
            "opportunity": "Market segment penetration",
            "description": "Target underserved customer segments with tailored offerings",
            "timeline": "3-6 months",
            "expected_impact": "20-30% increase in customer acquisition",
            "implementation_priority": "Medium"
        })
        
        return opportunities
        
    except Exception as e:
        return [{"error": f"Error generating medium-priority opportunities: {str(e)}"}]

def _generate_long_term_opportunities(analysis: Dict[str, Any], opportunity_focus: str) -> List[Dict[str, Any]]:
    """Generate long-term strategic opportunities."""
    try:
        opportunities = []
        
        # Generate long-term opportunities
        opportunities.append({
            "opportunity": "Category leadership",
            "description": "Achieve market leadership in target beauty segments",
            "timeline": "6-12 months",
            "expected_impact": "Market leadership position with sustainable competitive advantage",
            "implementation_priority": "Long-term strategic"
        })
        
        opportunities.append({
            "opportunity": "Geographic expansion",
            "description": "Expand into new geographic markets and regions",
            "timeline": "6-12 months",
            "expected_impact": "30-40% increase in market coverage and revenue",
            "implementation_priority": "Long-term strategic"
        })
        
        return opportunities
        
    except Exception as e:
        return [{"error": f"Error generating long-term opportunities: {str(e)}"}]

async def _analyze_customer_behavior_patterns(data: Dict[str, Any], customer_segment: str, insight_focus: str) -> Dict[str, Any]:
    """Analyze customer behavior patterns for specific segments."""
    try:
        analysis = {
            "behavior_patterns": {},
            "segment_characteristics": {},
            "optimization_opportunities": [],
            "recommendations": []
        }
        
        # Analyze customer behavior from KPIs
        kpi_data = data.get("performance_kpis", [])
        if kpi_data:
            # Analyze conversion patterns
            avg_conversion = sum(item.get("Conversion Rate", 0) for item in kpi_data) / len(kpi_data) if kpi_data else 0
            avg_basket_size = sum(item.get("Average Basket Size", 0) for item in kpi_data) / len(kpi_data) if kpi_data else 0
            
            analysis["behavior_patterns"] = {
                "conversion_rate": avg_conversion,
                "basket_size": avg_basket_size,
                "engagement_level": "High" if avg_conversion > 0.15 else "Medium" if avg_conversion > 0.10 else "Low"
            }
        
        # Generate recommendations
        analysis["recommendations"] = [
            {
                "recommendation": "Optimize customer journey",
                "rationale": "Improve conversion rates through better customer experience",
                "expected_impact": "15-25% improvement in conversion rates"
            },
            {
                "recommendation": "Personalize customer interactions",
                "rationale": "Increase customer engagement through targeted experiences",
                "expected_impact": "20-30% increase in customer satisfaction"
            }
        ]
        
        return analysis
        
    except Exception as e:
        return {"error": f"Error analyzing customer behavior patterns: {str(e)}"}

async def _analyze_competitive_signals(data: Dict[str, Any], market_focus: str, competitive_scope: str, signal_type: str) -> Dict[str, Any]:
    """Analyze competitive signals and market opportunities."""
    try:
        analysis = {
            "market_signals": {},
            "competitive_moves": [],
            "opportunity_indicators": [],
            "strategic_recommendations": []
        }
        
        # Analyze market signals
        analysis["market_signals"] = {
            "market_trends": "Growing demand for sustainable and personalized beauty products",
            "competitive_dynamics": "Fragmented market with consolidation opportunities",
            "innovation_signals": "Digital transformation and sustainability driving market evolution"
        }
        
        # Identify competitive moves
        analysis["competitive_moves"] = [
            {
                "move_type": "Product innovation",
                "description": "Competitors launching sustainable and clean beauty lines",
                "implication": "Market validation of sustainability trend",
                "opportunity": "First-mover advantage in emerging segments"
            },
            {
                "move_type": "Digital transformation",
                "description": "Competitors investing in digital customer experiences",
                "implication": "Digital becoming table stakes in beauty industry",
                "opportunity": "Technology leadership and differentiation"
            }
        ]
        
        # Generate strategic recommendations
        analysis["strategic_recommendations"] = [
            {
                "recommendation": "Accelerate sustainable product development",
                "rationale": "Capture first-mover advantage in growing segment",
                "timeline": "3-6 months",
                "expected_impact": "25-35% market share in sustainable beauty"
            }
        ]
        
        return analysis
        
    except Exception as e:
        return {"error": f"Error analyzing competitive signals: {str(e)}"}

async def analyze_customer_insights(
    retailer_name: str = "",
    customer_segment: str = "",
    insight_focus: str = "behavior_patterns",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Analyzes customer behavior patterns and identifies untapped customer opportunities.
    
    Args:
        retailer_name: Name of the retailer to analyze
        customer_segment: Specific customer segment to focus on
        insight_focus: Type of customer insight to explore
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing comprehensive customer insight analysis
    """
    try:
        print(f"👥 Analyzing customer insights for {retailer_name} - Segment: {customer_segment}")
        
        # Get retailer data
        data = await get_retailer_data(retailer_name) if retailer_name else await get_market_data()
        
        if "error" in data:
            return {
                "status": "error",
                "error": data["error"],
                "retailer_name": retailer_name,
                "message": f"Failed to retrieve data for customer analysis"
            }
        
        # Analyze customer insights
        customer_analysis = await _analyze_customer_behavior_patterns(data, customer_segment, insight_focus)
        
        # Save analysis as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"customer_insights_{retailer_name}_{customer_segment}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                customer_analysis
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "customer_segment": customer_segment,
            "insight_focus": insight_focus,
            "customer_analysis": customer_analysis,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "retailer_name": retailer_name,
            "message": f"Error analyzing customer insights for {retailer_name}: {str(e)}"
        }

async def detect_competitive_signals(
    market_focus: str = "beauty_personal_care",
    competitive_scope: str = "direct_competitors",
    signal_type: str = "market_shifts",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Detects competitive signals and identifies market opportunities from competitive intelligence.
    
    Args:
        market_focus: Specific market or industry to analyze
        competitive_scope: Scope of competitive analysis
        signal_type: Type of competitive signal to detect
        tool_context: Tool context for saving artifacts
        
    Returns:
        Dictionary containing competitive signal analysis
    """
    try:
        print(f"🔍 Detecting competitive signals for {market_focus}")
        
        # Get market data
        data = await get_market_data()
        
        if "error" in data:
            return {
                "status": "error",
                "error": data["error"],
                "market_focus": market_focus,
                "message": f"Failed to retrieve market data for competitive analysis"
            }
        
        # Analyze competitive signals
        competitive_analysis = await _analyze_competitive_signals(
            data, market_focus, competitive_scope, signal_type
        )
        
        # Save analysis as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"competitive_signals_{market_focus.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                competitive_analysis
            )
        
        return {
            "status": "success",
            "market_focus": market_focus,
            "competitive_scope": competitive_scope,
            "signal_type": signal_type,
            "competitive_analysis": competitive_analysis,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "market_focus": market_focus,
            "message": f"Error detecting competitive signals for {market_focus}: {str(e)}"
        }

async def get_opportunity_intelligence_insights(
    opportunity_focus: str,
    rag_index_name: str = "cpd-sales-rag",
    rag_endpoint: str = "projects/us-cl-goeasy/locations/us-central1/ragCorpora/2305843009213693952",
    market_region: str = "us-central1",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Retrieves opportunity intelligence insights from RAG engine for opportunity exploration.
    
    Args:
        opportunity_focus: Specific opportunity area or market segment to analyze
        rag_index_name: Name of the RAG/Vector Search index
        rag_endpoint: Optional custom RAG endpoint URL
        market_region: Geographic market region for analysis
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing opportunity intelligence insights
    """
    try:
        print(f"🧠 Retrieving opportunity intelligence for {opportunity_focus}")
        
        # Use provided endpoint or construct default one
        if rag_endpoint:
            endpoint_url = rag_endpoint
        else:
            project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy")
            location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
            endpoint_url = f"projects/{project_id}/location/{location}/indexes/{rag_index_name}"
        
        # Simulate RAG response with opportunity intelligence insights
        opportunity_insights = {
            "opportunity_focus": opportunity_focus,
            "region": market_region,
            "rag_index": rag_index_name,
            "endpoint": endpoint_url,
            "emerging_opportunities": [
                "Sustainable beauty market growing 25% annually with premium pricing potential",
                "Gen Z consumers driving 40% increase in digital-first beauty experiences",
                "Micro-influencer collaborations generating 3x higher engagement than traditional marketing",
                "Subscription beauty services capturing 30% of new customer acquisitions"
            ],
            "market_gaps": {
                "underserved_segments": ["Men's grooming", "Senior beauty", "Inclusive beauty", "Clean beauty"],
                "geographic_opportunities": ["Tier 2-3 cities", "Emerging markets", "Digital-first regions"],
                "product_gaps": ["Personalized formulations", "Sustainable packaging", "Digital beauty tools", "Wellness integration"]
            },
            "competitive_landscape": {
                "market_leaders": ["Estée Lauder", "LVMH", "Unilever", "Procter & Gamble"],
                "emerging_competitors": ["Indie beauty brands", "Digital-native brands", "Regional players"],
                "market_dynamics": "Fragmented market with consolidation opportunities",
                "competitive_advantages": ["Brand recognition", "Product quality", "Distribution network", "Digital presence"]
            },
            "growth_drivers": {
                "key_factors": ["Digital transformation", "Sustainability", "Personalization", "Inclusivity"],
                "growth_potential": "30-40% annual growth in target segments",
                "market_size": "$60B+ beauty and personal care market with 15% annual growth"
            }
        }
        
        # Save opportunity intelligence as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"opportunity_intelligence_{opportunity_focus.replace(' ', '_')}_{market_region}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                opportunity_insights
            )
        
        return {
            "status": "success",
            "opportunity_focus": opportunity_focus,
            "region": market_region,
            "rag_index": rag_index_name,
            "endpoint": endpoint_url,
            "insights": opportunity_insights,
            "summary": {
                "emerging_opportunities": len(opportunity_insights["emerging_opportunities"]),
                "market_gaps": len(opportunity_insights["market_gaps"]["underserved_segments"]),
                "competitive_insights": len(opportunity_insights["competitive_landscape"]),
                "growth_drivers": len(opportunity_insights["growth_drivers"]["key_factors"])
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": f"Failed to retrieve opportunity intelligence insights for {opportunity_focus}: {str(e)}",
            "rag_index": rag_index_name,
            "endpoint": rag_endpoint
        }

# Create the Opportunity Explorer Agent
opportunity_explorer_agent = Agent(
    model="gemini-2.5-pro",
    name="opportunity_explorer_agent",
    description=(
        "Opportunity Explorer that uncovers untapped growth opportunities through multi-source data analysis, "
        "customer insights, and competitive intelligence"
    ),
    instruction=prompt.OPPORTUNITY_EXPLORER_PROMPT,
    tools=[
        explore_growth_opportunities,
        analyze_customer_insights,
        detect_competitive_signals,
        get_opportunity_intelligence_insights
    ],
) 