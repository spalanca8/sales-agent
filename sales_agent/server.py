#!/usr/bin/env python3
"""
Simple Flask server for Sales Agent API
No web interface - API only
"""

import os
import json
from flask import Flask, request, jsonify
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import the sales agent
try:
    from sales_agent.agent import sales_agent
    print("✅ Sales agent imported successfully")
except ImportError as e:
    print(f"❌ Error importing sales agent: {e}")
    sales_agent = None

app = Flask(__name__)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "sales_agent"})

@app.route('/query', methods=['POST'])
def process_query():
    """Process a query through the sales agent."""
    if not sales_agent:
        return jsonify({"error": "Sales agent not available"}), 500
    
    try:
        data = request.get_json()
        if not data or 'query' not in data:
            return jsonify({"error": "Missing 'query' in request body"}), 400
        
        query = data['query']
        print(f"📝 Processing query: {query}")
        
        # Process the query (this would need to be adapted based on your agent's interface)
        # For now, returning a placeholder response
        response = {
            "status": "success",
            "query": query,
            "response": f"Sales agent received query: {query}",
            "agent": "sales_agent"
        }
        
        return jsonify(response)
        
    except Exception as e:
        print(f"❌ Error processing query: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/', methods=['GET'])
def root():
    """Root endpoint with API information."""
    return jsonify({
        "service": "Sales Agent API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "query": "/query (POST)",
            "root": "/"
        },
        "note": "This is an API-only service. No web interface available."
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)
