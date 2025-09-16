"""
Interactive Terminal Chat with OpenAI and AgentMind Memory

This creates an interactive chat session in your terminal where the AI
can remember and recall information using AgentMind Cloud API.

Requires:
- AGENTMIND_API_KEY in your .env file
- OPENAI_API_KEY in your .env file

Commands:
- Type normally to chat
- /memories - Show all stored memories
- /recall <query> - Search specific memories
- /clear - Clear conversation history (keeps memories)
- /forget - Clear all memories for this session
- /help - Show available commands
- /quit or exit - Exit the chat
"""

import os
import json
import sys
from typing import Dict, Any, List, Optional
from openai import OpenAI
from agentmind import Memory
from dotenv import load_dotenv
from datetime import datetime
import textwrap

# Load environment variables
load_dotenv()

# Initialize clients
memory = Memory(api_key=os.getenv("AGENTMIND_API_KEY"))
openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# User configuration, save memories with this user_id to partition them from other users
USER_ID = "terminal_user"

# Color codes for terminal output
class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    GRAY = '\033[90m'
    BOLD = '\033[1m'
    END = '\033[0m'

# AgentMind tools for OpenAI
AGENTMIND_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "remember_information",
            "description": "Store important information in long-term memory for future recall",
            "parameters": {
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "The information to remember"
                    },
                    "category": {
                        "type": "string",
                        "description": "Category of information",
                        "enum": ["personal", "work", "preferences", "facts", "tasks", "conversation", "other"]
                    },
                    "importance": {
                        "type": "number",
                        "description": "Importance score from 0 to 1",
                        "minimum": 0,
                        "maximum": 1
                    }
                },
                "required": ["content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "recall_information",
            "description": "Search and retrieve relevant information from memory",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "What to search for in memory"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of memories to retrieve",
                        "minimum": 1,
                        "maximum": 500
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "forget_information",
            "description": "Delete specific information from memory. First searches for matching memories, then deletes them.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query to find memories to delete (e.g., 'favorite team', 'timezone', 'meeting on tuesday 23rd April at 3pm')"
                    },
                    "confirm_all": {
                        "type": "boolean",
                        "description": "If true, delete all matching memories. If false, delete only the most relevant one.",
                        "default": False
                    }
                },
                "required": ["query"]
            }
        }
    }
]


def print_colored(text: str, color: str = Colors.END):
    """Print colored text to terminal"""
    print(f"{color}{text}{Colors.END}")


def remember_information(content: str, category: str = "conversation", importance: float = 0.5) -> Dict[str, Any]:
    """Store information in AgentMind"""
    try:
        memory_id = memory.remember(
            content=content,
            user_id=USER_ID,
            metadata={
                "category": category,
                "importance": importance,
                "source": "terminal_chat",
                "timestamp": datetime.now().isoformat()
            }
        )
        return {
            "success": True,
            "memory_id": memory_id,
            "message": f"Remembered: {content[:50]}..."
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def recall_information(query: str, limit: int = 5) -> Dict[str, Any]:
    """Retrieve information from AgentMind"""
    try:
        # Build kwargs conditionally
        recall_kwargs = {
            "query": query,
            "limit": limit,
            "strategy": "llm"  # Use LLM strategy for better semantic search
        }

        # Only add user_id if it's set (to filter by user)
        # Comment this out if you want to search ALL memories regardless of user
        if USER_ID:
            recall_kwargs["user_id"] = USER_ID

        response = memory.recall(**recall_kwargs)

        # Handle different response formats
        if isinstance(response, dict):
            # API returns dict with 'memories' key
            memories = response.get('memories', [])
        elif isinstance(response, list):
            # Direct list of memories
            memories = response
        else:
            memories = []

        # Format memories for better display
        formatted_memories = []
        for mem in memories:
            if isinstance(mem, dict):
                # Extract content from memory dict
                content = mem.get('content', mem.get('preview', str(mem)))
                formatted_memories.append(content)
            else:
                formatted_memories.append(str(mem))

        return {
            "success": True,
            "memories": formatted_memories,
            "count": len(formatted_memories),
            "message": f"Found {len(formatted_memories)} relevant memories"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def forget_information(query: str, confirm_all: bool = False) -> Dict[str, Any]:
    """Delete information from AgentMind using the package's forget method"""
    try:
        # Use the agentmind package's forget method - it handles API or local mode
        result = memory.forget(
            query=query,
            user_id=USER_ID,
            confirm_all=confirm_all,
            limit=10
        )

        # Handle different return types
        if isinstance(result, dict):
            return result
        elif isinstance(result, bool):
            # Legacy response for specific ID deletion
            return {
                "success": result,
                "deleted_count": 1 if result else 0,
                "message": "Memory deleted" if result else "Memory not found"
            }
        else:
            return {
                "success": False,
                "error": "Unexpected response from forget method",
                "deleted_count": 0
            }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "deleted_count": 0
        }


def process_tool_calls(tool_calls) -> List[Dict[str, Any]]:
    """Process OpenAI tool calls and execute AgentMind functions"""
    results = []

    for tool_call in tool_calls:
        function_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)

        # Show tool usage to user
        if function_name == "remember_information":
            print_colored(f"  📝 Storing: {arguments.get('content', '')[:50]}...", Colors.GRAY)
            result = remember_information(**arguments)
        elif function_name == "recall_information":
            print_colored(f"  🔍 Searching: {arguments.get('query', '')}", Colors.GRAY)
            result = recall_information(**arguments)
        elif function_name == "forget_information":
            print_colored(f"  🗑️  Forgetting: {arguments.get('query', '')}", Colors.GRAY)
            result = forget_information(**arguments)
        else:
            result = {"error": f"Unknown function: {function_name}"}

        results.append({
            "tool_call_id": tool_call.id,
            "role": "tool",
            "content": json.dumps(result)
        })

    return results


