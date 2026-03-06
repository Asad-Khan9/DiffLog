# 🚀 EXECUTION GUIDE - How to Run the AI Documentation Agent

## ⚡ Quick Start (3 Steps)

### Step 1: Install Dependencies

```bash
pip install langchain-core langchain-openai langgraph openai python-dotenv
```

### Step 2: Create `.env` File

Create a file named `.env` in the same directory:

```bash
OPENROUTER_API_KEY=sk-or-v1-your-actual-key-here
```

**Get your FREE OpenRouter API key:**
- Go to: https://openrouter.ai/
- Sign up (free)
- Copy your API key
- Paste it in the `.env` file

### Step 3: Run the Watcher

```bash
python smart_devlog.py <file_to_watch>
```

---

## 📝 Complete Example

Let's say you want to watch a file called `myapp.py`:

```bash
# 1. Install
pip install langchain-core langchain-openai langgraph openai python-dotenv

# 2. Create .env file with your API key
echo 'OPENROUTER_API_KEY=sk-or-v1-your-key-here' > .env

# 3. Run the watcher
python smart_devlog.py myapp.py
```

**That's it!** Now edit `myapp.py` and watch the magic happen.

---

## 🎯 Usage Examples

### Basic - Watch a file (checks every 60 seconds)
```bash
python smart_devlog.py script.py
```

### Check more frequently (every 10 seconds)
```bash
python smart_devlog.py script.py --interval 10
```

### Use custom documentation filename
```bash
python smart_devlog.py app.js --doc MY_DOCS.md
```

### Disable HTML diffs
```bash
python smart_devlog.py config.json --no-html
```

### Combine options
```bash
python smart_devlog.py main.py --interval 30 --doc CHANGELOG.md --no-html
```

---

## 📋 What Happens When You Run It

1. **System starts monitoring** the file
2. **You edit the file** and save changes
3. **System detects the change** automatically
4. **AI analyzes the diff** using LangGraph workflow
5. **Documentation is updated** in `DOCUMENTATION.md`
6. **Artifacts are saved:**
   - Snapshot in `snapshots/`
   - Diff in `diffs/`
   - HTML visualization in `html_diffs/`

---

## 📄 Output Files

After running, you'll have:

```
your-directory/
├── DOCUMENTATION.md              ← Main AI-generated docs
├── snapshots/                    ← File versions
│   └── myapp.py_20231031_143022.txt
├── diffs/                        ← Text diffs
│   └── myapp.py_20231031_143022.diff
└── html_diffs/                   ← Visual diffs
    └── myapp.py_20231031_143022.html
```

---

## 🛑 Stop the Watcher

Press **Ctrl+C** to stop.

---

## 🔧 Troubleshooting

### Problem: "No OpenRouter API key found"

**Solution:**
```bash
# Make sure .env file exists
ls -la .env

# Make sure it has the key
cat .env

# Should show:
OPENROUTER_API_KEY=sk-or-v1-...
```

### Problem: "Module not found"

**Solution:**
```bash
pip install langchain-core langchain-openai langgraph openai python-dotenv
```

### Problem: Documentation not updating

**Solution:**
- Make actual changes to the file (not just saving)
- Check the console for error messages
- Verify your API key is valid
- Check internet connection

---

## 💡 Pro Tips

1. **Start with 60s interval** when testing
2. **Use 10s interval** when actively coding
3. **Open DOCUMENTATION.md** in another window to see live updates
4. **Check html_diffs/** for visual representation of changes

---

## 🎬 Full Demo Workflow

```bash
# 1. Setup
pip install -r requirements.txt
echo 'OPENROUTER_API_KEY=sk-or-v1-your-key' > .env

# 2. Create a test file
echo 'def hello(): print("Hello")' > test.py

# 3. Start watching (10 second checks)
python smart_devlog.py test.py --interval 10

# 4. In another terminal, edit the file
echo 'def hello(): print("Hello World!")' > test.py

# 5. Watch the output - AI will analyze and document the change!
# Check DOCUMENTATION.md to see the generated docs
```

---

## ✨ Command Reference

```bash
# Basic
python smart_devlog.py <file>

# Options
python smart_devlog.py <file> --interval <seconds>
python smart_devlog.py <file> --doc <output_file>
python smart_devlog.py <file> --no-html

# Help
python smart_devlog.py --help
```

---

## 🎯 That's It!

You now have an AI agent that automatically maintains professional documentation of all your code changes.

**Questions?** Check the full README.md for detailed information.

---

**Happy Coding!** 🚀
