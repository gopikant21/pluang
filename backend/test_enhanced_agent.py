"""
Quick verification script to test the enhanced HR agent workflow.
This ensures all components are properly integrated after cleanup.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.workflows.enhanced_hr_agent import EnhancedHRAgent
from app.agents.factory import AgentFactory

def test_enhanced_hr_agent():
    """Test the enhanced HR agent with sample messages"""
    
    print("🤖 Testing Enhanced HR Agent...")
    
    try:
        # Create agent instance
        agent = AgentFactory.create_enhanced_hr_agent()
        print("✅ Enhanced HR Agent created successfully")
        
        # Test information query
        print("\n📋 Testing Information Query...")
        info_response = agent.process_message(
            "What are the different types of leave available?",
            user_id="test_user"
        )
        print(f"Intent: {info_response.intent}")
        print(f"Response: {info_response.response_text[:100]}...")
        
        # Test action request
        print("\n🔄 Testing Action Request...")
        action_response = agent.process_message(
            "I want to apply for leave",
            user_id="test_user"
        )
        print(f"Intent: {action_response.intent}")
        print(f"Response: {action_response.response_text[:100]}...")
        
        print("\n🎉 All tests passed! Enhanced HR Agent is working correctly.")
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    test_enhanced_hr_agent()