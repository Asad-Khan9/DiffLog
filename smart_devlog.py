"""
Intelligent File Watcher with AI Documentation Agent
Monitors files and maintains professional living documentation using LangGraph
"""

import os
import time
import hashlib
import argparse
from datetime import datetime
from difflib import unified_diff, HtmlDiff
from dotenv import load_dotenv

# Import our documentation agent

try:
    from doc_agent import process_change, save_documentation
    print("Using LangGraph documentation agent")
except ImportError:
    print("ERROR: Could not import documentation agent!")
    exit(1)

load_dotenv()

# ============================================================================
# CONFIGURATION
# ============================================================================

SNAPSHOT_DIR = "snapshots"
DIFF_DIR = "diffs"
HTML_DIFF_DIR = "html_diffs"
DOCUMENTATION_FILE = "DOCUMENTATION.md"


# ============================================================================
# FILE MONITORING FUNCTIONS
# ============================================================================

def generate_hash(path):
    """Generate SHA256 hash of file"""
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_file(path):
    """Read file and return lines"""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.readlines()
    except UnicodeDecodeError:
        print(f"⚠️  Cannot read {path} - appears to be binary file")
        return None
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return None


def generate_diff(old, new):
    """Generate unified diff between two file versions"""
    return list(unified_diff(old, new, fromfile='previous', tofile='current'))


def generate_html_diff(old, new, filename):
    """Generate HTML diff visualization"""
    os.makedirs(HTML_DIFF_DIR, exist_ok=True)
    
    d = HtmlDiff()
    old_lines = [line.rstrip('\n') for line in old] if old else []
    new_lines = [line.rstrip('\n') for line in new] if new else []
    
    html_diff = d.make_file(
        old_lines, 
        new_lines,
        fromdesc='Previous Version',
        todesc='Current Version',
        context=True,
        numlines=3
    )
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_filename = os.path.basename(filename)
    output_path = os.path.join(HTML_DIFF_DIR, f"{base_filename}_{timestamp}.html")
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_diff)
    
    print(f"   📊 HTML diff: {output_path}")
    return output_path


