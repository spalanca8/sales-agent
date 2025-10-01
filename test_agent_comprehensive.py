#!/usr/bin/env python3
"""
Comprehensive test script to debug the sales agent
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the sales_agent directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'sales_agent'))

try:
    print("🔍 Testing agent import...")
    from sales_agent.agent import sales_agent
    print("✅ Sales agent imported successfully")
    
    print(f"🔍 Agent type: {type(sales_agent)}")
    print(f"🔍 Agent name: {sales_agent.name}")
    
    print("🔍 Testing agent structure...")
    print(f"🔍 Agent has run_async: {hasattr(sales_agent, 'run_async')}")
    print(f"🔍 Agent has run_live: {hasattr(sales_agent, 'run_live')}")
    
    print("🔍 Testing agent tools...")
    print(f"🔍 Number of tools: {len(sales_agent.tools) if hasattr(sales_agent, 'tools') else 'No tools'}")
    if hasattr(sales_agent, 'tools'):
        for i, tool in enumerate(sales_agent.tools):
            print(f"  Tool {i}: {tool.name if hasattr(tool, 'name') else type(tool)}")
    
    print("🔍 Testing agent instruction...")
    if hasattr(sales_agent, 'instruction'):
        print(f"🔍 Instruction type: {type(sales_agent.instruction)}")
        print(f"🔍 Instruction preview: {str(sales_agent.instruction)[:100]}...")
    
    print("🔍 Testing simple query...")
    try:
        # Try with a very simple query first
        print("🔍 Testing with 'Hello'...")
        result = sales_agent.run_async("Hello")
        print("✅ run_async returned successfully")
        
        # Try to get the first event
        print("🔍 Getting first event...")
        events_list = []
        async def get_first_event():
            async for event in result:
                events_list.append(event)
                break
        
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(get_first_event())
            if events_list:
                first_event = events_list[0]
                print(f"✅ First event type: {type(first_event)}")
                print(f"✅ First event content: {first_event}")
            else:
                print("⚠️ No events generated")
        finally:
            loop.close()
            
    except Exception as e:
        print(f"❌ Error testing agent: {e}")
        import traceback
        traceback.print_exc()
        
    print("🔍 Testing forecast query...")
    try:
        # Try with the actual forecast query
        print("🔍 Testing with forecast query...")
        result = sales_agent.run_async("generate a 12 month forecast for Meijer")
        print("✅ run_async for forecast returned successfully")
        
        # Try to get the first event
        print("🔍 Getting first forecast event...")
        forecast_events = []
        async def get_first_forecast_event():
            async for event in result:
                forecast_events.append(event)
                break
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(get_first_forecast_event())
            if forecast_events:
                first_event = forecast_events[0]
                print(f"✅ First forecast event type: {type(first_event)}")
                print(f"✅ First forecast event content: {first_event}")
            else:
                print("⚠️ No forecast events generated")
        finally:
            loop.close()
            
    except Exception as e:
        print(f"❌ Error testing forecast: {e}")
        import traceback
        traceback.print_exc()
        
except Exception as e:
    print(f"❌ Error importing agent: {e}")
    import traceback
    traceback.print_exc() 