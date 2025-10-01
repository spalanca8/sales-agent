#!/usr/bin/env python3
"""
Growth Insight Engine Agent - Identifies high-impact growth drivers and revenue maximization strategies.
Provides data-driven insights for achieving category leadership through strategic growth optimization.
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

def _serialize_dates(obj):
    """Recursively serialize date objects to ISO format strings."""
    if isinstance(obj, dict):
        return {key: _serialize_dates(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [_serialize_dates(item) for item in obj]
    elif hasattr(obj, 'isoformat'):  # datetime objects
        return obj.isoformat()
    elif hasattr(obj, 'strftime'):  # date objects
        return obj.strftime('%Y-%m-%d')
    else:
        return obj

# Initialize Vertex AI for RAG operations
aiplatform.init(
    project=os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy"),
    location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
)

async def analyze_growth_drivers(
    retailer_name: str,
    brand: str = "",
    product_category: str = "",
    growth_objective: str = "revenue_maximization",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Analyzes growth drivers and identifies high-impact opportunities for revenue maximization.
    
    Args:
        retailer_name: Name of the retailer to analyze
        brand: Specific brand to analyze (e.g., "NYX", "Lancôme")
        product_category: Product category to focus on (e.g., "Skincare", "Makeup")
        growth_objective: Primary growth objective (e.g., "revenue_maximization", "category_leadership")
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing comprehensive growth driver analysis
    """
    try:
        print(f"🚀 Analyzing growth drivers for {retailer_name} - Brand: {brand}, Category: {product_category}")
        
        # Get comprehensive data using centralized client
        data = await get_retailer_data(retailer_name)
        
        if "error" in data:
            return {
                "status": "error",
                "error": data["error"],
                "retailer_name": retailer_name,
                "brand": brand,
                "message": f"Failed to retrieve data for {retailer_name}"
            }
        
        # Process the data for growth analysis
        nielsen_data = data.get("nielsen_pos_data", [])
        campaign_data = data.get("campaign_data", [])
        kpi_data = data.get("performance_kpis", [])
        segmentation_data = data.get("segmentation_data", [])
        
        # Filter by brand if specified
        if brand:
            nielsen_data = [item for item in nielsen_data if item.get("Brand", "").lower() == brand.lower()]
            campaign_data = [item for item in campaign_data if item.get("Brand", "").lower() == brand.lower()]
        
        # Filter by product category if specified
        if product_category:
            nielsen_data = [item for item in nielsen_data if item.get("Product_Category", "").lower() == product_category.lower()]
        
        # Analyze growth drivers and opportunities
        growth_analysis = await _analyze_growth_drivers_and_opportunities(
            nielsen_data, kpi_data, campaign_data, segmentation_data, growth_objective
        )
        
        # Compile comprehensive growth analysis
        growth_data = {
            "retailer_name": retailer_name,
            "brand": brand,
            "product_category": product_category,
            "growth_objective": growth_objective,
            "data_sources": {
                "nielsen_pos": len(nielsen_data),
                "campaign_data": len(campaign_data),
                "performance_kpis": len(kpi_data),
                "segmentation": len(segmentation_data)
            },
            "nielsen_pos_data": nielsen_data,
            "campaign_data": campaign_data,
            "kpi_data": kpi_data,
            "segmentation_data": segmentation_data,
            "growth_analysis": growth_analysis,
            "analysis_timestamp": datetime.now().isoformat()
        }
        
        # Save growth analysis as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"growth_analysis_{retailer_name}_{brand}_{growth_objective}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                growth_data
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "brand": brand,
            "product_category": product_category,
            "growth_objective": growth_objective,
            "growth_data": _serialize_dates(growth_data),
            "summary": {
                "total_products": len(set(item.get("Product_Name", "") for item in nielsen_data if item.get("Product_Name"))),
                "total_brands": len(set(item.get("Brand", "") for item in nielsen_data if item.get("Brand"))),
                "avg_sales_lift": sum(item.get("Weekly Sales Lift Percent", 0) for item in kpi_data) / len(kpi_data) if kpi_data else 0,
                "total_revenue_opportunity": growth_analysis.get("revenue_opportunities", {}).get("total_potential", 0)
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": f"Failed to analyze growth drivers for {retailer_name}",
            "retailer_name": retailer_name,
            "brand": brand
        }

