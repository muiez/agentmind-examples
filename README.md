# AgentMind + OpenAI Interactive Chat Example

This example demonstrates how to build an AI assistant with persistent memory using AgentMind and OpenAI. The assistant can remember information across conversations and recall it when needed.

## Features

- 🧠 **Persistent Memory**: The AI remembers important information across sessions
- 💬 **Natural Conversations**: Chat naturally while the AI manages its memory
- 🔍 **Smart Recall**: The AI automatically searches its memory for relevant context
- 📚 **Memory Management**: View, search, and manage stored memories
- 🎯 **Categorized Storage**: Memories are automatically categorized (personal, work, preferences, etc.)

## Prerequisites

- Python 3.7 or higher
- An OpenAI API key
- An AgentMind API key

## Installation

1. **Clone or download this example**

2. **Install required packages:**
```bash
pip install agentmind openai python-dotenv
```

## Configuration

1. **Create a `.env` file** in the project directory:
```bash
touch .env
```

2. **Add your API keys** to the `.env` file:
```env
OPENAI_API_KEY=sk-...your-openai-key...
AGENTMIND_API_KEY=am_...your-agentmind-key...
```

### Getting API Keys

#### OpenAI API Key
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign in or create an account
3. Navigate to API keys section
4. Create a new secret key
5. Copy and save it securely

#### AgentMind API Key
1. Visit [AgentMind](https://agent-mind.com)
2. Sign up for an account
3. Go to your dashboard
4. Generate an API key
5. Copy and save it securely

## Running the Example

```bash
python agentmind_openai.py
```

## How to Use

### Basic Chat
Simply type your messages naturally. The AI will automatically:
- Remember important information you share
- Recall relevant context when answering questions
- Maintain context across the conversation

### Example Conversation
```
You: My name is Sarah and I work at TechCorp
AI: 📝 Storing: My name is Sarah and I work at TechCorp
    Nice to meet you, Sarah! I'll remember that you work at TechCorp.

You: I prefer morning meetings before 10am
AI: 📝 Storing: I prefer morning meetings before 10am
    Got it! I'll remember you prefer morning meetings before 10am.

You: What do you know about my work preferences?
AI: 🔍 Searching: work preferences
    Based on what you've told me, you work at TechCorp and prefer morning
    meetings before 10am.
```

### Available Commands

| Command | Description |
|---------|-------------|
| `/memories` | Show all stored memories |
| `/recall <query>` | Search for specific memories |
| `/clear` | Clear conversation history (keeps memories) |
| `/forget` | Delete all memories for this session |
| `/help` | Show available commands |
| `/quit` or `exit` | Exit the chat |

### Command Examples

**View all memories:**
```
You: /memories

📚 Stored Memories:
--------------------------------------------------
1. [personal] My name is Sarah
2. [work] I work at TechCorp
3. [preferences] I prefer morning meetings before 10am
--------------------------------------------------
```

**Search memories:**
```
You: /recall work

🔍 Search Results for 'work':
--------------------------------------------------
1. (confidence: 95%) I work at TechCorp
2. (confidence: 82%) I prefer morning meetings before 10am
--------------------------------------------------
```

## How It Works

1. **Memory Storage**: When you share information, the AI uses AgentMind to store it with metadata like category, importance, and timestamp.

2. **Intelligent Recall**: The AI automatically searches its memory when responding to questions, using semantic search to find relevant information.

3. **Context Preservation**: Memories persist across sessions, so the AI remembers you even after restarting the program.

4. **Privacy**: Memories are partitioned by user ID, keeping your information separate and secure.

## Architecture

```
User Input
    ↓
OpenAI GPT-4 (with function calling)
    ↓
AgentMind Tools (remember/recall/forget)
    ↓
AgentMind Cloud API
    ↓
Persistent Memory Storage
```

## Customization

### Change the User ID
Edit line 39 in the script:
```python
USER_ID = "your_custom_user_id"
```

### Adjust Memory Categories
Modify the categories in the `AGENTMIND_TOOLS` definition (line 68):
```python
"enum": ["personal", "work", "preferences", "facts", "tasks", "conversation", "other"]
```

### Change AI Model
Update the model in `chat_with_ai` function (line 302):
```python
model="gpt-4"  # Can use "gpt-3.5-turbo" for faster/cheaper responses
```

## Troubleshooting

### "API key not found" error
- Ensure your `.env` file is in the same directory as the script
- Check that your API keys are correctly formatted
- Verify there are no extra spaces or quotes around the keys

### "Rate limit exceeded" error
- Wait a moment and try again
- Consider upgrading your API plan
- Reduce the frequency of requests

### Memories not persisting
- Verify your AgentMind API key is valid
- Check your internet connection
- Ensure you're using the same USER_ID across sessions

## Cost Considerations

- **OpenAI**: Charges per token (GPT-4 is more expensive than GPT-3.5-turbo)
- **AgentMind**: Check current pricing at agent-mind.com
- Consider implementing rate limiting for production use

## Security Notes

- Never commit your `.env` file to version control
- Keep your API keys secure and rotate them regularly
- Consider implementing user authentication for production deployments
- Be mindful of what information you store in memory

## Support

- AgentMind Documentation: [docs.agent-mind.com](https://docs.agent-mind.com)
- OpenAI Documentation: [platform.openai.com/docs](https://platform.openai.com/docs)
- Report issues: [GitHub Issues](https://github.com/agentmind/agentmind-python/issues)

## License

This example is provided as-is for educational purposes. Feel free to modify and use it in your own projects.