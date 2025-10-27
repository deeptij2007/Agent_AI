"""
Minimal ReAct Agent Implementation
A from-scratch implementation of a basic agent loop
"""

import re
from typing import List, Dict, Any, Optional
import anthropic
import os


class MinimalAgent:
    """
    A basic ReAct-style agent that can think and use tools.
    
    The agent follows this loop:
    1. Think about the task
    2. Decide on an action
    3. Execute the action
    4. Observe the result
    5. Repeat until done
    """
    
    def __init__(self, api_key: Optional[str] = None, max_iterations: int = 10):
        """
        Initialize the agent.
        
        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
            max_iterations: Maximum number of think-act cycles
        """
        self.client = anthropic.Anthropic(api_key=api_key or os.environ.get('ANTHROPIC_API_KEY'))
        self.max_iterations = max_iterations
        self.conversation_history: List[Dict[str, str]] = []
        
        # Available tools
        self.tools = {
            'calculate': self.calculate,
            'search': self.mock_search,
        }
    
    def calculate(self, expression: str) -> str:
        """
        Safely evaluate a mathematical expression.
        
        Args:
            expression: Math expression like "2 + 2" or "10 * 5"
            
        Returns:
            Result as a string
        """
        try:
            # Only allow safe mathematical operations
            allowed_chars = set('0123456789+-*/().%** ')
            if not all(c in allowed_chars for c in expression):
                return "Error: Invalid characters in expression"
            
            # Safe evaluation
            result = eval(expression, {"__builtins__": {}}, {})
            return str(result)
        except Exception as e:
            return f"Error: {str(e)}"
    
    def mock_search(self, query: str) -> str:
        """
        Mock search tool with hardcoded responses.
        
        Args:
            query: Search query
            
        Returns:
            Mock search result
        """
        # Simple keyword-based responses
        knowledge_base = {
            'paris': 'Paris is the capital of France, with a population of about 2.2 million in the city proper.',
            'france': 'France is a country in Western Europe with a population of about 67 million.',
            'eiffel tower': 'The Eiffel Tower is a wrought-iron lattice tower in Paris, built in 1889.',
            'python': 'Python is a high-level programming language created by Guido van Rossum.',
            'moon': 'The Moon is Earth\'s only natural satellite, at an average distance of 384,400 km.',
        }
        
        query_lower = query.lower()
        for keyword, response in knowledge_base.items():
            if keyword in query_lower:
                return response
        
        return f"No information found for: {query}"
    
    def create_prompt(self, task: str) -> str:
        """
        Create the system prompt that teaches the agent how to behave.
        
        Args:
            task: The user's task
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""You are a helpful agent that can think and use tools to solve tasks.

Available tools:
- calculate: Evaluate mathematical expressions. Usage: calculate: 2 + 2
- search: Search for information. Usage: search: what is Paris

You must follow the ReAct (Reason + Act) pattern with this EXACT format:

Thought: [Your reasoning about what to do next]
Action: [tool_name]: [input to the tool]

After you take an action, you will receive an observation:
Observation: [Result from the tool]

Then continue with another Thought, or provide your final answer:

Thought: [Reasoning based on the observation]
Action: [tool_name]: [input]  (if you need another action)

OR

Thought: [Your reasoning about why you're done]
Answer: [Your final answer to the user]

IMPORTANT: 
- The cycle is: Thought → Action → Observation → Thought → Action → Observation → ...
- Always start with "Thought:" 
- After each "Action:", wait for the "Observation:" before continuing
- Use "Answer:" only when you have the final answer
- Only output ONE Thought and ONE Action per turn
- Never make up observations - always wait for the real tool result

Task: {task}
"""
        return prompt
    
    def parse_response(self, response: str) -> Dict[str, str]:
        """
        Parse the LLM's response to extract thought, action, or answer.
        
        Args:
            response: Raw LLM response text
            
        Returns:
            Dictionary with parsed components
        """
        result = {
            'thought': '',
            'action': '',
            'action_input': '',
            'answer': ''
        }
        
        # Extract thought
        thought_match = re.search(r'Thought:\s*(.+?)(?=\n(?:Action|Answer):|$)', response, re.DOTALL | re.IGNORECASE)
        if thought_match:
            result['thought'] = thought_match.group(1).strip()
        
        # Extract action
        action_match = re.search(r'Action:\s*(\w+):\s*(.+?)(?=\n|$)', response, re.IGNORECASE)
        if action_match:
            result['action'] = action_match.group(1).strip()
            result['action_input'] = action_match.group(2).strip()
        
        # Extract answer
        answer_match = re.search(r'Answer:\s*(.+)', response, re.DOTALL | re.IGNORECASE)
        if answer_match:
            result['answer'] = answer_match.group(1).strip()
        
        return result
    
    def execute_action(self, action: str, action_input: str) -> str:
        """
        Execute a tool action.
        
        Args:
            action: Name of the tool
            action_input: Input to pass to the tool
            
        Returns:
            Observation from the tool
        """
        if action not in self.tools:
            return f"Error: Unknown action '{action}'. Available actions: {', '.join(self.tools.keys())}"
        
        try:
            result = self.tools[action](action_input)
            return result
        except Exception as e:
            return f"Error executing {action}: {str(e)}"
    
    def run(self, task: str, verbose: bool = True) -> str:
        """
        Run the agent on a task.
        
        Args:
            task: The task to solve
            verbose: Whether to print intermediate steps
            
        Returns:
            Final answer
        """
        # Initialize conversation with the task
        prompt = self.create_prompt(task)
        self.conversation_history = [{"role": "user", "content": prompt}]
        
        if verbose:
            print(f"\n{'='*60}")
            print(f"TASK: {task}")
            print(f"{'='*60}\n")
        
        for iteration in range(self.max_iterations):
            if verbose:
                print(f"\n--- Iteration {iteration + 1} ---")
            
            # Get LLM response
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                messages=self.conversation_history
            )
            
            response_text = response.content[0].text
            
            if verbose:
                print(f"\nLLM Response:\n{response_text}")
            
            # Add to history
            self.conversation_history.append({
                "role": "assistant",
                "content": response_text
            })
            
            # Parse the response
            parsed = self.parse_response(response_text)
            
            # Check if we have a final answer
            if parsed['answer']:
                if verbose:
                    print(f"\n{'='*60}")
                    print(f"FINAL ANSWER: {parsed['answer']}")
                    print(f"{'='*60}\n")
                return parsed['answer']
            
            # Execute action if present
            if parsed['action']:
                observation = self.execute_action(parsed['action'], parsed['action_input'])
                
                if verbose:
                    print(f"\nObservation: {observation}")
                
                # Add observation to conversation
                self.conversation_history.append({
                    "role": "user",
                    "content": f"Observation: {observation}"
                })
            else:
                # No action and no answer - agent is confused
                if verbose:
                    print("\nWarning: No action or answer found in response")
                break
        
        return "Error: Max iterations reached without finding an answer"


def main():
    """Run example tasks"""
    
    # Initialize agent
    agent = MinimalAgent()
    
    # Example 1: Simple calculation
    print("\n" + "="*60)
    print("EXAMPLE 1: Math Problem")
    print("="*60)
    answer = agent.run("What is 25 * 4 + 17?")
    
    # Example 2: Information retrieval
    print("\n" + "="*60)
    print("EXAMPLE 2: Information Lookup")
    print("="*60)
    agent2 = MinimalAgent()  # Fresh agent
    answer = agent2.run("What is the capital of France and what is its population?")
    
    # Example 3: Multi-step reasoning
    print("\n" + "="*60)
    print("EXAMPLE 3: Multi-step Task")
    print("="*60)
    agent3 = MinimalAgent()  # Fresh agent
    answer = agent3.run("If the Eiffel Tower was built in 1889, how many years ago was that from 2025?")


if __name__ == "__main__":
    main()