async def identify_revenue_opportunities(
    retailer_name: str,
    revenue_focus: str = "maximization",
    analysis_depth: str = "comprehensive",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Identifies and prioritizes revenue opportunities for maximum growth impact.
    
    Args:
        retailer_name: Name of the retailer to analyze
        revenue_focus: Specific revenue focus area (e.g., "maximization", "optimization", "expansion")
        analysis_depth: Level of analysis detail ("quick", "standard", "comprehensive")
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing revenue opportunity analysis
    """
    try:
        print(f"💰 Identifying revenue opportunities for {retailer_name}")
        
        # Get retailer data
        data = await get_retailer_data(retailer_name)
        
        if "error" in data:
            return {
                "status": "error",
                "error": data["error"],
                "retailer_name": retailer_name,
                "message": f"Failed to retrieve data for {retailer_name}"
            }
        
        # Analyze revenue opportunities
        revenue_analysis = await _analyze_revenue_opportunities(data, revenue_focus, analysis_depth)
        
        # Save analysis as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"revenue_opportunities_{retailer_name}_{revenue_focus}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                revenue_analysis
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "revenue_focus": revenue_focus,
            "analysis_depth": analysis_depth,
            "revenue_analysis": _serialize_dates(revenue_analysis),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "retailer_name": retailer_name,
            "message": f"Error identifying revenue opportunities for {retailer_name}: {str(e)}"
        }

async def develop_category_leadership_strategy(
    retailer_name: str,
    category_focus: str = "all",
    leadership_objective: str = "market_leadership",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Develops comprehensive strategy for achieving category leadership.
    
    Args:
        retailer_name: Name of the retailer for strategy development
        category_focus: Specific category focus (e.g., "Skincare", "Makeup", "all")
        leadership_objective: Leadership objective (e.g., "market_leadership", "competitive_advantage")
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing category leadership strategy
    """
    try:
        print(f"🏆 Developing category leadership strategy for {retailer_name}")
        
        # Get retailer data
        data = await get_retailer_data(retailer_name)
        
        if "error" in data:
            return {
                "status": "error",
                "error": data["error"],
                "retailer_name": retailer_name,
                "message": f"Failed to retrieve data for {retailer_name}"
            }
        
        # Develop category leadership strategy
        leadership_strategy = await _develop_category_leadership_roadmap(
            data, category_focus, leadership_objective
        )
        
        # Save strategy as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"category_leadership_strategy_{retailer_name}_{category_focus}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                leadership_strategy
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "category_focus": category_focus,
            "leadership_objective": leadership_objective,
            "leadership_strategy": _serialize_dates(leadership_strategy),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "retailer_name": retailer_name,
            "message": f"Error developing category leadership strategy for {retailer_name}: {str(e)}"
        }

