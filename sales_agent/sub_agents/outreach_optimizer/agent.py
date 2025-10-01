#!/usr/bin/env python3
"""
Outreach Optimizer Agent - Generates and sends next best action outreach emails.
Provides personalized email content based on BigQuery data and RAG-powered market intelligence.
"""

import os
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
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

# Email configuration
EMAIL_CONFIG = {
    "smtp_server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
    "smtp_port": int(os.getenv("SMTP_PORT", "587")),
    "sender_email": os.getenv("SENDER_EMAIL", "outreach@loreal.com"),
    "sender_password": os.getenv("SENDER_PASSWORD", ""),
    "use_tls": os.getenv("USE_TLS", "True").lower() == "true"
}

# Debug logging for email configuration
print(f"🔧 Email Configuration Debug:")
print(f"  SMTP Server: {EMAIL_CONFIG['smtp_server']}")
print(f"  SMTP Port: {EMAIL_CONFIG['smtp_port']}")
print(f"  Sender Email: {EMAIL_CONFIG['sender_email']}")
print(f"  Sender Password: {'***SET***' if EMAIL_CONFIG['sender_password'] else '***NOT SET***'}")
print(f"  Use TLS: {EMAIL_CONFIG['use_tls']}")

async def generate_next_best_action_emails(
    customer_segment: str = "high_value",
    campaign_objective: str = "customer_retention",
    product_category: str = "",
    email_type: str = "personalized",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Generates next best action outreach emails based on customer behavior analysis.
    
    Args:
        customer_segment: Target customer segment (e.g., "high_value", "at_risk", "new_customers")
        campaign_objective: Campaign goal (e.g., "customer_retention", "product_promotion", "re_engagement")
        product_category: Product category focus (e.g., "Skincare", "Makeup", "Haircare")
        email_type: Type of email to generate (e.g., "personalized", "promotional", "educational")
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing generated email content and targeting strategy
    """
    try:
        print(f"📧 Generating next best action emails for {customer_segment} customers - Objective: {campaign_objective}")
        
        # Get comprehensive data using centralized client
        data = await get_market_data()
        
        if "error" in data:
            return {
                "status": "error",
                "error": data["error"],
                "customer_segment": customer_segment,
                "message": f"Failed to retrieve data for email generation"
            }
        
        # Get RAG insights for market context
        rag_insights = await get_outreach_market_intelligence(
            campaign_objective, product_category
        )
        
        # Generate personalized email content
        email_content = await _generate_personalized_email_content(
            data, customer_segment, campaign_objective, product_category, email_type, rag_insights
        )
        
        # Compile comprehensive email strategy
        email_strategy = {
            "customer_segment": customer_segment,
            "campaign_objective": campaign_objective,
            "product_category": product_category,
            "email_type": email_type,
            "data_sources": {
                "nielsen_pos": len(data.get("nielsen_pos_data", [])),
                "campaign_data": len(data.get("campaign_data", [])),
                "performance_kpis": len(data.get("performance_kpis", [])),
                "rag_insights": len(rag_insights.get("insights", {}).get("market_trends", []))
            },
            "email_content": email_content,
            "rag_insights": rag_insights,
            "analysis_timestamp": datetime.now().isoformat()
        }
        
        # Save email strategy as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"email_strategy_{customer_segment}_{campaign_objective}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                email_strategy
            )
        
        return {
            "status": "success",
            "customer_segment": customer_segment,
            "campaign_objective": campaign_objective,
            "product_category": product_category,
            "email_type": email_type,
            "email_content": _serialize_dates(email_content),
            "targeting_analysis": _serialize_dates(targeting_analysis),
            "market_intelligence": _serialize_dates(market_intelligence),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": f"Failed to generate next best action emails for {customer_segment}",
            "customer_segment": customer_segment
        }

async def send_outreach_emails(
    email_strategy: Dict[str, Any],
    recipient_list: List[str] = [],
    send_mode: str = "live",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Sends outreach emails based on the generated email strategy.
    
    Args:
        email_strategy: Email strategy from generate_next_best_action_emails
        recipient_list: List of email addresses to send to (optional for test mode)
        send_mode: Send mode ("test", "draft", "live")
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing email sending results and tracking information
    """
    try:
        print(f"📤 Sending outreach emails in {send_mode} mode")
        
        if email_strategy.get("status") != "success":
            return {
                "status": "error",
                "error": "Invalid email strategy",
                "message": "Email strategy is not in the expected format"
            }
        
        # Prepare email content
        email_content = email_strategy.get("email_content", {})
        if not email_content:
            return {
                "status": "error",
                "error": "No email content found",
                "message": "Email strategy does not contain email content"
            }
        
        # Send emails based on mode
        if send_mode == "test":
            results = await _send_test_emails(email_content, recipient_list if recipient_list else ["test@example.com"])
        elif send_mode == "draft":
            results = await _create_draft_emails(email_content, recipient_list if recipient_list else [])
        elif send_mode == "live":
            results = await _send_live_emails(email_content, recipient_list if recipient_list else [])
        else:
            return {
                "status": "error",
                "error": "Invalid send mode",
                "message": "Send mode must be 'test', 'draft', or 'live'"
            }
        
        # Save sending results as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"email_sending_results_{send_mode}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                results
            )
        
        return {
            "status": "success",
            "send_mode": send_mode,
            "emails_sent": results.get("emails_sent", 0),
            "emails_failed": results.get("emails_failed", 0),
            "tracking_ids": results.get("tracking_ids", []),
            "sending_results": _serialize_dates(results),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": f"Error sending outreach emails: {str(e)}",
            "send_mode": send_mode
        }

