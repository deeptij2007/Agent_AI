# Project 1.1: Minimal Agent Loop

A from-scratch implementation of a basic ReAct-style agent.

## What You'll Learn

1. **The Agent Loop**: How agents cycle through thinking, acting, and observing
2. **Prompt Engineering**: Structuring prompts to get consistent tool usage
3. **Action Parsing**: Extracting structured data from LLM text outputs
4. **Tool Execution**: Managing a registry of tools and executing them safely
5. **Conversation History**: Maintaining context across multiple turns

## Architecture

```
┌─────────────────────────────────────────┐
│           User Task Input               │
└──────────────┬──────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│         Create Initial Prompt            │
│  (System instructions + Available tools) │
└──────────────┬───────────────────────────┘
               │
               ▼
       ┌───────────────┐
       │  ReAct Loop   │
       │ (Max N times) │
       └───────┬───────┘
               │
        ┌──────▼──────┐
        │   THINK     │ ◄─────────────┐
        │ (Reasoning) │                │
        └──────┬──────┘                │
               │                       │
               ▼                       │
        ┌─────────────┐                │
        │Parse Output │                │
        └──────┬──────┘                │
               │                       │
         ┌─────┴─────┐                 │
         │           │                 │
    ┌────▼───┐  ┌───▼────┐            │
    │ Answer │  │  ACT   │            │
    │ (Done) │  │(Action)│            │
    └────┬───┘  └───┬────┘            │
         │          │                 │
         │     ┌────▼─────┐           │
         │     │ Execute  │           │
         │     │   Tool   │           │
         │     └────┬─────┘           │
         │          │                 │
         │     ┌────▼──────┐          │
         │     │  OBSERVE  │          │
         │     │ (Result)  │──────────┘
         │     └───────────┘
         │
         ▼
    ┌────────┐
    │ Return │
    │ Answer │
    └────────┘
```

**The Three Steps of ReAct:**
1. **THINK** (Thought): LLM reasons about what to do
2. **ACT** (Action): Tool is executed based on the decision
3. **OBSERVE** (Observation): Result is fed back to the LLM

## Key Components

### 1. MinimalAgent Class
The main agent that orchestrates everything.

**Key Methods:**
- `__init__()`: Set up API client and tools
- `run()`: Main loop that executes the ReAct cycle
- `create_prompt()`: Build the system prompt with instructions
- `parse_response()`: Extract structured data from LLM responses
- `execute_action()`: Run the requested tool

### 2. Tools
Simple functions the agent can call:
- `calculate`: Safe math evaluation
- `mock_search`: Keyword-based information lookup

### 3. Conversation History
A list of messages that maintains context between agent turns.

### 4. Action Parser
Regex-based extraction of:
- Thought (reasoning)
- Action (tool name + input)
- Answer (final response)

## Expected Output Format

The agent follows the proper **ReAct pattern** (Reason + Act):

```
Thought: I need to calculate 25 * 4 first, then add 17
Action: calculate: 25 * 4

Observation: 100

Thought: Now I need to add 17 to get the final result
Action: calculate: 100 + 17

Observation: 117

Thought: I have the final answer now
Answer: 117
```

**Key Pattern: Thought → Action → Observation → Thought → Action → Observation → Answer**

The "Observation" comes from the system executing the tool, not from the LLM. This is crucial to the ReAct pattern!

## Installation

```bash
pip install -r requirements.txt
```

Set your API key:
```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

## Usage

Run the examples:
```bash
python minimal_agent.py
```

Or use in your own code:
```python
from minimal_agent import MinimalAgent

agent = MinimalAgent()
answer = agent.run("What is 15 + 27?")
print(answer)
```

## Learning Exercises

### Exercise 1: Add a New Tool
Add a `reverse_string` tool that reverses text:
```python
def reverse_string(self, text: str) -> str:
    return text[::-1]
```

Don't forget to:
1. Add it to `self.tools` in `__init__`
2. Document it in the prompt

### Exercise 2: Improve Error Handling
What happens if the LLM returns malformed output? Add validation:
- Check if parsed values are empty
- Handle missing "Thought:" or "Action:" prefixes
- Add retry logic

### Exercise 3: Add Logging
Track:
- Number of iterations used
- Which tools were called
- Total tokens consumed
- Time taken

### Exercise 4: Experiment with Prompts
Try different prompt formats:
- XML tags instead of "Thought:", "Action:", "Answer:"
- JSON output format
- More or less detailed instructions

Which format gives the most reliable parsing?

## Common Issues & Solutions

### Issue 1: Agent loops without answering
**Cause**: LLM doesn't follow the format
**Solution**: Make the prompt more explicit, add examples

### Issue 2: Action parsing fails
**Cause**: Regex doesn't match LLM output
**Solution**: Print raw LLM responses, adjust regex patterns

### Issue 3: Max iterations reached
**Cause**: Agent can't solve the task with available tools
**Solution**: Check if the right tools exist, or increase max_iterations

## Next Steps

After completing this project, you'll:
1. Add real tools (Wikipedia, Google Search) in Project 1.2
2. Improve robustness with retry logic in Project 1.3
3. Understand why frameworks like LangChain exist (they solve these problems!)

## Key Takeaways

- **Agents are loops**: The same pattern repeats until completion
- **Prompts are critical**: Small changes can break or fix everything
- **Parsing is fragile**: LLMs don't always follow formats perfectly
- **Tools are functions**: Just Python functions with clear inputs/outputs
- **History matters**: Each observation informs the next thought

---

**Time to Complete**: ~2 hours
**Difficulty**: Beginner
**Prerequisites**: Basic Python, API usage