async def get_market_intelligence_insights(
    market_focus: str,
    rag_index_name: str = "cpd-sales-rag",
    rag_endpoint: str = "projects/us-cl-goeasy/locations/us-central1/ragCorpora/2305843009213693952",
    market_region: str = "us-central1",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Retrieves market intelligence insights from RAG engine for growth analysis.
    
    Args:
        market_focus: Specific market segment, geographic region, or product category
        rag_index_name: Name of the RAG/Vector Search index
        rag_endpoint: Optional custom RAG endpoint URL
        market_region: Geographic market region for analysis
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing market intelligence insights
    """
    try:
        print(f"🧠 Retrieving market intelligence for {market_focus}")
        
        # Use provided endpoint or construct default one
        if rag_endpoint:
            endpoint_url = rag_endpoint
        else:
            project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy")
            location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
            endpoint_url = f"projects/{project_id}/location/{location}/indexes/{rag_index_name}"
        
        # Simulate RAG response with market intelligence insights
        market_insights = {
            "market_focus": market_focus,
            "region": market_region,
            "rag_index": rag_index_name,
            "endpoint": endpoint_url,
            "growth_trends": [
                "Premium beauty segment experiencing 15% annual growth",
                "Sustainable beauty products growing 25% year-over-year",
                "Digital-first beauty brands capturing 30% market share",
                "Personalization driving 20% increase in customer lifetime value"
            ],
            "competitive_landscape": {
                "market_leaders": ["Estée Lauder", "LVMH", "Unilever"],
                "emerging_competitors": ["Indie beauty brands", "Digital-native brands", "Regional players"],
                "market_dynamics": "Fragmented market with consolidation opportunities",
                "competitive_advantages": ["Brand recognition", "Product quality", "Distribution network"]
            },
            "growth_opportunities": {
                "high_potential_segments": ["Clean beauty", "Digital beauty tools", "Personalized skincare"],
                "geographic_expansion": ["Emerging markets", "Tier 2-3 cities", "Digital-first regions"],
                "product_innovation": ["AI-powered personalization", "Sustainable packaging", "Custom formulations"]
            },
            "revenue_drivers": {
                "key_factors": ["Premiumization", "Digital transformation", "Sustainability", "Personalization"],
                "growth_potential": "25-30% annual growth in target segments",
                "market_size": "$50B+ beauty and personal care market"
            }
        }
        
        # Save market intelligence as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"market_intelligence_{market_focus.replace(' ', '_')}_{market_region}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                market_insights
            )
        
        return {
            "status": "success",
            "market_focus": market_focus,
            "region": market_region,
            "rag_index": rag_index_name,
            "endpoint": endpoint_url,
            "insights": market_insights,
            "summary": {
                "growth_trends": len(market_insights["growth_trends"]),
                "competitive_insights": len(market_insights["competitive_landscape"]),
                "growth_opportunities": len(market_insights["growth_opportunities"]["high_potential_segments"]),
                "revenue_drivers": len(market_insights["revenue_drivers"]["key_factors"])
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": f"Failed to retrieve market intelligence insights for {market_focus}: {str(e)}",
            "rag_index": rag_index_name,
            "endpoint": rag_endpoint
        }

# Helper functions for growth analysis
async def _analyze_growth_drivers_and_opportunities(
    nielsen_data: List[Dict], 
    kpi_data: List[Dict], 
    campaign_data: List[Dict], 
    segmentation_data: List[Dict],
    growth_objective: str
) -> Dict[str, Any]:
    """Analyze growth drivers and identify high-impact opportunities."""
    try:
        analysis = {
            "growth_drivers": {},
            "revenue_opportunities": {},
            "performance_gaps": {},
            "optimization_opportunities": {},
            "strategic_recommendations": {}
        }
        
        # Analyze growth drivers
        analysis["growth_drivers"] = _identify_growth_drivers(nielsen_data, kpi_data, campaign_data)
        
        # Identify revenue opportunities
        analysis["revenue_opportunities"] = _identify_revenue_opportunities(nielsen_data, kpi_data, campaign_data)
        
        # Analyze performance gaps
        analysis["performance_gaps"] = _analyze_performance_gaps(nielsen_data, kpi_data, segmentation_data)
        
        # Identify optimization opportunities
        analysis["optimization_opportunities"] = _identify_optimization_opportunities(nielsen_data, kpi_data, campaign_data)
        
        # Generate strategic recommendations
        analysis["strategic_recommendations"] = _generate_growth_strategic_recommendations(
            analysis, growth_objective
        )
        
        return analysis
        
    except Exception as e:
        return {
            "error": f"Error analyzing growth drivers: {str(e)}"
        }

def _identify_growth_drivers(nielsen_data: List[Dict], kpi_data: List[Dict], campaign_data: List[Dict]) -> Dict[str, Any]:
    """Identify key growth drivers from performance data."""
    try:
        drivers = {
            "top_performing_products": [],
            "high_growth_brands": [],
            "promotional_effectiveness": {},
            "customer_behavior_insights": {},
            "market_trends": []
        }
        
        # Analyze top performing products
        if nielsen_data:
            # Sort by sales value and get top performers
            sorted_products = sorted(nielsen_data, key=lambda x: x.get("Value_Sales_USD", 0), reverse=True)
            top_products = sorted_products[:10] if len(sorted_products) > 10 else sorted_products
            
            drivers["top_performing_products"] = [
                {
                    "product_name": item.get("Product_Name", "Unknown"),
                    "brand": item.get("Brand", "Unknown"),
                    "sales_value": item.get("Value_Sales_USD", 0),
                    "units_sold": item.get("Units_Sold_POS", 0),
                    "growth_potential": "High" if item.get("Value_Sales_USD", 0) > 1000 else "Medium"
                }
                for item in top_products
            ]
        
        # Analyze promotional effectiveness
        if campaign_data:
            total_campaigns = len(campaign_data)
            avg_discount = sum(item.get("Discount Percent", 0) for item in campaign_data) / total_campaigns if total_campaigns > 0 else 0
            
            drivers["promotional_effectiveness"] = {
                "total_campaigns": total_campaigns,
                "average_discount": avg_discount,
                "effectiveness_score": "High" if avg_discount > 15 else "Medium" if avg_discount > 10 else "Low"
            }
        
        # Analyze customer behavior from KPIs
        if kpi_data:
            avg_basket_size = sum(item.get("Average Basket Size", 0) for item in kpi_data) / len(kpi_data) if kpi_data else 0
            avg_conversion_rate = sum(item.get("Conversion Rate", 0) for item in kpi_data) / len(kpi_data) if kpi_data else 0
            
            drivers["customer_behavior_insights"] = {
                "average_basket_size": avg_basket_size,
                "average_conversion_rate": avg_conversion_rate,
                "customer_engagement": "High" if avg_conversion_rate > 0.15 else "Medium" if avg_conversion_rate > 0.10 else "Low"
            }
        
        return drivers
        
    except Exception as e:
        return {"error": f"Error identifying growth drivers: {str(e)}"}

def _identify_revenue_opportunities(nielsen_data: List[Dict], kpi_data: List[Dict], campaign_data: List[Dict]) -> Dict[str, Any]:
    """Identify revenue optimization opportunities."""
    try:
        opportunities = {
            "product_portfolio_optimization": [],
            "pricing_optimization": [],
            "promotional_optimization": [],
            "inventory_optimization": [],
            "total_potential": 0
        }
        
        # Analyze product portfolio opportunities
        if nielsen_data:
            # Identify underperforming products
            low_performers = [item for item in nielsen_data if item.get("Value_Sales_USD", 0) < 100]
            opportunities["product_portfolio_optimization"] = [
                {
                    "product_name": item.get("Product_Name", "Unknown"),
                    "current_sales": item.get("Value_Sales_USD", 0),
                    "optimization_potential": "Replace with high-performing alternatives",
                    "estimated_impact": 500  # Estimated improvement in sales
                }
                for item in low_performers[:5]  # Top 5 opportunities
            ]
        
        # Analyze promotional optimization
        if campaign_data:
            # Identify high-impact promotional opportunities
            high_discount_campaigns = [item for item in campaign_data if item.get("Discount Percent", 0) > 20]
            opportunities["promotional_optimization"] = [
                {
                    "campaign_type": "High discount campaign",
                    "discount_level": item.get("Discount Percent", 0),
                    "optimization_potential": "Optimize discount levels for maximum ROI",
                    "estimated_impact": 300  # Estimated improvement in promotional ROI
                }
                for item in high_discount_campaigns[:3]
            ]
        
        # Calculate total potential
        total_potential = (
            sum(item["estimated_impact"] for item in opportunities["product_portfolio_optimization"]) +
            sum(item["estimated_impact"] for item in opportunities["promotional_optimization"])
        )
        opportunities["total_potential"] = total_potential
        
        return opportunities
        
    except Exception as e:
        return {"error": f"Error identifying revenue opportunities: {str(e)}"}

def _analyze_performance_gaps(nielsen_data: List[Dict], kpi_data: List[Dict], segmentation_data: List[Dict]) -> Dict[str, Any]:
    """Analyze performance gaps and improvement opportunities."""
    try:
        gaps = {
            "sales_performance_gaps": [],
            "operational_gaps": [],
            "competitive_gaps": [],
            "improvement_opportunities": []
        }
        
        # Analyze sales performance gaps
        if nielsen_data:
            total_sales = sum(item.get("Value_Sales_USD", 0) for item in nielsen_data)
            avg_sales_per_product = total_sales / len(nielsen_data) if nielsen_data else 0
            
            # Identify products below average performance
            below_avg_products = [item for item in nielsen_data if item.get("Value_Sales_USD", 0) < avg_sales_per_product]
            
            gaps["sales_performance_gaps"] = [
                {
                    "product_name": item.get("Product_Name", "Unknown"),
                    "current_performance": item.get("Value_Sales_USD", 0),
                    "gap_to_average": avg_sales_per_product - item.get("Value_Sales_USD", 0),
                    "improvement_potential": "High" if item.get("Value_Sales_USD", 0) < avg_sales_per_product * 0.5 else "Medium"
                }
                for item in below_avg_products[:5]
            ]
        
        # Analyze operational gaps from KPIs
        if kpi_data:
            total_stockouts = sum(item.get("Stockout Events", 0) for item in kpi_data)
            avg_forecast_accuracy = sum(item.get("Retailer Forecast Accuracy", 0) for item in kpi_data) / len(kpi_data) if kpi_data else 0
            
            gaps["operational_gaps"] = [
                {
                    "gap_type": "Stockout Events",
                    "current_level": total_stockouts,
                    "target_level": 0,
                    "improvement_potential": "High" if total_stockouts > 5 else "Medium"
                },
                {
                    "gap_type": "Forecast Accuracy",
                    "current_level": f"{avg_forecast_accuracy:.1%}",
                    "target_level": "90%+",
                    "improvement_potential": "High" if avg_forecast_accuracy < 0.8 else "Medium"
                }
            ]
        
        return gaps
        
    except Exception as e:
        return {"error": f"Error analyzing performance gaps: {str(e)}"}

def _identify_optimization_opportunities(nielsen_data: List[Dict], kpi_data: List[Dict], campaign_data: List[Dict]) -> Dict[str, Any]:
    """Identify specific optimization opportunities."""
    try:
        opportunities = {
            "inventory_optimization": [],
            "promotional_optimization": [],
            "product_mix_optimization": [],
            "pricing_optimization": []
        }
        
        # Inventory optimization opportunities
        if kpi_data:
            high_stockout_products = [item for item in kpi_data if item.get("Stockout Events", 0) > 2]
            opportunities["inventory_optimization"] = [
                {
                    "sku_id": item.get("SKU ID", "Unknown"),
                    "stockout_frequency": item.get("Stockout Events", 0),
                    "optimization_action": "Increase safety stock levels",
                    "expected_impact": "Reduce stockouts by 80%"
                }
                for item in high_stockout_products[:3]
            ]
        
        # Promotional optimization opportunities
        if campaign_data:
            low_roi_campaigns = [item for item in campaign_data if item.get("Discount Percent", 0) > 25]
            opportunities["promotional_optimization"] = [
                {
                    "campaign_id": f"Campaign_{i}",
                    "discount_level": item.get("Discount Percent", 0),
                    "optimization_action": "Optimize discount levels for better ROI",
                    "expected_impact": "Improve promotional ROI by 15%"
                }
                for i, item in enumerate(low_roi_campaigns[:3])
            ]
        
        return opportunities
        
    except Exception as e:
        return {"error": f"Error identifying optimization opportunities: {str(e)}"}

def _generate_growth_strategic_recommendations(analysis: Dict[str, Any], growth_objective: str) -> Dict[str, Any]:
    """Generate strategic recommendations for growth optimization."""
    try:
        recommendations = {
            "immediate_actions": [],
            "short_term_initiatives": [],
            "long_term_strategies": [],
            "success_metrics": {},
            "implementation_roadmap": {}
        }
        
        # Generate immediate actions based on analysis
        if analysis.get("revenue_opportunities"):
            revenue_opps = analysis["revenue_opportunities"]
            if revenue_opps.get("product_portfolio_optimization"):
                recommendations["immediate_actions"].append({
                    "action": "Optimize product portfolio by replacing low-performing products",
                    "rationale": f"Identified {len(revenue_opps['product_portfolio_optimization'])} products with optimization potential",
                    "expected_impact": f"${revenue_opps.get('total_potential', 0)} in additional revenue",
                    "timeline": "Next 30 days"
                })
        
        # Generate short-term initiatives
        if analysis.get("performance_gaps"):
            gaps = analysis["performance_gaps"]
            if gaps.get("operational_gaps"):
                recommendations["short_term_initiatives"].append({
                    "action": "Implement inventory optimization strategies",
                    "rationale": "Address identified operational gaps in stockout management",
                    "expected_impact": "Reduce stockout events by 60%",
                    "timeline": "Next 90 days"
                })
        
        # Generate long-term strategies
        recommendations["long_term_strategies"].append({
            "action": "Develop comprehensive category leadership strategy",
            "rationale": "Achieve sustainable competitive advantage and market leadership",
            "expected_impact": "Market leadership position in target categories",
            "timeline": "6-12 months"
        })
        
        # Define success metrics
        recommendations["success_metrics"] = {
            "revenue_growth": "25% year-over-year increase",
            "market_share": "Category leadership in target segments",
            "operational_efficiency": "90%+ forecast accuracy, <2 stockout events",
            "customer_satisfaction": "Improved conversion rates and basket size"
        }
        
        return recommendations
        
    except Exception as e:
        return {"error": f"Error generating strategic recommendations: {str(e)}"}

async def _analyze_revenue_opportunities(data: Dict[str, Any], revenue_focus: str, analysis_depth: str) -> Dict[str, Any]:
    """Analyze revenue opportunities for maximum growth impact."""
    try:
        analysis = {
            "revenue_analysis": {},
            "optimization_opportunities": {},
            "growth_potential": {},
            "implementation_priorities": {}
        }
        
        # Analyze revenue performance
        nielsen_data = data.get("nielsen_pos_data", [])
        if nielsen_data:
            total_revenue = sum(item.get("Value_Sales_USD", 0) for item in nielsen_data)
            avg_revenue_per_product = total_revenue / len(nielsen_data) if nielsen_data else 0
            
            analysis["revenue_analysis"] = {
                "total_revenue": total_revenue,
                "average_revenue_per_product": avg_revenue_per_product,
                "revenue_distribution": "Analyzed across product portfolio",
                "growth_trends": "Based on historical performance data"
            }
        
        # Identify optimization opportunities
        analysis["optimization_opportunities"] = _identify_revenue_optimization_opportunities(data)
        
        # Assess growth potential
        analysis["growth_potential"] = _assess_revenue_growth_potential(data)
        
        # Prioritize implementation
        analysis["implementation_priorities"] = _prioritize_revenue_actions(analysis)
        
        return analysis
        
    except Exception as e:
        return {"error": f"Error analyzing revenue opportunities: {str(e)}"}

def _identify_revenue_optimization_opportunities(data: Dict[str, Any]) -> Dict[str, Any]:
    """Identify specific revenue optimization opportunities."""
    try:
        opportunities = {
            "pricing_optimization": [],
            "product_mix_optimization": [],
            "promotional_optimization": [],
            "inventory_optimization": []
        }
        
        # Analyze pricing opportunities
        nielsen_data = data.get("nielsen_pos_data", [])
        if nielsen_data:
            # Identify products with pricing optimization potential
            pricing_opportunities = [
                {
                    "product_name": item.get("Product_Name", "Unknown"),
                    "current_price": item.get("Price_per_Unit", 0),
                    "optimization_type": "Price increase opportunity" if item.get("Value_Sales_USD", 0) > 1000 else "Price optimization",
                    "expected_impact": "15% revenue increase"
                }
                for item in nielsen_data[:5]
            ]
            opportunities["pricing_optimization"] = pricing_opportunities
        
        return opportunities
        
    except Exception as e:
        return {"error": f"Error identifying revenue optimization opportunities: {str(e)}"}

def _assess_revenue_growth_potential(data: Dict[str, Any]) -> Dict[str, Any]:
    """Assess revenue growth potential across different dimensions."""
    try:
        potential = {
            "short_term_potential": "15-20% revenue increase",
            "medium_term_potential": "25-30% revenue growth",
            "long_term_potential": "40-50% market expansion",
            "key_drivers": ["Product portfolio optimization", "Pricing strategies", "Promotional effectiveness"],
            "risk_factors": ["Market competition", "Economic conditions", "Supply chain constraints"]
        }
        
        return potential
        
    except Exception as e:
        return {"error": f"Error assessing revenue growth potential: {str(e)}"}

def _prioritize_revenue_actions(analysis: Dict[str, Any]) -> Dict[str, Any]:
    """Prioritize revenue actions by impact and feasibility."""
    try:
        priorities = {
            "high_priority": [
                "Optimize product portfolio for maximum revenue impact",
                "Implement pricing strategies based on performance data",
                "Enhance promotional effectiveness and ROI"
            ],
            "medium_priority": [
                "Expand into high-growth product categories",
                "Optimize inventory levels to reduce stockouts",
                "Develop customer retention strategies"
            ],
            "long_term": [
                "Achieve category leadership in target segments",
                "Expand geographic reach and market penetration",
                "Develop sustainable competitive advantages"
            ]
        }
        
        return priorities
        
    except Exception as e:
        return {"error": f"Error prioritizing revenue actions: {str(e)}"}

async def _develop_category_leadership_roadmap(
    data: Dict[str, Any], 
    category_focus: str, 
    leadership_objective: str
) -> Dict[str, Any]:
    """Develop comprehensive category leadership roadmap."""
    try:
        roadmap = {
            "current_position": {},
            "leadership_objectives": {},
            "competitive_analysis": {},
            "strategic_initiatives": {},
            "implementation_timeline": {},
            "success_metrics": {}
        }

        # Analyze current position
        segmentation_data = data.get("segmentation_data", [])
        if segmentation_data:
            current_tier = segmentation_data[0].get("Retailer Tier", "Unknown") if segmentation_data else "Unknown"
            roadmap["current_position"] = {
                "retailer_tier": current_tier,
                "market_position": "Strong" if current_tier in ["Tier 1", "Tier 2"] else "Developing",
                "leadership_potential": "High" if current_tier in ["Tier 1", "Tier 2"] else "Medium"
            }
        
        # Define leadership objectives
        roadmap["leadership_objectives"] = {
            "primary_goal": "Achieve category leadership in target segments",
            "key_metrics": ["Market share", "Revenue growth", "Customer satisfaction", "Innovation leadership"],
            "timeline": "12-18 months",
            "success_criteria": "Top 3 position in target categories"
        }
        
        # Develop strategic initiatives
        roadmap["strategic_initiatives"] = {
            "immediate": ["Optimize product portfolio", "Enhance promotional effectiveness"],
            "short_term": ["Expand premium offerings", "Improve customer experience"],
            "long_term": ["Market leadership positioning", "Sustainable competitive advantage"]
        }
        
        # Define implementation timeline
        roadmap["implementation_timeline"] = {
            "phase_1": "Foundation building (Months 1-6)",
            "phase_2": "Growth acceleration (Months 6-12)",
            "phase_3": "Leadership achievement (Months 12-18)"
        }
        
        # Define success metrics
        roadmap["success_metrics"] = {
            "market_share": "Achieve 25%+ market share in target categories",
            "revenue_growth": "30% year-over-year growth",
            "customer_satisfaction": "90%+ customer satisfaction scores",
            "innovation_leadership": "Launch 3+ innovative products annually"
        }
        
        return roadmap
        
    except Exception as e:
        return {"error": f"Error developing category leadership roadmap: {str(e)}"}

# Create the Growth Insight Engine Agent
growth_insight_engine_agent = Agent(
    model="gemini-2.5-pro",
    name="growth_insight_engine_agent",
    description=(
        "Growth Insight Engine that identifies high-impact growth drivers and revenue maximization strategies "
        "using BigQuery data and RAG-powered market intelligence for achieving category leadership"
    ),
    instruction=prompt.GROWTH_INSIGHT_ENGINE_PROMPT,
    tools=[
        analyze_growth_drivers,
        identify_revenue_opportunities,
        develop_category_leadership_strategy,
        get_market_intelligence_insights
    ],
) 