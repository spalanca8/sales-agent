#!/usr/bin/env python3
"""
Simple Server for Sales Agent Cloud Run Deployment
This server bypasses complex session management and runs the agent directly
"""

import os
import json
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import the sales agent orchestrator
try:
    from sales_agent.agent import sales_agent
    print("✅ Sales agent orchestrator imported successfully")
except ImportError as e:
    print(f"❌ Error importing sales agent: {e}")
    sales_agent = None

app = FastAPI(title="Sales Agent API", version="1.0.0")

class MessagePart(BaseModel):
    text: str

class NewMessage(BaseModel):
    role: str = "user"
    parts: List[MessagePart]

class CloudRunRequest(BaseModel):
    appName: str
    userId: str
    sessionId: str
    newMessage: NewMessage
    streaming: bool = False

class SessionRequest(BaseModel):
    state: Optional[Dict[str, Any]] = None

# In-memory session storage
sessions = {}

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy", 
        "service": "sales_agent",
        "agent_loaded": sales_agent is not None
    }

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "Sales Agent API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "run": "/run (POST)",
            "session": "/apps/{app_name}/users/{user_id}/sessions/{session_id} (POST)",
            "root": "/"
        },
        "note": "This is the Sales Agent API for Cloud Run deployment"
    }

@app.post("/apps/{app_name}/users/{user_id}/sessions/{session_id}")
async def create_session(app_name: str, user_id: str, session_id: str, session_data: SessionRequest):
    """Create a new session for the agent."""
    try:
        # Store the session
        session_key = f"{app_name}_{user_id}_{session_id}"
        sessions[session_key] = {
            "id": session_id,
            "appName": app_name,
            "userId": user_id,
            "state": session_data.state or {},
            "events": [],
            "lastUpdateTime": 0
        }
        
        print(f"✅ Session created: {session_key}")
        
        return sessions[session_key]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/run")
async def run_agent(request: CloudRunRequest):
    """Run the sales agent with the given request."""
    if not sales_agent:
        raise HTTPException(status_code=500, detail="Sales agent not available")
    
    try:
        # Check if session exists
        session_key = f"{request.appName}_{request.userId}_{request.sessionId}"
        if session_key not in sessions:
            raise HTTPException(status_code=404, detail=f"Session not found: {request.sessionId}")
        
        # Extract the user message
        user_input = ""
        if request.newMessage.parts:
            user_input = request.newMessage.parts[0].text
        
        print(f"📝 Processing request: {user_input}")
        
        # Try to run the agent directly with a simple approach
        try:
            print("🔍 Attempting direct agent execution...")
            
            # Try to run the agent with just the text input
            # This bypasses the complex ADK context requirements
            response_text = ""
            
            # Create a simple message format
            from google.genai.types import Part, UserContent
            content = UserContent(parts=[Part(text=user_input)])
            
            # Try to run the agent
            async_gen = sales_agent.run_async(content)
            
            # Process the async generator
            async for event in async_gen:
                if hasattr(event, 'content') and event.content:
                    if hasattr(event.content, 'parts') and event.content.parts:
                        for part in event.content.parts:
                            if hasattr(part, 'text') and part.text:
                                response_text += part.text
                    elif hasattr(event.content, 'text'):
                        response_text += event.content.text
                elif hasattr(event, 'text'):
                    response_text += event.text
            
            print(f"✅ Direct execution successful, response length: {len(response_text)}")
            
        except Exception as execution_error:
            print(f"❌ Execution failed: {execution_error}")
            
            # If direct execution fails, try to provide a helpful error message
            if "session" in str(execution_error).lower():
                response_text = "I apologize, but I encountered a session management issue. Please try creating a new session and try again."
            elif "context" in str(execution_error).lower():
                response_text = "I apologize, but I encountered a context management issue. Please try rephrasing your request."
            else:
                response_text = f"I apologize, but I encountered a technical error: {str(execution_error)}. Please try again."
        
        # If no response was generated, try a fallback
        if not response_text:
            response_text = "I apologize, but I was unable to generate a response. Please try rephrasing your request."
        
        print(f"✅ Final agent response generated: {len(response_text)} characters")
        
        return {
            "status": "success",
            "response": response_text,
            "agent": "sales_agent_orchestrator",
            "session_id": request.sessionId
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error processing request: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={"error": f"Internal server error: {str(exc)}"}
    )

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port) 