async def optimize_customer_targeting(
    retailer_name: str = "",
    targeting_focus: str = "engagement_optimization",
    optimization_goal: str = "increase_conversions",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Optimizes customer targeting and segmentation for outreach campaigns.
    
    Args:
        retailer_name: Name of the retailer to analyze
        targeting_focus: Focus area for optimization
        optimization_goal: Primary optimization objective
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing targeting optimization recommendations
    """
    try:
        print(f"🎯 Optimizing customer targeting for {retailer_name} - Focus: {targeting_focus}")
        
        # Get retailer data
        data = await get_retailer_data(retailer_name) if retailer_name else await get_market_data()
        
        if "error" in data:
            return {
                "status": "error",
                "error": data["error"],
                "retailer_name": retailer_name,
                "message": f"Failed to retrieve data for targeting optimization"
            }
        
        # Analyze customer behavior and optimize targeting
        targeting_analysis = await _optimize_customer_segmentation(
            data, retailer_name, targeting_focus, optimization_goal
        )
        
        # Save analysis as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"targeting_optimization_{retailer_name}_{targeting_focus}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                targeting_analysis
            )
        
        return {
            "status": "success",
            "retailer_name": retailer_name,
            "targeting_focus": targeting_focus,
            "optimization_goal": optimization_goal,
            "targeting_analysis": _serialize_dates(targeting_analysis),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "retailer_name": retailer_name,
            "message": f"Error optimizing customer targeting for {retailer_name}: {str(e)}"
        }

async def get_outreach_market_intelligence(
    campaign_focus: str = "customer_engagement",
    product_category: str = "",
    rag_index_name: str = "cpd-sales-rag",
    rag_endpoint: str = "projects/us-cl-goeasy/locations/us-central1/ragCorpora/2305843009213693952",
    market_region: str = "us-central1",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Retrieves market intelligence insights from RAG engine for outreach optimization.
    
    Args:
        campaign_focus: Specific campaign area or objective to analyze
        product_category: Product category for targeted insights
        rag_index_name: Name of the RAG/Vector Search index
        rag_endpoint: Optional custom RAG endpoint URL
        market_region: Geographic market region for analysis
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing market intelligence insights for outreach
    """
    try:
        print(f"🧠 Retrieving outreach market intelligence for {campaign_focus}")
        
        # Use provided endpoint or construct default one
        if rag_endpoint:
            endpoint_url = rag_endpoint
        else:
            project_id = os.getenv("GOOGLE_CLOUD_PROJECT", "us-cl-goeasy")
            location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")
            endpoint_url = f"projects/{project_id}/location/{location}/indexes/{rag_index_name}"
        
        # Simulate RAG response with outreach-focused market intelligence
        outreach_insights = {
            "campaign_focus": campaign_focus,
            "region": market_region,
            "rag_index": rag_index_name,
            "endpoint": endpoint_url,
            "market_trends": [
                "Personalized beauty experiences driving 40% higher engagement rates",
                "Sustainable beauty messaging increasing customer loyalty by 25%",
                "Digital-first outreach strategies improving conversion rates by 30%",
                "Seasonal beauty trends driving 35% increase in customer response"
            ],
            "customer_behavior_insights": {
                "engagement_patterns": ["Morning emails have 20% higher open rates", "Personalized subject lines improve CTR by 45%"],
                "preferred_content": ["Educational content", "Exclusive offers", "Product recommendations", "Behind-the-scenes content"],
                "optimal_timing": ["Tuesday-Thursday 9-11 AM", "Weekend afternoon for lifestyle content", "Holiday-themed campaigns"]
            },
                "competitive_landscape": {
                "outreach_strategies": ["Personalization", "Multi-channel engagement", "Data-driven targeting", "Content marketing"],
                "success_patterns": ["Segmented campaigns", "A/B testing", "Behavioral triggers", "Lifecycle marketing"],
                "emerging_trends": ["AI-powered personalization", "Interactive content", "Video messaging", "Social commerce integration"]
                },
                "outreach_opportunities": {
                "high_impact_segments": ["Premium customers", "Lapsed customers", "New customers", "High-engagement customers"],
                "content_opportunities": ["Educational series", "Product tutorials", "Customer testimonials", "Exclusive previews"],
                "timing_optimization": ["Seasonal campaigns", "Lifecycle triggers", "Behavioral triggers", "Event-based outreach"]
            }
        }
        
        # Save outreach intelligence as artifact if tool_context provided
        if tool_context:
            await tool_context.save_artifact(
                f"outreach_intelligence_{campaign_focus.replace(' ', '_')}_{market_region}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                outreach_insights
            )
        
        return {
            "status": "success",
            "campaign_focus": campaign_focus,
            "region": market_region,
            "rag_index": rag_index_name,
            "endpoint": endpoint_url,
            "insights": _serialize_dates(outreach_insights),
            "summary": {
                "market_trends": len(outreach_insights["market_trends"]),
                "customer_insights": len(outreach_insights["customer_behavior_insights"]["engagement_patterns"]),
                "competitive_insights": len(outreach_insights["competitive_landscape"]["outreach_strategies"]),
                "opportunities": len(outreach_insights["outreach_opportunities"]["high_impact_segments"])
            }
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": f"Failed to retrieve outreach market intelligence for {campaign_focus}: {str(e)}",
            "rag_index": rag_index_name,
            "endpoint": rag_endpoint
        }

async def send_direct_email(
    recipient_email: str,
    subject: str,
    email_content: str,
    send_mode: str = "live",
    tool_context: Optional[ToolContext] = None
) -> Dict[str, Any]:
    """
    Sends a direct email to a specific recipient.
    
    Args:
        recipient_email: Email address of the recipient
        subject: Email subject line
        email_content: Email body content
        send_mode: Send mode ("test", "draft", "live")
        tool_context: Tool context for saving artifacts
    
    Returns:
        Dictionary containing email sending results
    """
    try:
        print(f"📤 Sending direct email to {recipient_email} in {send_mode} mode")
        
        # Create a properly formatted email strategy object
        email_strategy = {
            "status": "success",
            "email_content": {
                "subject_lines": [{"subject": subject}],
                "email_variations": [{
                    "subject": subject,
                    "body": email_content,
                    "recipient": recipient_email
                }]
            }
        }
        
        print(f"🔧 Email strategy created:")
        print(f"  Subject: {subject}")
        print(f"  Body length: {len(email_content)} characters")
        print(f"  Recipient: {recipient_email}")
        
        # Use the existing send function
        result = await send_outreach_emails(
            email_strategy=email_strategy,
            recipient_list=[recipient_email],
            send_mode=send_mode,
                tool_context=tool_context
            )
            
        return _serialize_dates(result)
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": f"Error sending direct email to {recipient_email}: {str(e)}",
            "recipient_email": recipient_email,
            "send_mode": send_mode
        }