def chat_with_ai(user_input: str, conversation_history: List[Dict[str, str]]) -> str:
    """Process user input with OpenAI and AgentMind tools"""

    # Build messages
    messages = [
        {
            "role": "system",
            "content": """You are a helpful AI assistant with access to a persistent memory system.

You can remember important information and recall it in future conversations.
Be conversational and friendly. Use your memory tools when:
- The user shares personal information or preferences
- The user asks you to remember something
- You need context from earlier in our conversation
- The user asks what you remember

Keep responses concise for terminal chat."""
        }
    ]

    # Add conversation history (last 10 messages to avoid token limits)
    messages.extend(conversation_history[-10:])
    messages.append({"role": "user", "content": user_input})

    try:
        # Get response from OpenAI with tools
        response = openai_client.chat.completions.create(
            model="gpt-4",
            messages=messages,
            tools=AGENTMIND_TOOLS,
            tool_choice="auto",
            temperature=0.7
        )

        assistant_message = response.choices[0].message

        # Check if the assistant wants to use tools
        if assistant_message.tool_calls:
            # Execute tool calls
            tool_results = process_tool_calls(assistant_message.tool_calls)

            # Add assistant message and tool results
            messages.append({
                "role": "assistant",
                "content": assistant_message.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    } for tc in assistant_message.tool_calls
                ]
            })
            messages.extend(tool_results)

            # Get final response after tool execution
            final_response = openai_client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                temperature=0.7
            )

            return final_response.choices[0].message.content
        else:
            return assistant_message.content

    except Exception as e:
        return f"Error: {str(e)}"


def show_memories():
    """Display all memories for current session"""
    try:
        memories = memory.list(user_id=USER_ID, limit=20, include_data=True)

        if not memories:
            print_colored("No memories stored yet.", Colors.YELLOW)
            return

        print_colored("\n📚 Stored Memories:", Colors.BOLD)
        print_colored("-" * 50, Colors.GRAY)

        for i, mem in enumerate(memories, 1):
            if isinstance(mem, dict):
                content = mem.get('preview', mem.get('content', ''))[:100]
                # Try multiple ways to get the category
                category = 'unknown'
                if 'metadata' in mem:
                    if isinstance(mem['metadata'], dict):
                        category = mem['metadata'].get('category', 'unknown')
                    elif isinstance(mem['metadata'], str):
                        # Metadata might be JSON string
                        try:
                            import json
                            meta = json.loads(mem['metadata'])
                            category = meta.get('category', 'unknown')
                        except:
                            category = 'unknown'
                # Also check if category is at top level
                if category == 'unknown' and 'category' in mem:
                    category = mem.get('category', 'unknown')
                print(f"{Colors.BLUE}{i}.{Colors.END} [{category}] {content}")
            else:
                print(f"{Colors.BLUE}{i}.{Colors.END} {str(mem)[:100]}")

        print_colored("-" * 50, Colors.GRAY)

    except Exception as e:
        print_colored(f"Error listing memories: {e}", Colors.RED)


def search_memories(query: str):
    """Search for specific memories"""
    try:
        response = memory.recall(query=query, user_id=USER_ID, limit=5)

        # Handle different response formats from API vs local mode
        if isinstance(response, dict):
            # API returns dict with 'memories' key
            memories = response.get('memories', [])
        elif isinstance(response, list):
            # Local mode or direct list
            memories = response
        else:
            memories = []

        if not memories:
            print_colored(f"No memories found for: {query}", Colors.YELLOW)
            return

        print_colored(f"\n🔍 Search Results for '{query}':", Colors.BOLD)
        print_colored("-" * 50, Colors.GRAY)

        for i, mem in enumerate(memories, 1):
            if isinstance(mem, dict):
                content = mem.get('content', mem.get('preview', ''))
                # Try confidence or score for relevance
                score = mem.get('confidence', mem.get('score', mem.get('relevance', 0)))
                # Only show confidence/relevance if it's actually present and > 0
                if score > 0:
                    # Convert to percentage
                    percentage = score * 100
                    print(f"{Colors.BLUE}{i}.{Colors.END} (confidence: {percentage:.0f}%) {content[:100]}")
                else:
                    print(f"{Colors.BLUE}{i}.{Colors.END} {content[:100]}")
            elif isinstance(mem, str):
                # Memory might be returned as string
                print(f"{Colors.BLUE}{i}.{Colors.END} {mem[:100]}")
            else:
                print(f"{Colors.BLUE}{i}.{Colors.END} {str(mem)[:100]}")

        print_colored("-" * 50, Colors.GRAY)

    except Exception as e:
        print_colored(f"Error searching memories: {e}", Colors.RED)


