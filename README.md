# 🤖 AI Documentation Agent with File Watcher

An intelligent file monitoring system that automatically maintains professional, living documentation of your code changes using LangGraph and AI.

## 🎯 Features

- **Intelligent File Monitoring**: Watches files for changes in real-time
- **AI-Powered Analysis**: Uses LangGraph workflow to analyze code changes
- **Professional Documentation**: Automatically generates and maintains structured markdown documentation
- **Smart Merging**: Intelligently integrates new changes into existing documentation
- **Multiple Artifacts**: Generates snapshots, diffs, and HTML visualizations
- **Flexible Configuration**: Customizable intervals, documentation paths, and more

## 📋 Requirements

- Python 3.8+
- OpenRouter API key (free tier available) OR OpenAI API key

## 🚀 Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### 2. Setup API Key

Create a `.env` file:

```bash
# Copy the example
cp .env.example .env

# Edit .env and add your API key
# For OpenRouter (recommended - free tier):
OPENROUTER_API_KEY=sk-or-v1-your-key-here

# OR for OpenAI:
OPENAI_API_KEY=sk-your-openai-key-here
```

**Get your OpenRouter API key:**
1. Go to https://openrouter.ai/
2. Sign up (free)
3. Get your API key from the dashboard
4. The system uses the free Llama 3.3 70B model by default

### 3. Run the File Watcher

**Basic usage:**
```bash
python smart_devlog.py <file_to_watch>
```

**Examples:**

```bash
# Watch a Python script (checks every 60 seconds by default)
python smart_devlog.py myapp.py

# Check more frequently (every 10 seconds)
python smart_devlog.py script.py --interval 10

# Custom documentation file
python smart_devlog.py app.js --doc APP_DOCS.md

# Disable HTML diff generation
python smart_devlog.py config.json --no-html

# Combine options
python smart_devlog.py main.py --interval 30 --doc CHANGELOG.md
```

## 📖 Command Line Options

```
usage: smart_devlog.py [-h] [--interval INTERVAL] [--doc DOC] [--no-html] file

positional arguments:
  file                 File to watch for changes

optional arguments:
  -h, --help           Show help message
  --interval INTERVAL  Seconds between checks (default: 60)
  --doc DOC           Documentation file path (default: DOCUMENTATION.md)
  --no-html           Disable HTML diff generation
```

## 📁 Generated Files & Folders

When running, the system creates:

```
your-project/
├── DOCUMENTATION.md          # Main AI-generated documentation
├── snapshots/               # File snapshots at each change
│   └── myapp.py_20231031_143022.txt
├── diffs/                   # Text diff files
│   └── myapp.py_20231031_143022.diff
└── html_diffs/              # Visual HTML diffs
    └── myapp.py_20231031_143022.html
```

## 🔧 How It Works

### LangGraph Workflow

The system uses a 4-node LangGraph workflow:

```
1. Analyze Change
   ↓
2. Generate Documentation Entry
   ↓
3. Merge with Existing Documentation
   ↓
4. Format & Validate
```

### Documentation Structure

The generated documentation includes:

- **Overview**: High-level project summary
- **Change Summary**: Recent activity overview
- **Recent Changes**: Detailed change log
- **Architecture Changes**: System design updates
- **Bug Fixes**: Issue resolutions
- **Configuration Changes**: Config modifications
- **Technical Notes**: Implementation details
- **Code Snippets**: Example code with explanations

### Example Documentation Output

```markdown
# 📘 Code Evolution Documentation

**Project:** myapp.py  
**Last Updated:** 2023-10-31 14:30:22

---

## 🔧 Recent Changes

### [FEATURE] Added error handling for user input validation

**Date:** 2023-10-31 14:30:22  
**File:** `myapp.py`

**What Changed:**  
Added try-catch blocks around user input processing to handle 
invalid data gracefully. The system now validates input types 
and provides clear error messages.

**Why This Matters:**  
Prevents application crashes from malformed input and improves 
user experience with helpful error feedback.

**Code Example:**
```python
try:
    user_input = int(input("Enter number: "))
    process_input(user_input)
except ValueError:
    print("Error: Please enter a valid number")
```

**Technical Notes:**
- Validates input type before processing
- Returns informative error messages
- Prevents application crashes
---
```

## 🎨 Customization

### Using Different AI Models

**Edit `doc_agent.py`** to change the model:

```python
# For OpenAI GPT-4
self.llm = ChatOpenAI(
    model="gpt-4",
    temperature=0.3
)

# For different OpenRouter models
self.llm = ChatOpenAI(
    base_url="https://openrouter.ai/api/v1",
    model="anthropic/claude-3-sonnet",  # Change this
    temperature=0.3
)
```

### Adjusting Documentation Style

Modify the prompts in `doc_agent.py`:
- `analyze_change()` - Controls analysis depth
- `generate_documentation_entry()` - Controls entry format
- `merge_documentation()` - Controls merging behavior

## 🛑 Stopping the Watcher

Press **Ctrl+C** to stop monitoring. The system will display:
- Total changes detected
- Path to documentation file

## 📊 Example Workflow

1. **Start the watcher:**
   ```bash
   python smart_devlog.py myapp.py --interval 30
   ```

2. **Edit your file** (`myapp.py`)

3. **System automatically:**
   - Detects the change
   - Generates diff
   - Analyzes with AI
   - Updates documentation
   - Saves all artifacts

4. **Check your documentation:**
   ```bash
   cat DOCUMENTATION.md
   ```

## 🔍 Troubleshooting

### "No OpenRouter API key found"
- Make sure `.env` file exists in the same directory
- Check that the API key is correctly formatted
- Verify the key starts with `sk-or-v1-`

### "Error in documentation workflow"
- Check your internet connection
- Verify API key is valid
- Ensure you have API credits/quota
- Check `requirements.txt` packages are installed

### "Cannot read file - appears to be binary"
- The system only works with text files
- Binary files (images, compiled code) are not supported

### Documentation not updating
- Check that changes are actually being made to the file
- Verify the diff contains meaningful changes
- Check console output for error messages

## 🏗️ Project Structure

```
.
├── doc_agent.py          # LangGraph documentation agent
├── smart_devlog.py       # File watcher + CLI
├── requirements.txt      # Python dependencies
├── .env                  # API keys (create this)
├── .env.example          # Example env file
└── README.md            # This file
```

## 💡 Tips

1. **Start with longer intervals** (60s) when testing
2. **Use short intervals** (5-10s) during active development
3. **Review the HTML diffs** for visual change understanding
4. **Check snapshots** to see file history
5. **Customize prompts** in `doc_agent.py` for your needs

## 🤝 Contributing

Feel free to modify and extend:
- Add new documentation sections
- Integrate with Git commits
- Add Slack/Discord notifications
- Create web dashboard for documentation
- Add support for multiple file watching

## 📝 License

Open source - use as you wish!

## 🆘 Support

If you encounter issues:
1. Check the troubleshooting section
2. Verify your API key is valid
3. Ensure all dependencies are installed
4. Check Python version (3.8+)

---

**Happy Coding with AI Documentation!** 🚀
