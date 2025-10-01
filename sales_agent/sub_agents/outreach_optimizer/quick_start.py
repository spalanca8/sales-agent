#!/usr/bin/env python3
"""
Quick Start Guide for Outreach Optimizer Agent
Test the agent's capabilities for generating and sending next best action outreach emails.
"""

import asyncio
import os
from typing import Dict, Any

# Import the Outreach Optimizer tools
from .agent import (
    generate_next_best_action_emails,
    send_outreach_emails,
    optimize_customer_targeting,
    get_outreach_market_intelligence
)

async def test_email_generation():
    """Test the email generation capabilities."""
    print("🧪 Testing Email Generation...")
    
    # Test 1: High-value customer retention emails
    print("\n1. Generating high-value customer retention emails...")
    strategy = await generate_next_best_action_emails(
        customer_segment="high_value",
        campaign_objective="customer_retention",
        product_category="Skincare",
        email_type="personalized"
    )
    
    if strategy.get("status") == "success":
        print(f"✅ Generated {strategy['summary']['emails_generated']} email variations")
        print(f"   Target customers: {strategy['summary']['target_customers']}")
        print(f"   Expected impact: {strategy['summary']['expected_impact']}")
        print(f"   Personalization level: {strategy['summary']['personalization_level']}")
    else:
        print(f"❌ Email generation failed: {strategy.get('error')}")
    
    return strategy

async def test_market_intelligence():
    """Test the RAG-powered market intelligence capabilities."""
    print("\n🧪 Testing Market Intelligence...")
    
    intelligence = await get_outreach_market_intelligence(
        campaign_focus="customer_engagement",
        product_category="Skincare"
    )
    
    if intelligence.get("status") == "success":
        print(f"✅ Retrieved market intelligence with {intelligence['summary']['market_trends']} trends")
        print(f"   Customer insights: {intelligence['summary']['customer_insights']} patterns")
        print(f"   Competitive insights: {intelligence['summary']['competitive_insights']} strategies")
        print(f"   Opportunities: {intelligence['summary']['opportunities']} segments")
    else:
        print(f"❌ Market intelligence failed: {intelligence.get('error')}")
    
    return intelligence

async def test_customer_targeting():
    """Test the customer targeting optimization capabilities."""
    print("\n🧪 Testing Customer Targeting...")
    
    targeting = await optimize_customer_targeting(
        retailer_name="Meijer",
        targeting_focus="engagement_optimization",
        optimization_goal="increase_conversions"
    )
    
    if targeting.get("status") == "success":
        print(f"✅ Optimized targeting for {targeting['retailer_name']}")
        analysis = targeting.get("targeting_analysis", {})
        if "current_segmentation" in analysis:
            print(f"   Total customers: {analysis['current_segmentation']['total_customers']}")
            print(f"   Segments identified: {len(analysis['current_segmentation']['segments_identified'])}")
    else:
        print(f"❌ Customer targeting failed: {targeting.get('error')}")
    
    return targeting

async def test_email_sending():
    """Test the email sending capabilities (test mode only)."""
    print("\n🧪 Testing Email Sending (Test Mode)...")
    
    # First generate a strategy
    strategy = await generate_next_best_action_emails(
        customer_segment="new_customers",
        campaign_objective="product_promotion",
        product_category="Makeup"
    )
    
    if strategy.get("status") == "success":
        # Test sending in test mode
        sending_results = await send_outreach_emails(
            email_strategy=strategy,
            recipient_list=["test@example.com", "demo@loreal.com"],
            send_mode="test"
        )
        
        if sending_results.get("status") == "success":
            print(f"✅ Test emails generated successfully")
            print(f"   Emails created: {sending_results['emails_sent']}")
            print(f"   Tracking IDs: {len(sending_results['tracking_ids'])}")
            print(f"   Mode: {sending_results['send_mode']}")
        else:
            print(f"❌ Email sending failed: {sending_results.get('error')}")
    else:
        print(f"❌ Cannot test sending - strategy generation failed")
    
    return strategy