def clear_all_memories():
    """Clear all memories for current user"""
    try:
        memories = memory.list(user_id=USER_ID, limit=100)
        count = 0

        for mem in memories:
            if isinstance(mem, dict) and 'id' in mem:
                memory.delete(mem['id'])
                count += 1

        print_colored(f"Cleared {count} memories.", Colors.GREEN)

    except Exception as e:
        print_colored(f"Error clearing memories: {e}", Colors.RED)


def show_help():
    """Display help information"""
    help_text = """
╔════════════════════════════════════════╗
║         Available Commands             ║
╠════════════════════════════════════════╣
║ /memories    - Show all stored memories║
║ /recall <q>  - Search for memories     ║
║ /clear       - Clear chat history      ║
║ /forget      - Delete all memories     ║
║ /help        - Show this help message  ║
║ /quit, exit  - Exit the chat           ║
╚════════════════════════════════════════╝
    """
    print_colored(help_text, Colors.BLUE)


def main():
    """Main chat loop"""
    print_colored("\n🤖 AI Chat with Memory (AgentMind + OpenAI)", Colors.BOLD)
    print_colored("=" * 50, Colors.GRAY)

    # Connection info
    api_key = os.getenv('AGENTMIND_API_KEY', '')

    # Get the actual base URL from the memory client
    if hasattr(memory, 'client') and memory.client:
        base_url = memory.client.base_url
    else:
        base_url = 'Local Mode (no API)'

    print(f"📡 AgentMind: {base_url}")
    if api_key:
        print(f"🔑 API Key: ...{api_key[-8:]}")
    print(f"👤 User: {USER_ID}")

    print_colored("=" * 50, Colors.GRAY)
    print_colored("Type /help for commands or 'exit' to quit\n", Colors.GRAY)

    conversation_history = []

    while True:
        try:
            # Get user input
            user_input = input(f"{Colors.GREEN}You:{Colors.END} ").strip()

            # Handle exit
            if user_input.lower() in ['exit', 'quit', '/quit']:
                print_colored("\nGoodbye! 👋", Colors.BLUE)
                break

            # Handle commands
            if user_input.startswith('/'):
                command = user_input.split()[0].lower()

                if command == '/help':
                    show_help()
                elif command == '/memories':
                    show_memories()
                elif command == '/recall':
                    query = ' '.join(user_input.split()[1:])
                    if query:
                        search_memories(query)
                    else:
                        print_colored("Usage: /recall <search query>", Colors.YELLOW)
                elif command == '/clear':
                    conversation_history = []
                    print_colored("Conversation history cleared.", Colors.GREEN)
                elif command == '/forget':
                    confirm = input("Are you sure you want to delete all memories? (yes/no): ")
                    if confirm.lower() == 'yes':
                        clear_all_memories()
                else:
                    print_colored(f"Unknown command: {command}", Colors.RED)
                continue

            # Regular chat
            if user_input:
                # Get AI response
                print(f"{Colors.BLUE}AI:{Colors.END} ", end="", flush=True)
                response = chat_with_ai(user_input, conversation_history)

                # Wrap long lines for better terminal display
                wrapped = textwrap.fill(response, width=80, subsequent_indent="    ")
                print(wrapped)

                # Update conversation history
                conversation_history.append({"role": "user", "content": user_input})
                conversation_history.append({"role": "assistant", "content": response})

                print()  # Empty line for readability

        except KeyboardInterrupt:
            print_colored("\n\nInterrupted. Type 'exit' to quit.", Colors.YELLOW)
        except Exception as e:
            print_colored(f"Error: {e}", Colors.RED)


if __name__ == "__main__":
    # Check for required API keys
    if not os.getenv("OPENAI_API_KEY"):
        print_colored("ERROR: OPENAI_API_KEY not found in environment", Colors.RED)
        print("Please set your OpenAI API key in .env file")
        sys.exit(1)

    if not os.getenv("AGENTMIND_API_KEY"):
        print_colored("WARNING: AGENTMIND_API_KEY not found", Colors.YELLOW)
        print("Using demo mode (memories may not persist)")

    main()