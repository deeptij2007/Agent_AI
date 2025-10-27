"""
    Tests for the Minimal Agent
    Run with: python test_agent.py
"""
from minimal_agent import MinimalAgent
import os

def test_parser():
    """Test the response parsing logic"""
    print("\n" + "="*60)
    print("TEST 1: Response Parsing")
    print("="*60)
    
    agent = MinimalAgent()
    
    # Test 1: Parse thought and action
    response1 = """Thought: I need to calculate this
Action: calculate: 2 + 2"""
    
    parsed = agent.parse_response(response1)
    print(parsed)
    assert parsed['thought'] == "I need to calculate this", "Failed to parse thought"
    assert parsed['action'] == "calculate", "Failed to parse action"
    assert parsed['action_input'] == "2 + 2", "Failed to parse action input"
    print("✓ Thought + Action parsing works")
    
    # Test 2: Parse answer
    response2 = """Thought: I have the answer now
    Answer: The result is 42"""
    
    parsed = agent.parse_response(response2)
    assert parsed['answer'] == "The result is 42", "Failed to parse answer"
    print("✓ Answer parsing works")
    
    # Test 3: Parse thought only
    response3 = """Thought: Let me think about this problem"""
    
    parsed = agent.parse_response(response3)
    assert parsed['thought'] == "Let me think about this problem", "Failed to parse thought only"
    print("✓ Thought-only parsing works")
    
    print("\n✓ All parsing tests passed!\n")


def test_tools():
    """Test individual tools"""
    print("\n" + "="*60)
    print("TEST 2: Tool Execution")
    print("="*60)
    
    agent = MinimalAgent()

    # test calculator

    result=agent.calculate("10+5")
    assert result=="15", f"Calculator failed: got {result}"
    print("✓ Calculator works for addition")
    
    result = agent.calculate("10 * 5")
    assert result == "50", f"Calculator failed: got {result}"
    print("✓ Calculator works for multiplication")
    
    result = agent.calculate("10 / 2")
    assert result == "5.0", f"Calculator failed: got {result}"
    print("✓ Calculator works for division")

    # test search
    result=agent.mock_search("Paris")
    assert "capital of France" in result, f"Search failed: got {result}"
    print("✓ Search works for Paris")
    
    result = agent.mock_search("moon")
    assert "satellite" in result, f"Search failed: got {result}"
    print("✓ Search works for Moon")

    # test error handling
    result = agent.calculate("import os")
    assert "Error" in result or "Invalid" in result, "Calculator should reject dangerous input"
    print("✓ Calculator rejects dangerous input")
    
    print("\n✓ All tool tests passed!\n")

def test_simple_task():
    """Test agent on a simple task that doesnt require API key"""
    print("\n" + "="*60)
    print("TEST 3: Simple Task (requires API key)")
    print("="*60)
    
    if not os.environ.get('CLAUDE_API_KEY'):
        print("⚠ Skipping - ANTHROPIC_API_KEY not set")
        print("Set it with: export ANTHROPIC_API_KEY='your-key'")
        return
    
    try:
        agent = MinimalAgent(max_iterations=5)
        answer = agent.run("What is 7 * 8?", verbose=False)
        
        # The answer should contain 56
        assert "56" in answer, f"Agent gave wrong answer: {answer}"
        print("✓ Agent correctly solved: 7 * 8 = 56")
        print(f"  Agent's answer: {answer}")
        
    except Exception as e:
        print(f"✗ Test failed with error: {e}")
        return
    
    print("\n✓ Simple task test passed!\n")

    
if __name__ == "__main__":
    """Run all tests"""
    print("\n" + "="*60)
    print("RUNNING ALL TESTS")
    print("="*60)

    test_parser()
    test_tools()
    test_simple_task()

    print("\n" + "="*60)
    print("ALL TESTS COMPLETE!")
    print("="*60 + "\n")

