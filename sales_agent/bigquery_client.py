#!/usr/bin/env python3
"""
Centralized BigQuery client for all sales agents.
Handles all BigQuery operations with proper error handling and data formatting.
"""

import os
from typing import Dict, List, Optional, Any
from google.cloud import bigquery
from google.cloud.exceptions import GoogleCloudError
import asyncio
from datetime import datetime

class BigQueryClient:
    """Centralized BigQuery client for all sales agents."""
    
    def __init__(self):
        self.project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy")
        self.dataset_name = "nielsen_pos_loreal"
        self.location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
        self.client = None
        
    def get_client(self):
        """Get or create BigQuery client."""
        if self.client is None:
            try:
                self.client = bigquery.Client(project=self.project_id, location=self.location)
                print(f"✅ BigQuery client initialized: {self.project_id}.{self.dataset_name}")
            except Exception as e:
                print(f"❌ Failed to initialize BigQuery client: {e}")
                raise
        return self.client
    
    async def get_retailer_performance(self, retailer_name: str) -> Dict[str, Any]:
        """Get comprehensive performance data for a specific retailer."""
        try:
            client = self.get_client()
            
            # Query 1: Nielsen POS data
            nielsen_query = f"""
            SELECT 
                Retailer_Name,
                Brand,
                Product_Name,
                Week,
                Units_Sold_POS,
                Value_Sales_USD,
                Share_of_Category_Percent,
                Price_per_Unit,
                Promoted_Units_Percent,
                Distribution_Percent_ACV
            FROM `{self.project_id}.{self.dataset_name}.nielsen_pos`
            WHERE Retailer_Name = @retailer_name
            ORDER BY Week DESC
            LIMIT 100
            """
            
            # Query 2: Campaign data (note: this table doesn't have Retailer Name column)
            campaign_query = f"""
            SELECT 
                `SKU ID`,
                `Campaign Start Date`,
                `Campaign End Date`,
                `Discount Percent`,
                `Ad Budget`,
                `Retailer Compliance Score Percent`
            FROM `{self.project_id}.{self.dataset_name}.campaign_data`
            LIMIT 50
            """
            
            # Query 3: Performance KPIs (note: this table doesn't have Retailer Name column)
            kpi_query = f"""
            SELECT 
                `SKU ID`,
                `Weekly Sales Lift Percent`,
                `Average Basket Size`,
                `Conversion Rate`,
                `Stockout Events`,
                `Retailer Forecast Accuracy`
            FROM `{self.dataset_name}.performance_kpis`
            LIMIT 100
            """
            
            # Query 4: Retailer segmentation
            segmentation_query = f"""
            SELECT 
                `Retailer Name`,
                `Retailer Type`,
                `Retailer Tier`,
                `Digital Maturity`,
                `In-Store Execution Quality`,
                `Private Label Competition Score`,
                `Promotional Sensitivity`,
                `Geo Reach`
            FROM `{self.project_id}.{self.dataset_name}.retailer_segmentation`
            WHERE `Retailer Name` = @retailer_name
            LIMIT 1
            """
            
            # Execute queries
            job_config = bigquery.QueryJobConfig(
                query_parameters=[
                    bigquery.ScalarQueryParameter("retailer_name", "STRING", retailer_name)
                ]
            )
            
            print(f"🔍 Querying BigQuery for retailer: {retailer_name}")
            
            # Run queries in parallel
            tasks = [
                self._run_query(client, nielsen_query, job_config, "nielsen_pos"),
                self._run_query(client, campaign_query, job_config, "campaign_data"),
                self._run_query(client, kpi_query, job_config, "performance_kpis"),
                self._run_query(client, segmentation_query, job_config, "retailer_segmentation")
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            data = {
                "retailer_name": retailer_name,
                "timestamp": datetime.now().isoformat(),
                "nielsen_pos_data": results[0] if not isinstance(results[0], Exception) else [],
                "campaign_data": results[1] if not isinstance(results[1], Exception) else [],
                "performance_kpis": results[2] if not isinstance(results[2], Exception) else [],
                "segmentation_data": results[3] if not isinstance(results[3], Exception) else []
            }
            
            print(f"✅ Successfully retrieved data for {retailer_name}")
            return data
            
        except Exception as e:
            print(f"❌ Error getting retailer performance: {e}")
            return {
                "error": str(e),
                "retailer_name": retailer_name,
                "timestamp": datetime.now().isoformat()
            }
    
    async def get_market_overview(self) -> Dict[str, Any]:
        """Get overview data across all retailers."""
        try:
            client = self.get_client()
            
            # Query: Top retailers by performance (note: performance_kpis doesn't have Retailer Name)
            overview_query = f"""
            SELECT 
                COUNT(DISTINCT `SKU ID`) as total_skus,
                AVG(`Weekly Sales Lift Percent`) as avg_sales_lift,
                AVG(`Conversion Rate`) as avg_conversion_rate
            FROM `{self.project_id}.{self.dataset_name}.performance_kpis`
            LIMIT 1
            """
            
            print("🔍 Querying BigQuery for market overview...")
            
            result = await self._run_query(client, overview_query, None, "market_overview")
            
            data = {
                "timestamp": datetime.now().isoformat(),
                "market_overview": result,
                "total_retailers": len(result)
            }
            
            print("✅ Successfully retrieved market overview")
            return data
            
        except Exception as e:
            print(f"❌ Error getting market overview: {e}")
            return {
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def discover_retailers(self) -> List[str]:
        """Get list of available retailers."""
        try:
            client = self.get_client()
            
            query = f"""
            SELECT DISTINCT Retailer_Name
            FROM `{self.project_id}.{self.dataset_name}.nielsen_pos`
            ORDER BY Retailer_Name
            """
            
            print("🔍 Discovering available retailers...")
            
            result = await self._run_query(client, query, None, "retailer_discovery")
            
            retailers = [row["Retailer_Name"] for row in result]
            print(f"✅ Found {len(retailers)} retailers")
            return retailers
            
        except Exception as e:
            print(f"❌ Error discovering retailers: {e}")
            return []
    
    async def _run_query(self, client, query: str, job_config: Optional[bigquery.QueryJobConfig], query_name: str) -> List[Dict]:
        """Run a BigQuery query and return results as a list of dictionaries."""
        try:
            if job_config:
                query_job = client.query(query, job_config=job_config)
            else:
                query_job = client.query(query)
            
            # Wait for the query to complete
            query_job.result()
            
            # Convert to list of dictionaries
            results = []
            for row in query_job:
                results.append(dict(row.items()))
            
            print(f"  ✅ {query_name}: {len(results)} rows")
            return results
            
        except Exception as e:
            print(f"  ❌ {query_name} query failed: {e}")
            return []

# Global instance
bq_client = BigQueryClient()

# Convenience functions for agents
async def get_retailer_data(retailer_name: str) -> Dict[str, Any]:
    """Get retailer data - simple interface for agents."""
    return await bq_client.get_retailer_performance(retailer_name)

async def get_market_data() -> Dict[str, Any]:
    """Get market overview - simple interface for agents."""
    return await bq_client.get_market_overview()

async def list_retailers() -> List[str]:
    """List available retailers - simple interface for agents."""
    return await bq_client.discover_retailers() 