def save_snapshot(content, filename):
    """Save snapshot of file content"""
    os.makedirs(SNAPSHOT_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_filename = os.path.basename(filename)
    path = os.path.join(SNAPSHOT_DIR, f"{base_filename}_{timestamp}.txt")
    
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(content)
    
    print(f"   💾 Snapshot: {path}")
    return path


def save_diff_file(diff, filename):
    """Save diff to file"""
    os.makedirs(DIFF_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_filename = os.path.basename(filename)
    path = os.path.join(DIFF_DIR, f"{base_filename}_{timestamp}.diff")
    
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(diff)
    
    print(f"   📝 Diff file: {path}")
    return path


# ============================================================================
# MAIN WATCH FUNCTION
# ============================================================================

def watch_with_documentation(
    file_path: str, 
    interval: int = 60,
    doc_path: str = DOCUMENTATION_FILE,
    enable_html_diff: bool = True,
    openrouter_key: str = None,
    groq_key: str = None
):
    """
    Watch a file and maintain intelligent documentation of changes
    
    Args:
        file_path: Path to file to watch
        interval: Seconds between checks
        doc_path: Path to documentation file
        enable_html_diff: Whether to generate HTML diffs
        openrouter_key: OpenRouter API key (or use env variable)
        groq_key: Groq API key (recommended - fast and free)
    """
    
    print(f"\n{'='*70}")
    print(f"🤖 AI Documentation Agent - File Watcher")
    print(f"{'='*70}")
    print(f"📁 Watching: {file_path}")
    print(f"⏱️  Interval: {interval} seconds")
    print(f"📄 Documentation: {doc_path}")
    print(f"{'='*70}\n")
    
    # Check for API keys
    if not groq_key:
        groq_key = os.getenv("GROQ_API_KEY")
    
    if not openrouter_key:
        openrouter_key = os.getenv("OPENROUTER_API_KEY")
    
    if not groq_key and not openrouter_key:
        print("⚠️  Warning: No API key found!")
        print("   Set GROQ_API_KEY or OPENROUTER_API_KEY in .env file")
        print("   Falling back to OpenAI (requires OPENAI_API_KEY)\n")
    elif groq_key:
        print("✅ Using Groq API (openai/gpt-oss-120b)\n")
    elif openrouter_key:
        print("✅ Using OpenRouter API (llama-3.3-70b-instruct)\n")
    
    prev_hash = ""
    prev_content = []
    change_count = 0
    
    # Initialize with current state if file exists
    if os.path.exists(file_path):
        prev_hash = generate_hash(file_path)
        prev_content = read_file(file_path)
        if prev_content is not None:
            print(f"✅ Initial snapshot captured\n")
        else:
            print(f"⚠️  Could not read initial file content\n")
            prev_content = []
    
    print(f"👀 Monitoring started... (Press Ctrl+C to stop)\n")
    
    try:
        while True:
            # Check if file exists
            if not os.path.exists(file_path):
                print(f"⚠️  File not found: {file_path}")
                time.sleep(interval)
                continue
            
            # Check for changes
            new_hash = generate_hash(file_path)
            
            if new_hash != prev_hash:
                change_count += 1
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                print(f"\n{'─'*70}")
                print(f"✏️  Change #{change_count} detected at {timestamp}")
                print(f"{'─'*70}")
                
                # Read new content
                new_content = read_file(file_path)
                
                if new_content is None:
                    print("❌ Could not read file content, skipping...\n")
                    time.sleep(interval)
                    continue
                
                # Generate diff
                diff = generate_diff(prev_content, new_content)
                
                if not diff or len(diff) == 0:
                    print("   ℹ️  No meaningful changes detected\n")
                    prev_hash = new_hash
                    prev_content = new_content
                    time.sleep(interval)
                    continue
                
                print(f"   📊 Changes: {len(diff)} lines in diff")
                
                # Save artifacts
                save_snapshot(new_content, file_path)
                save_diff_file(diff, file_path)
                
                if enable_html_diff:
                    generate_html_diff(prev_content, new_content, file_path)
                
                # Run AI Documentation Agent
                print(f"\n   🤖 Running AI Documentation Agent...")
                print(f"   {'─'*66}")
                
                try:
                    diff_text = ''.join(diff)
                    
                    # Process change with LangGraph workflow
                    updated_doc = process_change(
                        diff=diff_text,
                        filename=os.path.basename(file_path),
                        current_doc_path=doc_path,
                        openrouter_key=openrouter_key,
                        groq_key=groq_key
                    )
                    
                    # Save updated documentation
                    save_documentation(updated_doc, doc_path)
                    
                    print(f"   {'─'*66}")
                    print(f"   ✅ Documentation updated successfully!")
                    
                except Exception as e:
                    print(f"   ❌ Error in documentation workflow: {e}")
                    print(f"   Continuing to monitor...\n")
                
                print(f"{'─'*70}\n")
                
                # Update state
                prev_hash = new_hash
                prev_content = new_content
            
            time.sleep(interval)
            
    except KeyboardInterrupt:
        print(f"\n\n{'='*70}")
        print(f"🛑 Monitoring stopped by user")
        print(f"📊 Total changes detected: {change_count}")
        print(f"📄 Documentation: {doc_path}")
        print(f"{'='*70}\n")


# ============================================================================
# CLI INTERFACE
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description='AI-powered file watcher that maintains intelligent documentation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s script.py
  %(prog)s myapp.py --interval 30
  %(prog)s config.json --doc CONFIG_DOCS.md --no-html
  
Environment Variables:
  GROQ_API_KEY       - Groq API key (recommended - fast & free)
  OPENROUTER_API_KEY - OpenRouter API key (free tier)
  OPENAI_API_KEY     - OpenAI API key (paid)
        """
    )
    
    parser.add_argument(
        'file',
        help='File to watch for changes'
    )
    
    parser.add_argument(
        '--interval',
        type=int,
        default=60,
        help='Seconds between checks (default: 60)'
    )
    
    parser.add_argument(
        '--doc',
        default=DOCUMENTATION_FILE,
        help=f'Documentation file path (default: {DOCUMENTATION_FILE})'
    )
    
    parser.add_argument(
        '--no-html',
        action='store_true',
        help='Disable HTML diff generation'
    )
    
    args = parser.parse_args()
    
    # Validate file
    if not os.path.exists(args.file):
        print(f"❌ Error: File not found: {args.file}")
        return 1
    
    # Start watching
    watch_with_documentation(
        file_path=args.file,
        interval=args.interval,
        doc_path=args.doc,
        enable_html_diff=not args.no_html,
        openrouter_key=os.getenv("OPENROUTER_API_KEY"),
        groq_key=os.getenv("GROQ_API_KEY")
    )
    
    return 0


if __name__ == "__main__":
    exit(main())