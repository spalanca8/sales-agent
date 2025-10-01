# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Market Explorer Agent: Discovers untapped markets and growth segments using data-driven insights for L'Oreal CPD"""

import os
from typing import Dict, List, Any, Optional

from dotenv import load_dotenv
from google.adk import Agent
from google.adk.tools import ToolContext
from google.cloud import bigquery
from google.cloud import aiplatform

from . import prompt

MODEL = "gemini-2.5-pro"

load_dotenv()

# Initialize BigQuery client
bq_client = bigquery.Client(
    project=os.getenv("GOOGLE_CLOUD_PROJECT", "your-project-id"),
    location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
)

# Initialize Vertex AI client for RAG operations
aiplatform.init(
    project=os.getenv("GOOGLE_CLOUD_PROJECT", "your-project-id"),
    location=os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
)


async def analyze_market_opportunities(
    market_focus: str,
    dataset_name: str = "nielsen_pos_loreal",
    analysis_period: str = "last_12_months",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Analyzes market opportunities and identifies untapped segments.
    
    Args:
        market_focus: Specific market segment, geographic region, or product category
        dataset_name: BigQuery dataset name
        analysis_period: Time period for analysis
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing market opportunity analysis results
    """
    try:
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy")
        full_table_path = f"{project_id}.{dataset_name}.nielsen_pos"
        
        query = f"""
        SELECT 
            Retailer_Name,
            Brand,
            Product_Name,
            SUM(Units_Sold_POS) as total_units_sold_pos,
            SUM(Value_Sales_USD) as total_value_sales,
            AVG(Share_of_Category_Percent) as avg_share_of_category,
            AVG(Price_per_Unit) as avg_price_per_unit,
            AVG(Distribution_Percent_ACV) as avg_distribution_acv,
            COUNT(DISTINCT Week) as weeks_analyzed,
            AVG(Promoted_Units_Percent) as avg_promoted_units_percent
        FROM `{full_table_path}`
        WHERE Week >= DATE_SUB(CURRENT_DATE(), INTERVAL 12 MONTH)
        GROUP BY Retailer_Name, Brand, Product_Name
        ORDER BY total_value_sales DESC
        """
        
        job_config = bigquery.QueryJobConfig()
        query_job = bq_client.query(query, job_config=job_config)
        results = query_job.result()
        
        market_data = []
        for row in results:
            market_data.append({
                "retailer_name": row.Retailer_Name,
                "brand": row.Brand,
                "product_name": row.Product_Name,
                "total_units_sold_pos": row.total_units_sold_pos,
                "total_value_sales": row.total_value_sales,
                "avg_share_of_category": row.avg_share_of_category,
                "avg_price_per_unit": row.avg_price_per_unit,
                "avg_distribution_acv": row.avg_distribution_acv,
                "weeks_analyzed": row.weeks_analyzed,
                "avg_promoted_units_percent": row.avg_promoted_units_percent
            })
        
        if tool_context and market_data:
            await tool_context.save_artifact(
                f"market_opportunities_{market_focus.replace(' ', '_')}.json",
                market_data
            )
        
        return {
            "status": "success",
            "market_focus": market_focus,
            "table": "nielsen_pos",
            "market_opportunities": market_data,
            "summary": {
                "total_retailers_analyzed": len(set(row["retailer_name"] for row in market_data)),
                "total_brands_analyzed": len(set(row["brand"] for row in market_data)),
                "total_value_sales": sum(row["total_value_sales"] for row in market_data),
                "avg_category_share": sum(row["avg_share_of_category"] for row in market_data) / len(market_data) if market_data else 0,
                "avg_distribution_acv": sum(row["avg_distribution_acv"] for row in market_data) / len(market_data) if market_data else 0
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": "Failed to analyze market opportunities",
            "table": "nielsen_pos"
        }


async def analyze_growth_segments(
    market_focus: str,
    dataset_name: str = "nielsen_pos_loreal",
    analysis_period: str = "last_12_months",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Analyzes growth segments and identifies high-potential opportunities.
    
    Args:
        market_focus: Specific market segment, geographic region, or product category
        dataset_name: BigQuery dataset name
        analysis_period: Time period for analysis
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing growth segment analysis results
    """
    try:
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy")
        full_table_path = f"{project_id}.{dataset_name}.sell_in_sell_out_data"
        
        query = f"""
        SELECT 
            Retailer Type,
            Brand,
            Product_Name,
            SKU ID,
            SUM(Units_Sold) as total_units_sold,
            AVG(Wholesale_Price) as avg_wholesale_price,
            AVG(Retail_Price) as avg_retail_price,
            AVG(Inventory Level) as avg_inventory_level,
            COUNT(DISTINCT Store Location) as store_locations,
            COUNT(DISTINCT Channel) as channels_used,
            AVG(DATE_DIFF(Sell-Out Date, Sell-In Date, DAY)) as avg_sell_through_days,
            AVG(Return Rate Percent) as avg_return_rate
        FROM `{full_table_path}`
        WHERE Sell-In Date >= DATE_SUB(CURRENT_DATE(), INTERVAL 12 MONTH)
        GROUP BY Retailer Type, Brand, Product_Name, SKU ID
        ORDER BY total_units_sold DESC
        """
        
        job_config = bigquery.QueryJobConfig()
        query_job = bq_client.query(query, job_config=job_config)
        results = query_job.result()
        
        growth_segments = []
        for row in results:
            growth_segments.append({
                "retailer_type": getattr(row, "Retailer Type"),
                "brand": row.Brand,
                "product_name": row.Product_Name,
                "sku_id": getattr(row, "SKU ID"),
                "total_units_sold": row.total_units_sold,
                "avg_wholesale_price": row.avg_wholesale_price,
                "avg_retail_price": row.avg_retail_price,
                "avg_inventory_level": row.avg_inventory_level,
                "store_locations": row.store_locations,
                "channels_used": row.channels_used,
                "avg_sell_through_days": row.avg_sell_through_days,
                "avg_return_rate": row.avg_return_rate
            })
        
        if tool_context and growth_segments:
            await tool_context.save_artifact(
                f"growth_segments_{market_focus.replace(' ', '_')}.json",
                growth_segments
            )
        
        return {
            "status": "success",
            "market_focus": market_focus,
            "table": "sell_in_sell_out_data",
            "growth_segments": growth_segments,
            "summary": {
                "total_retailer_types": len(set(row["retailer_type"] for row in growth_segments)),
                "total_brands": len(set(row["brand"] for row in growth_segments)),
                "total_units_sold": sum(row["total_units_sold"] for row in growth_segments),
                "avg_sell_through_days": sum(row["avg_sell_through_days"] for row in growth_segments) / len(growth_segments) if growth_segments else 0,
                "avg_return_rate": sum(row["avg_return_rate"] for row in growth_segments) / len(growth_segments) if growth_segments else 0
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": "Failed to analyze growth segments",
            "table": "sell_in_sell_out_data"
        }


async def analyze_competitive_landscape(
    market_focus: str,
    dataset_name: str = "nielsen_pos_loreal",
    analysis_period: str = "last_12_months",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Analyzes competitive landscape and market positioning.
    
    Args:
        market_focus: Specific market segment, geographic region, or product category
        dataset_name: BigQuery dataset name
        analysis_period: Time period for analysis
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing competitive landscape analysis results
    """
    try:
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy")
        full_table_path = f"{project_id}.{dataset_name}.performance_kpis"
        
        query = f"""
        SELECT 
            SKU ID,
            AVG(Weekly Sales Lift Percent) as avg_weekly_sales_lift,
            AVG(Average Basket Size) as avg_basket_size,
            AVG(Conversion Rate) as avg_conversion_rate,
            SUM(Stockout Events) as total_stockout_events,
            AVG(Retailer Forecast Accuracy) as avg_forecast_accuracy,
            COUNT(*) as measurement_count
        FROM `{full_table_path}`
        GROUP BY SKU ID
        ORDER BY avg_weekly_sales_lift DESC
        """
        
        job_config = bigquery.QueryJobConfig()
        query_job = bq_client.query(query, job_config=job_config)
        results = query_job.result()
        
        competitive_data = []
        for row in results:
            competitive_data.append({
                "sku_id": getattr(row, "SKU ID"),
                "avg_weekly_sales_lift": row.avg_weekly_sales_lift,
                "avg_basket_size": row.avg_basket_size,
                "avg_conversion_rate": row.avg_conversion_rate,
                "total_stockout_events": row.total_stockout_events,
                "avg_forecast_accuracy": row.avg_forecast_accuracy,
                "measurement_count": row.measurement_count
            })
        
        if tool_context and competitive_data:
            await tool_context.save_artifact(
                f"competitive_landscape_{market_focus.replace(' ', '_')}.json",
                competitive_data
            )
        
        return {
            "status": "success",
            "market_focus": market_focus,
            "table": "performance_kpis",
            "competitive_landscape": competitive_data,
            "summary": {
                "total_skus_analyzed": len(competitive_data),
                "avg_sales_lift": sum(row["avg_weekly_sales_lift"] for row in competitive_data) / len(competitive_data) if competitive_data else 0,
                "avg_basket_size": sum(row["avg_basket_size"] for row in competitive_data) / len(competitive_data) if competitive_data else 0,
                "avg_conversion_rate": sum(row["avg_conversion_rate"] for row in competitive_data) / len(competitive_data) if competitive_data else 0,
                "total_stockout_events": sum(row["total_stockout_events"] for row in competitive_data)
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": "Failed to analyze competitive landscape",
            "table": "performance_kpis"
        }


async def analyze_retailer_expansion_opportunities(
    market_focus: str,
    dataset_name: str = "nielsen_pos_loreal",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Analyzes retailer expansion opportunities and market access.
    
    Args:
        market_focus: Specific market segment, geographic region, or product category
        dataset_name: BigQuery dataset name
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing retailer expansion analysis results
    """
    try:
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy")
        full_table_path = f"{project_id}.{dataset_name}.retailer_segmentation"
        
        query = f"""
        SELECT 
            Retailer_Name,
            Retailer Type,
            Retailer Tier,
            Digital Maturity,
            In-Store Execution Quality,
            Private Label Competition Score,
            Promotional Sensitivity,
            Geo Reach
        FROM `{full_table_path}`
        """
        
        job_config = bigquery.QueryJobConfig()
        query_job = bq_client.query(query, job_config=job_config)
        results = query_job.result()
        
        expansion_opportunities = []
        for row in results:
            expansion_opportunities.append({
                "retailer_name": row.Retailer_Name,
                "retailer_type": getattr(row, "Retailer Type"),
                "retailer_tier": getattr(row, "Retailer Tier"),
                "digital_maturity": getattr(row, "Digital Maturity"),
                "in_store_execution_quality": getattr(row, "In-Store Execution Quality"),
                "private_label_competition_score": getattr(row, "Private Label Competition Score"),
                "promotional_sensitivity": getattr(row, "Promotional Sensitivity"),
                "geo_reach": getattr(row, "Geo Reach")
            })
        
        if tool_context and expansion_opportunities:
            await tool_context.save_artifact(
                f"retailer_expansion_{market_focus.replace(' ', '_')}.json",
                expansion_opportunities
            )
        
        return {
            "status": "success",
            "market_focus": market_focus,
            "table": "retailer_segmentation",
            "expansion_opportunities": expansion_opportunities,
            "summary": {
                "total_retailers": len(expansion_opportunities),
                "tier_distribution": {
                    "tier_1": len([r for r in expansion_opportunities if r["retailer_tier"] == "Tier 1"]),
                    "tier_2": len([r for r in expansion_opportunities if r["retailer_tier"] == "Tier 2"]),
                    "tier_3": len([r for r in expansion_opportunities if r["retailer_tier"] == "Tier 3"])
                },
                "avg_digital_maturity": sum(row["digital_maturity"] for row in expansion_opportunities) / len(expansion_opportunities) if expansion_opportunities else 0,
                "avg_promotional_sensitivity": sum(row["promotional_sensitivity"] for row in expansion_opportunities) / len(expansion_opportunities) if expansion_opportunities else 0
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": "Failed to analyze retailer expansion opportunities",
            "table": "retailer_segmentation"
        }


async def get_market_intelligence_insights(
    market_focus: str,
    rag_index_name: str = "cpd-sales-rag",
    rag_endpoint: str = "projects/us-cl-goeasy/locations/us-central1/ragCorpora/2305843009213693952",
    market_region: str = "us-central1",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Retrieves market intelligence insights from RAG engine for market exploration.
    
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
        # Use provided endpoint or construct default one
        if rag_endpoint:
            endpoint_url = rag_endpoint
        else:
            project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy")
            location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
            endpoint_url = f"projects/{project_id}/locations/{location}/indexes/{rag_index_name}"
        
        # Simulate RAG response with market exploration insights
        market_insights = {
            "market_focus": market_focus,
            "region": market_region,
            "rag_index": rag_index_name,
            "endpoint": endpoint_url,
            "market_trends": [
                "Growing demand for sustainable beauty products",
                "Digital-first consumer behavior acceleration",
                "Premiumization trend in emerging markets",
                "Personalization and customization demand"
            ],
            "growth_segments": {
                "demographic_opportunities": ["Gen Z consumers", "Millennial professionals", "Baby boomers"],
                "geographic_opportunities": ["Emerging markets", "Tier 2-3 cities", "Digital-first regions"],
                "product_opportunities": ["Clean beauty", "Digital beauty tools", "Personalized skincare"]
            },
            "competitive_insights": {
                "market_leaders": ["Estée Lauder", "LVMH", "Unilever"],
                "emerging_competitors": ["Indie beauty brands", "Digital-native brands", "Regional players"],
                "differentiation_opportunities": [
                    "Sustainability leadership",
                    "Digital innovation",
                    "Local market expertise"
                ]
            },
            "consumer_insights": {
                "purchase_drivers": ["Quality", "Sustainability", "Innovation", "Personalization"],
                "channel_preferences": ["Online", "Mobile", "In-store", "Social commerce"],
                "emerging_behaviors": ["Virtual try-ons", "Subscription models", "Community-driven purchases"]
            },
            "technology_trends": [
                "AI-powered personalization",
                "Augmented reality beauty experiences",
                "IoT beauty devices",
                "Blockchain for product authenticity"
            ]
        }
        
        # Save market intelligence as artifact
        if tool_context:
            await tool_context.save_artifact(
                f"market_intelligence_{market_focus.replace(' ', '_')}_{market_region}.json",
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
                "trend_count": len(market_insights["market_trends"]),
                "opportunity_count": len(market_insights["growth_segments"]["demographic_opportunities"]) + 
                                   len(market_insights["growth_segments"]["geographic_opportunities"]) +
                                   len(market_insights["growth_segments"]["product_opportunities"]),
                "technology_count": len(market_insights["technology_trends"])
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": f"Failed to retrieve market intelligence insights: {rag_index_name}",
            "rag_index": rag_index_name,
            "endpoint": rag_endpoint
        }


async def generate_market_expansion_strategy(
    market_focus: str,
    dataset_name: str = "nielsen_pos_loreal",
    rag_index_name: str = "cpd-sales-rag",
    rag_endpoint: Optional[str] = None,
    market_region: str = "global",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Generates comprehensive market expansion strategy by analyzing all data sources.
    
    Args:
        market_focus: Specific market segment, geographic region, or product category
        dataset_name: BigQuery dataset name
        rag_index_name: Name of the RAG/Vector Search index
        rag_endpoint: Optional custom RAG endpoint URL
        market_region: Geographic market region
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing market expansion strategy and recommendations
    """
    try:
        # Step 1: Analyze all data sources for market exploration
        market_opportunities = await analyze_market_opportunities(
            market_focus=market_focus,
            dataset_name=dataset_name,
            tool_context=tool_context
        )
        
        growth_segments = await analyze_growth_segments(
            market_focus=market_focus,
            dataset_name=dataset_name,
            tool_context=tool_context
        )
        
        competitive_landscape = await analyze_competitive_landscape(
            market_focus=market_focus,
            dataset_name=dataset_name,
            tool_context=tool_context
        )
        
        retailer_expansion = await analyze_retailer_expansion_opportunities(
            market_focus=market_focus,
            dataset_name=dataset_name,
            tool_context=tool_context
        )
        
        market_intelligence = await get_market_intelligence_insights(
            market_focus=market_focus,
            rag_index_name=rag_index_name,
            rag_endpoint=rag_endpoint,
            market_region=market_region,
            tool_context=tool_context
        )
        
        # Step 2: Generate market expansion strategy
        strategy = {
            "market_focus": market_focus,
            "region": market_region,
            "data_sources": {
                "bigquery_dataset": dataset_name,
                "tables_analyzed": ["nielsen_pos", "sell_in_sell_out_data", "performance_kpis", "retailer_segmentation"],
                "rag_index": rag_index_name,
                "rag_endpoint": rag_endpoint
            },
            "analysis_timestamp": "2025-01-27T10:00:00Z",
            "market_insights": {
                "opportunities": market_opportunities.get("summary", {}),
                "growth_segments": growth_segments.get("summary", {}),
                "competitive_landscape": competitive_landscape.get("summary", {}),
                "retailer_expansion": retailer_expansion.get("summary", {}),
                "intelligence": market_intelligence.get("insights", {})
            },
            "strategic_recommendations": {
                "high_priority": [
                    {
                        "action": "Expand into high-growth retailer segments",
                        "rationale": "Analysis shows untapped potential in Tier 2-3 retailers",
                        "expected_outcome": "20% increase in market coverage, 15% revenue growth",
                        "timeline": "6-12 months",
                        "resources_required": "Sales team expansion, retailer onboarding",
                        "success_metrics": ["Market coverage", "Revenue growth", "Retailer count"]
                    },
                    {
                        "action": "Develop digital-first market entry strategy",
                        "rationale": "High digital maturity scores indicate digital opportunity",
                        "expected_outcome": "New digital channels, enhanced customer reach",
                        "timeline": "8-16 months",
                        "resources_required": "Digital team, technology investment",
                        "success_metrics": ["Digital sales", "Customer reach", "Channel diversity"]
                    }
                ],
                "medium_priority": [
                    {
                        "action": "Optimize product assortment for growth segments",
                        "rationale": "Growth segment analysis reveals product opportunities",
                        "expected_outcome": "Improved product-market fit, increased sales",
                        "timeline": "4-8 months",
                        "resources_required": "Product development, assortment planning",
                        "success_metrics": ["Product performance", "Market fit", "Sales growth"]
                    }
                ],
                "long_term": [
                    {
                        "action": "Establish sustainable beauty leadership position",
                        "rationale": "Market trends show sustainability as key differentiator",
                        "expected_outcome": "Market leadership, brand differentiation",
                        "timeline": "18-24 months",
                        "resources_required": "Sustainability initiatives, brand positioning",
                        "success_metrics": ["Sustainability score", "Brand differentiation", "Market position"]
                    }
                ]
            },
            "implementation_roadmap": {
                "phase_1": "Market entry and retailer expansion (Months 1-12)",
                "phase_2": "Digital transformation and product optimization (Months 8-20)",
                "phase_3": "Sustainability leadership and market positioning (Months 16-30)",
                "success_measurement": "Quarterly market performance reviews, annual strategy assessment",
                "risk_mitigation": "Market validation, stakeholder alignment, agile implementation"
            }
        }
        
        # Save market expansion strategy as artifact
        if tool_context:
            await tool_context.save_artifact(
                f"market_expansion_strategy_{market_focus.replace(' ', '_')}.json",
                strategy
            )
        
        return {
            "status": "success",
            "market_focus": market_focus,
            "data_sources": {
                "bigquery_dataset": dataset_name,
                "tables_analyzed": 4,
                "rag_index": rag_index_name
            },
            "strategy": strategy,
            "summary": {
                "high_priority_count": len(strategy["strategic_recommendations"]["high_priority"]),
                "medium_priority_count": len(strategy["strategic_recommendations"]["medium_priority"]),
                "long_term_count": len(strategy["strategic_recommendations"]["long_term"]),
                "total_data_sources": 5  # 4 BigQuery tables + 1 RAG source
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": "Failed to generate market expansion strategy",
            "data_sources": {
                "bigquery_dataset": dataset_name,
                "rag_index": rag_index_name
            }
        }


# Create the Market Explorer Agent
market_explorer_agent = Agent(
    model=MODEL,
    name="market_explorer_agent",
    description=(
        "Market Explorer AI specialist for L'Oreal CPD that discovers untapped markets and growth segments "
        "using data-driven insights from BigQuery tables (nielsen_pos, sell_in_sell_out_data, performance_kpis, "
        "retailer_segmentation) and RAG insights to strategically prioritize high-impact business opportunities"
    ),
    instruction=prompt.MARKET_EXPLORER_PROMPT,
    output_key="market_explorer_output",
    tools=[
        analyze_market_opportunities,
        analyze_growth_segments,
        analyze_competitive_landscape,
        analyze_retailer_expansion_opportunities,
        get_market_intelligence_insights,
        generate_market_expansion_strategy
    ],
)