async def test_draft_emails():
    """Test the draft email creation capabilities."""
    print("\n🧪 Testing Draft Email Creation...")
    
    # Generate a strategy
    strategy = await generate_next_best_action_emails(
        customer_segment="at_risk",
        campaign_objective="re_engagement",
        product_category="Haircare"
    )
        
    if strategy.get("status") == "success":
        # Create draft emails
        draft_results = await send_outreach_emails(
            email_strategy=strategy,
            recipient_list=["review@loreal.com", "approval@loreal.com"],
            send_mode="draft"
        )
        
        if draft_results.get("status") == "success":
            print(f"✅ Draft emails created successfully")
            print(f"   Drafts created: {draft_results['emails_sent']}")
            print(f"   Mode: {draft_results['send_mode']}")
        else:
            print(f"❌ Draft creation failed: {draft_results.get('error')}")
    else:
        print(f"❌ Cannot create drafts - strategy generation failed")

async def run_comprehensive_test():
    """Run a comprehensive test of all Outreach Optimizer capabilities."""
    print("🚀 Outreach Optimizer Agent - Comprehensive Test")
    print("=" * 60)
    
    try:
        # Test all capabilities
        results = {}
        
        # Test 1: Email Generation
        results["email_generation"] = await test_email_generation()
        
        # Test 2: Market Intelligence
        results["market_intelligence"] = await test_market_intelligence()
        
        # Test 3: Customer Targeting
        results["customer_targeting"] = await test_customer_targeting()
        
        # Test 4: Email Sending (Test Mode)
        results["email_sending"] = await test_email_sending()
        
        # Test 5: Draft Email Creation
        await test_draft_emails()
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 Test Summary")
        print("=" * 60)
        
        successful_tests = 0
        total_tests = len(results)
        
        for test_name, result in results.items():
            if result and result.get("status") == "success":
                successful_tests += 1
                print(f"✅ {test_name.replace('_', ' ').title()}: PASSED")
            else:
                print(f"❌ {test_name.replace('_', ' ').title()}: FAILED")
        
        print(f"\nOverall Result: {successful_tests}/{total_tests} tests passed")
        
        if successful_tests == total_tests:
            print("🎉 All tests passed! The Outreach Optimizer Agent is working correctly.")
        else:
            print("⚠️  Some tests failed. Check the error messages above for details.")
        
        return results
        
    except Exception as e:
        print(f"❌ Comprehensive test failed with error: {str(e)}")
        return None

def check_environment():
    """Check if the required environment variables are set."""
    print("🔍 Checking Environment Configuration...")
    
    required_vars = [
        "GOOGLE_CLOUD_PROJECT",
        "GOOGLE_CLOUD_LOCATION",
        "GOOGLE_APPLICATION_CREDENTIALS"
    ]
    
    optional_vars = [
        "SMTP_SERVER",
        "SMTP_PORT",
        "SENDER_EMAIL",
        "SENDER_PASSWORD"
    ]
    
    print("\nRequired Environment Variables:")
    for var in required_vars:
        value = os.getenv(var)
        if value:
            print(f"✅ {var}: {value}")
        else:
            print(f"❌ {var}: Not set")
    
    print("\nOptional Environment Variables (for email sending):")
    for var in optional_vars:
        value = os.getenv(var)
        if value:
            print(f"✅ {var}: {value}")
        else:
            print(f"⚠️  {var}: Not set (email sending will be limited to test/draft mode)")
    
    print("\nNote: Email sending requires SMTP configuration. Without it, only test and draft modes are available.")

async def main():
    """Main function to run the quick start guide."""
    print("🎯 Outreach Optimizer Agent - Quick Start Guide")
    print("This guide will test all the agent's capabilities step by step.")
    
    # Check environment
    check_environment()
    
    print("\n" + "=" * 60)
    
    # Run comprehensive test
    results = await run_comprehensive_test()
    
    if results:
        print("\n🎯 Next Steps:")
        print("1. Review the generated email strategies")
        print("2. Customize email content for your specific needs")
        print("3. Configure SMTP settings for live email sending")
        print("4. Integrate with your existing email marketing workflows")
        print("5. Monitor campaign performance and optimize based on results")
    
    print("\n✨ Quick start guide completed!")

if __name__ == "__main__":
    # Run the quick start guide
    asyncio.run(main()) 