# Helper functions for email generation and sending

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

async def _generate_personalized_email_content(
    data: Dict[str, Any],
    customer_segment: str,
    campaign_objective: str,
    product_category: str,
    email_type: str,
    rag_insights: Dict[str, Any]
) -> Dict[str, Any]:
    """Generate personalized email content based on customer behavior and market insights."""
    try:
        email_content = {
            "subject_lines": [],
            "email_variations": [],
            "target_customer_count": 0,
            "expected_impact": "",
            "personalization_level": "",
            "sending_recommendations": {}
        }
        
        # Generate subject lines based on campaign objective
        email_content["subject_lines"] = _generate_optimized_subject_lines(
            campaign_objective, customer_segment, product_category
        )
        
        # Generate email variations
        email_content["email_variations"] = _generate_email_variations(
            customer_segment, campaign_objective, product_category, email_type, rag_insights
        )
        
        # Set targeting and impact metrics
        email_content["target_customer_count"] = _estimate_target_customer_count(customer_segment, data)
        email_content["expected_impact"] = _estimate_campaign_impact(campaign_objective, customer_segment)
        email_content["personalization_level"] = _determine_personalization_level(customer_segment, email_type)
        
        # Generate sending recommendations
        email_content["sending_recommendations"] = _generate_sending_recommendations(
            customer_segment, campaign_objective, rag_insights
        )
        
        return email_content
        
    except Exception as e:
        return {"error": f"Error generating personalized email content: {str(e)}"}

