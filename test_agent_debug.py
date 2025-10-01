#!/usr/bin/env python3
"""
Debug script to test the sales agent locally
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
    
    print("🔍 Testing agent methods...")
    print(f"🔍 Available methods: {[x for x in dir(sales_agent) if not x.startswith('_') and 'run' in x]}")
    
    print("🔍 Testing simple agent execution...")
    try:
        # Try to run the agent with a simple query
        result = sales_agent.run_async("Hello")
        print("✅ run_async method exists")
        
        # Try to iterate over the result
        response_text = ""
        for event in result:
            print(f"🔍 Event type: {type(event)}")
            print(f"🔍 Event content: {event}")
            if hasattr(event, 'content') and event.content:
                print(f"🔍 Event content type: {type(event.content)}")
                if hasattr(event.content, 'parts') and event.content.parts:
                    for part in event.content.parts:
                        if hasattr(part, 'text') and part.text:
                            response_text += part.text
                elif hasattr(event.content, 'text'):
                    response_text += event.content.text
            elif hasattr(event, 'text'):
                response_text += event.text
        
        print(f"✅ Response generated: {response_text[:100]}...")
        
    except Exception as e:
        print(f"❌ Error testing agent: {e}")
        import traceback
        traceback.print_exc()
        
except Exception as e:
    print(f"❌ Error importing agent: {e}")
    import traceback
    traceback.print_exc() 