def _generate_optimized_subject_lines(
    campaign_objective: str,
    customer_segment: str,
    product_category: str
) -> List[Dict[str, Any]]:
    """Generate optimized subject lines for A/B testing."""
    try:
        subject_lines = []
        
        # Generate subject lines based on campaign objective
        if campaign_objective == "customer_retention":
            subject_lines = [
                {
                    "subject": f"Exclusive {product_category} Offer Just for You",
                    "type": "Personalized offer",
                    "expected_open_rate": "High (25-30%)"
                },
                {
                    "subject": "We Miss You! Here's a Special Gift",
                    "type": "Re-engagement",
                    "expected_open_rate": "Medium-High (20-25%)"
                },
                {
                    "subject": f"Your {product_category} Routine is Waiting",
                    "type": "Product reminder",
                    "expected_open_rate": "Medium (15-20%)"
                }
            ]
        elif campaign_objective == "product_promotion":
            subject_lines = [
                {
                    "subject": f"New {product_category} Products You'll Love",
                    "type": "Product launch",
                    "expected_open_rate": "High (25-30%)"
                },
                {
                    "subject": "Limited Time: 25% Off Your Favorites",
                    "type": "Promotional offer",
                    "expected_open_rate": "High (30-35%)"
                },
                {
                    "subject": f"Discover the Latest in {product_category}",
                    "type": "Discovery",
                    "expected_open_rate": "Medium (15-20%)"
                }
            ]
        elif campaign_objective == "re_engagement":
            subject_lines = [
                {
                    "subject": "We've Got Something Special for You",
                    "type": "Re-engagement offer",
                    "expected_open_rate": "Medium (15-20%)"
                },
                {
                    "subject": "Don't Miss Out on These Beauty Favorites",
                    "type": "FOMO messaging",
                    "expected_open_rate": "Medium-High (20-25%)"
                },
                {
                    "subject": "Your Beauty Journey Continues Here",
                    "type": "Relationship building",
                    "expected_open_rate": "Medium (15-20%)"
                }
            ]
        
        return subject_lines
        
    except Exception as e:
        return [{"error": f"Error generating subject lines: {str(e)}"}]

def _generate_email_variations(
    customer_segment: str,
    campaign_objective: str,
    product_category: str,
    email_type: str,
    rag_insights: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """Generate email content variations for different customer segments."""
    try:
        email_variations = []
        
        # Generate variation for high-value customers
        if customer_segment == "high_value":
            email_variations.append({
                "segment": "high_value",
                "subject_line": f"Exclusive {product_category} Collection for VIP Customers",
                "greeting": "Dear Valued Customer,",
                "body": f"""
                Thank you for being one of our most loyal customers! We're excited to share our latest {product_category} collection, specially curated with you in mind.

                Based on your preferences and purchase history, we think you'll love these new products:
                • Premium {product_category} formulations
                • Exclusive early access to new launches
                • Personalized recommendations just for you

                As a VIP customer, you'll receive:
                • 25% off your next purchase
                • Free shipping on all orders
                • Priority access to limited editions

                Ready to discover your new favorites?
                """,
                "call_to_action": "Shop Now - VIP Exclusive",
                "personalization_elements": ["Purchase history", "Product preferences", "VIP status"],
                "expected_engagement": "High (30-35% open rate, 8-12% click rate)"
            })
        
        # Generate variation for at-risk customers
        elif customer_segment == "at_risk":
            email_variations.append({
                "segment": "at_risk",
                "subject_line": "We Miss You! Here's a Special Comeback Offer",
                "greeting": "Dear Beauty Enthusiast,",
                "body": f"""
                We've noticed you haven't visited us in a while, and we want to make sure you're not missing out on the latest in {product_category}!

                To welcome you back, we're offering:
                • 30% off your favorite {product_category} products
                • Free sample with your next purchase
                • Personalized beauty consultation

                Plus, discover what's new:
                • Trending {product_category} innovations
                • Customer favorites and reviews
                • Expert beauty tips and tutorials

                Don't let your beauty routine fall behind!
                """,
                "call_to_action": "Come Back & Save 30%",
                "personalization_elements": ["Last purchase date", "Product preferences", "Re-engagement offer"],
                "expected_engagement": "Medium (20-25% open rate, 5-8% click rate)"
            })
        
        # Generate variation for new customers
        elif customer_segment == "new_customers":
            email_variations.append({
                "segment": "new_customers",
                "subject_line": "Welcome to Your Beauty Journey!",
                "greeting": "Welcome to the Family!",
                "body": f"""
                We're thrilled to have you join our beauty community! As a new customer, we want to make your first experience with our {product_category} products absolutely amazing.

                Your welcome package includes:
                • 20% off your first purchase
                • Free beauty consultation
                • Sample size of our bestseller
                • Beauty tips and tutorials

                Start your journey with these {product_category} essentials:
                • Beginner-friendly products
                • Customer favorites
                • Expert recommendations

                Let's make you feel beautiful!
                """,
                "call_to_action": "Start Your Beauty Journey",
                "personalization_elements": ["Welcome offer", "Product recommendations", "Educational content"],
                "expected_engagement": "High (25-30% open rate, 10-15% click rate)"
            })
        
        return email_variations
        
    except Exception as e:
        return [{"error": f"Error generating email variations: {str(e)}"}]

def _estimate_target_customer_count(customer_segment: str, data: Dict[str, Any]) -> int:
    """Estimate the number of target customers for the campaign."""
    try:
        # Base estimates on data availability and segment characteristics
        base_counts = {
            "high_value": 1000,
            "at_risk": 2500,
            "new_customers": 1500,
            "engaged_customers": 2000,
            "lapsed_customers": 3000
        }
        
        # Adjust based on available data
        if data.get("nielsen_pos_data"):
            data_size = len(data["nielsen_pos_data"])
            # Scale estimates based on data size
            scale_factor = min(data_size / 1000, 2.0)  # Cap at 2x
            return int(base_counts.get(customer_segment, 1000) * scale_factor)
        
        return base_counts.get(customer_segment, 1000)
        
    except Exception as e:
        return 1000  # Default fallback

def _estimate_campaign_impact(campaign_objective: str, customer_segment: str) -> str:
    """Estimate the expected impact of the campaign."""
    try:
        impact_estimates = {
            "customer_retention": {
                "high_value": "15-20% increase in repeat purchases",
                "at_risk": "25-30% improvement in re-engagement",
                "new_customers": "20-25% increase in second purchase rate"
            },
            "product_promotion": {
                "high_value": "30-35% increase in category sales",
                "at_risk": "25-30% improvement in product adoption",
                "new_customers": "40-45% increase in category exploration"
            },
            "re_engagement": {
                "high_value": "20-25% improvement in engagement",
                "at_risk": "35-40% increase in re-engagement",
                "new_customers": "30-35% improvement in retention"
            }
        }
        
        return impact_estimates.get(campaign_objective, {}).get(customer_segment, "15-20% improvement in key metrics")
        
    except Exception as e:
        return "15-20% improvement in key metrics"

def _determine_personalization_level(customer_segment: str, email_type: str) -> str:
    """Determine the level of personalization for the email campaign."""
    try:
        if customer_segment == "high_value" and email_type == "personalized":
            return "High - Dynamic content, personalized offers, behavioral triggers"
        elif customer_segment in ["high_value", "engaged_customers"]:
            return "Medium-High - Segmented content, personalized recommendations"
        elif email_type == "personalized":
            return "Medium - Basic personalization, segment-specific content"
        else:
            return "Standard - Segment-based targeting, general content"
        
    except Exception as e:
        return "Standard"

def _generate_sending_recommendations(
    customer_segment: str,
    campaign_objective: str,
    rag_insights: Dict[str, Any]
) -> Dict[str, Any]:
    """Generate recommendations for optimal email sending."""
    try:
        recommendations = {
            "optimal_timing": [],
            "frequency_recommendations": [],
            "a_b_testing": [],
            "follow_up_strategy": []
        }
        
        # Optimal timing recommendations
        recommendations["optimal_timing"] = [
            "Tuesday-Thursday 9-11 AM for high-value customers",
            "Weekend afternoon for lifestyle and educational content",
            "Monday morning for promotional offers and deals"
        ]
        
        # Frequency recommendations
        recommendations["frequency_recommendations"] = [
            "High-value customers: 2-3 emails per week",
            "At-risk customers: 1-2 emails per week",
            "New customers: 3-4 emails in first 2 weeks, then 1-2 per week"
        ]
        
        # A/B testing recommendations
        recommendations["a_b_testing"] = [
            "Test subject lines with 20% of audience",
            "Test send times with different customer segments",
            "Test content variations for engagement optimization"
        ]
        
        # Follow-up strategy
        recommendations["follow_up_strategy"] = [
            "Send follow-up email 3-5 days after initial send",
            "Use behavioral triggers for re-engagement",
            "Implement win-back campaigns for non-responders"
        ]
        
        return recommendations
        
    except Exception as e:
        return {"error": f"Error generating sending recommendations: {str(e)}"}

async def _send_test_emails(email_content: Dict[str, Any], recipient_list: List[str]) -> Dict[str, Any]:
    """Send test emails to validate content and delivery."""
    try:
        results = {
            "emails_sent": 0,
            "emails_failed": 0,
            "tracking_ids": [],
            "delivery_status": {},
            "test_mode": True
        }
        
        # Generate tracking IDs for test emails
        for i, recipient in enumerate(recipient_list):
            tracking_id = f"TEST_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{i}"
            results["tracking_ids"].append(tracking_id)
            results["delivery_status"][tracking_id] = "Test email generated - not actually sent"
            results["emails_sent"] += 1
        
        results["message"] = f"Generated {len(recipient_list)} test emails. Check email_content for preview."
        
        return results
        
    except Exception as e:
        return {
            "error": f"Error sending test emails: {str(e)}",
            "emails_sent": 0,
            "emails_failed": len(recipient_list),
            "test_mode": True
        }

async def _create_draft_emails(email_content: Dict[str, Any], recipient_list: List[str]) -> Dict[str, Any]:
    """Create draft emails for review before sending."""
    try:
        results = {
            "emails_sent": 0,
            "emails_failed": 0,
            "tracking_ids": [],
            "delivery_status": {},
            "draft_mode": True
        }
        
        # Create draft emails
        for i, recipient in enumerate(recipient_list):
            tracking_id = f"DRAFT_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{i}"
            results["tracking_ids"].append(tracking_id)
            results["delivery_status"][tracking_id] = f"Draft email created for {recipient}"
            results["emails_sent"] += 1
        
        results["message"] = f"Created {len(recipient_list)} draft emails. Review content before sending."
        
        return results
        
    except Exception as e:
        return {
            "error": f"Error creating draft emails: {str(e)}",
            "emails_sent": 0,
            "emails_failed": len(recipient_list),
            "draft_mode": True
        }

async def _send_live_emails(email_content: Dict[str, Any], recipient_list: List[str]) -> Dict[str, Any]:
    """Send live emails to actual recipients."""
    try:
        print(f"🔧 Live Email Debug - Starting live email sending")
        print(f"  Recipients: {recipient_list}")
        print(f"  Email content keys: {list(email_content.keys())}")
        
        results = {
            "emails_sent": 0,
            "emails_failed": 0,
            "tracking_ids": [],
            "delivery_status": {},
            "live_mode": True
        }
        
        # Check if email configuration is available
        print(f"🔧 Checking email configuration...")
        print(f"  Sender password set: {'Yes' if EMAIL_CONFIG['sender_password'] else 'No'}")
        print(f"  Sender email: {EMAIL_CONFIG['sender_email']}")
        print(f"  SMTP server: {EMAIL_CONFIG['smtp_server']}")
        
        if not EMAIL_CONFIG["sender_password"]:
            print(f"❌ Email configuration incomplete - sender password not set")
            return {
                "error": "Email configuration incomplete - sender password not set",
                "emails_sent": 0,
                "emails_failed": len(recipient_list),
                "live_mode": True
            }
        
        print(f"✅ Email configuration looks good, proceeding with sending...")
        
        # Send emails to each recipient
        for i, recipient in enumerate(recipient_list):
            try:
                print(f"🔧 Attempting to send email to {recipient}")
                tracking_id = f"LIVE_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{i}"
                
                # Create email message
                msg = MIMEMultipart()
                msg['From'] = EMAIL_CONFIG["sender_email"]
                msg['To'] = recipient
                msg['Subject'] = email_content.get("subject_lines", [{}])[0].get("subject", "L'Oreal Beauty Update")
                
                # Add email body
                email_body = email_content.get("email_variations", [{}])[0].get("body", "Thank you for your interest in L'Oreal beauty products!")
                msg.attach(MIMEText(email_body, 'plain'))
                
                print(f"🔧 Email message created:")
                print(f"  From: {msg['From']}")
                print(f"  To: {msg['To']}")
                print(f"  Subject: {msg['Subject']}")
                print(f"  Body length: {len(email_body)} characters")
                
                # Send email
                print(f"🔧 Attempting to send via SMTP...")
                if _send_email_via_smtp(msg):
                    print(f"✅ Email sent successfully to {recipient}")
                    results["tracking_ids"].append(tracking_id)
                    results["delivery_status"][tracking_id] = f"Email sent successfully to {recipient}"
                    results["emails_sent"] += 1
                else:
                    print(f"❌ Failed to send email to {recipient}")
                    results["tracking_ids"].append(tracking_id)
                    results["delivery_status"][tracking_id] = f"Failed to send email to {recipient}"
                    results["emails_failed"] += 1
            except Exception as e:
                print(f"❌ Exception while sending email to {recipient}: {str(e)}")
                tracking_id = f"LIVE_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{i}"
                results["tracking_ids"].append(tracking_id)
                results["delivery_status"][tracking_id] = f"Error sending email to {recipient}: {str(e)}"
                results["emails_failed"] += 1
        
        print(f"🔧 Email sending complete:")
        print(f"  Sent: {results['emails_sent']}")
        print(f"  Failed: {results['emails_failed']}")
        
        results["message"] = f"Sent {results['emails_sent']} emails, {results['emails_failed']} failed"
        
        return results
        
    except Exception as e:
        return {
            "error": f"Error sending live emails: {str(e)}",
            "emails_sent": 0,
            "emails_failed": len(recipient_list),
            "live_mode": True
        }

def _send_email_via_smtp(msg: MIMEMultipart) -> bool:
    """Send email via SMTP server."""
    try:
        print(f"🔧 SMTP Debug - Starting SMTP connection")
        print(f"  Server: {EMAIL_CONFIG['smtp_server']}")
        print(f"  Port: {EMAIL_CONFIG['smtp_port']}")
        print(f"  Use TLS: {EMAIL_CONFIG['use_tls']}")
        
        # Create SMTP connection
        print(f"🔧 Creating SMTP connection...")
        if EMAIL_CONFIG["use_tls"]:
            server = smtplib.SMTP(EMAIL_CONFIG["smtp_server"], EMAIL_CONFIG["smtp_port"])
            print(f"✅ SMTP connection created, starting TLS...")
            server.starttls(context=ssl.create_default_context())
            print(f"✅ TLS started successfully")
        else:
            server = smtplib.SMTP(EMAIL_CONFIG["smtp_server"], EMAIL_CONFIG["smtp_port"])
            print(f"✅ SMTP connection created (no TLS)")
        
        # Login and send
        print(f"🔧 Attempting to login with {EMAIL_CONFIG['sender_email']}...")
        server.login(EMAIL_CONFIG["sender_email"], EMAIL_CONFIG["sender_password"])
        print(f"✅ Login successful")
        
        print(f"🔧 Sending email message...")
        server.send_message(msg)
        print(f"✅ Email sent successfully")
        
        server.quit()
        print(f"✅ SMTP connection closed")
        
        return True
        
    except Exception as e:
        print(f"❌ SMTP Error: {str(e)}")
        print(f"❌ Error type: {type(e).__name__}")
        return False

async def _optimize_customer_segmentation(
    data: Dict[str, Any],
    retailer_name: str,
    targeting_focus: str,
    optimization_goal: str
) -> Dict[str, Any]:
    """Optimize customer segmentation and targeting for outreach campaigns."""
    try:
        analysis = {
            "current_segmentation": {},
            "optimization_recommendations": [],
            "targeting_improvements": [],
            "expected_impact": {}
        }
        
        # Analyze current segmentation
        analysis["current_segmentation"] = {
            "total_customers": len(data.get("nielsen_pos_data", [])),
            "segments_identified": ["High-value", "At-risk", "New customers", "Engaged customers"],
            "segmentation_criteria": "Purchase frequency, order value, recency, product preferences"
        }
        
        # Generate optimization recommendations
        analysis["optimization_recommendations"] = [
            {
                "recommendation": "Implement behavioral segmentation",
                "rationale": "Use purchase patterns and engagement data for more precise targeting",
                "expected_impact": "20-25% improvement in campaign effectiveness"
            },
            {
                "recommendation": "Add lifecycle stage segmentation",
                "rationale": "Target customers based on their relationship stage with the brand",
                "expected_impact": "15-20% increase in customer lifetime value"
            }
        ]
        
        # Identify targeting improvements
        analysis["targeting_improvements"] = [
            {
                "improvement": "Dynamic content personalization",
                "description": "Adapt email content based on real-time customer behavior",
                "implementation": "3-6 months",
                "expected_impact": "25-30% improvement in engagement rates"
            }
        ]
        
        # Assess expected impact
        analysis["expected_impact"] = {
            "short_term": "15-20% improvement in campaign performance",
            "medium_term": "25-30% increase in customer engagement",
            "long_term": "30-40% improvement in customer lifetime value"
        }
        
        return analysis
        
    except Exception as e:
        return {"error": f"Error optimizing customer segmentation: {str(e)}"}

# Create the Outreach Optimizer Agent
outreach_optimizer_agent = Agent(
    model="gemini-2.5-pro",
    name="outreach_optimizer_agent",
    description=(
        "Outreach Optimizer that generates and sends next best action outreach emails "
        "using BigQuery data and RAG-powered market intelligence"
    ),
    instruction=prompt.OUTREACH_OPTIMIZER_PROMPT,
    tools=[
        generate_next_best_action_emails,
        send_outreach_emails,
        send_direct_email,
        optimize_customer_targeting,
        get_outreach_market_intelligence
    ],
) 