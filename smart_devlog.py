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

def get_artifact_paths(watched_file, base_snapshot_dir="snapshots", base_diff_dir="diffs", base_html_dir="html_diffs"):
    """
    Generate file-specific artifact paths
    
    Args:
        watched_file: The full path of the watched file
        base_snapshot_dir: Base directory for snapshots
        base_diff_dir: Base directory for diffs
        base_html_dir: Base directory for HTML diffs
    
    Returns:
        Dictionary with paths for each artifact type
    """
    # Extract filename without extension for organizing artifacts
    filename_no_ext = os.path.splitext(os.path.basename(watched_file))[0]
    
    return {
        "doc": f"{filename_no_ext}_DOCUMENTATION.md",
        "snapshot_dir": os.path.join(base_snapshot_dir, filename_no_ext),
        "diff_dir": os.path.join(base_diff_dir, filename_no_ext),
        "html_dir": os.path.join(base_html_dir, filename_no_ext),
    }


def generate_hash(path):
    """Generate SHA256 hash of file"""
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()
    
def find_files(directory, pattern="*.py", exclude=""):
    """Recursively find files matching pattern"""
    import fnmatch
    exclude_patterns = [p.strip() for p in exclude.split(',')] if exclude else []
    
    files = []
    for root, dirs, filenames in os.walk(directory):
        # Filter excluded directories - modify in-place to prevent traversal
        dirs[:] = [d for d in dirs if not any(fnmatch.fnmatch(d, exc) for exc in exclude_patterns)]
        
        # Find matching files using fnmatch for proper glob pattern support
        for filename in filenames:
            if fnmatch.fnmatch(filename, pattern):
                # Skip if filename matches any exclude pattern
                if not any(fnmatch.fnmatch(filename, exc) for exc in exclude_patterns):
                    filepath = os.path.join(root, filename)
                    files.append(filepath)
    
    return sorted(files)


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


def generate_html_diff(old, new, filename, html_dir=None):
    """Generate HTML diff visualization"""
    if html_dir is None:
        html_dir = HTML_DIFF_DIR
    
    os.makedirs(html_dir, exist_ok=True)
    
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
    output_path = os.path.join(html_dir, f"{base_filename}_{timestamp}.html")
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_diff)
    
    print(f"   📊 HTML diff: {output_path}")
    return output_path


def save_snapshot(content, filename, snapshot_dir=None):
    """Save snapshot of file content"""
    if snapshot_dir is None:
        snapshot_dir = SNAPSHOT_DIR
    
    os.makedirs(snapshot_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_filename = os.path.basename(filename)
    path = os.path.join(snapshot_dir, f"{base_filename}_{timestamp}.txt")
    
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(content)
    
    print(f"   💾 Snapshot: {path}")
    return path


def save_diff_file(diff, filename, diff_dir=None):
    """Save diff to file"""
    if diff_dir is None:
        diff_dir = DIFF_DIR
    
    os.makedirs(diff_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_filename = os.path.basename(filename)
    path = os.path.join(diff_dir, f"{base_filename}_{timestamp}.diff")
    
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(diff)
    
    print(f"   📝 Diff file: {path}")
    return path


# ============================================================================
# MAIN WATCH FUNCTION
# ============================================================================

def watch_with_documentation(
    path: str, 
    interval: int = 60,
    doc_path: str = DOCUMENTATION_FILE,
    enable_html_diff: bool = True,
    openrouter_key: str = None,
    groq_key: str = None,
    pattern: str = "*.py",
    exclude: str = ""
):
    """
    Watch a file or directory and maintain intelligent documentation of changes
    
    Args:
        path: Path to file or directory to watch
        interval: Seconds between checks
        doc_path: Path to documentation file
        enable_html_diff: Whether to generate HTML diffs
        openrouter_key: OpenRouter API key (or use env variable)
        groq_key: Groq API key (recommended - fast and free)
        pattern: Glob pattern for files (default: *.py)
        exclude: Comma-separated patterns to exclude
    """
    
    # Determine if watching directory or single file
    is_directory = os.path.isdir(path)
    
    print(f"\n{'='*70}")
    print(f"🤖 AI Documentation Agent - File Watcher")
    print(f"{'='*70}")
    print(f"📁 Watching: {path}")
    if is_directory:
        print(f"📋 Pattern: {pattern}")
        print(f"⛔ Exclude: {exclude if exclude else 'none'}")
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
    
    # State tracking: dictionary for multiple files, or single hash/content for single file
    if is_directory:
        file_states = {}  # {filepath: {"hash": "...", "content": [...]}}
    else:
        prev_hash = ""
        prev_content = []
    
    change_count = 0
    
    # Initialize with current state
    if is_directory:
        files = find_files(path, pattern, exclude)
        print(f"📊 Found {len(files)} file(s) matching pattern\n")
        # Initialize all files
        for file_path in files:
            file_hash = generate_hash(file_path)
            file_content = read_file(file_path)
            if file_content is not None:
                file_states[file_path] = {"hash": file_hash, "content": file_content}
        print(f"✅ Initial snapshots captured\n")
    else:
        if os.path.exists(path):
            prev_hash = generate_hash(path)
            prev_content = read_file(path)
            if prev_content is not None:
                print(f"✅ Initial snapshot captured\n")
            else:
                print(f"⚠️  Could not read initial file content\n")
                prev_content = []
    
    print(f"👀 Monitoring started... (Press Ctrl+C to stop)\n")
    
    try:
        while True:
            if is_directory:
                # Watch entire directory
                files = find_files(path, pattern, exclude)
                
                # Check for new files or removed files
                current_file_set = set(files)
                tracked_file_set = set(file_states.keys())
                
                # Handle removed files
                for removed_file in tracked_file_set - current_file_set:
                    print(f"ℹ️  File removed from watch list: {removed_file}")
                    del file_states[removed_file]
                
                # Check each file for changes
                for file_path in files:
                    if not os.path.exists(file_path):
                        continue
                    
                    new_hash = generate_hash(file_path)
                    
                    # Check if file is new or has changed
                    if file_path not in file_states or file_states[file_path]["hash"] != new_hash:
                        change_count += 1
                        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        
                        print(f"\n{'─'*70}")
                        print(f"✏️  Change #{change_count} detected at {timestamp}")
                        print(f"📄 File: {file_path}")
                        print(f"{'─'*70}")
                        
                        # Read new content
                        new_content = read_file(file_path)
                        
                        if new_content is None:
                            print("❌ Could not read file content, skipping...\n")
                            continue
                        
                        # Get previous content (empty if new file)
                        prev_content = file_states.get(file_path, {}).get("content", [])
                        
                        # Generate diff
                        diff = generate_diff(prev_content, new_content)
                        
                        if not diff or len(diff) == 0:
                            print("   ℹ️  No meaningful changes detected\n")
                            file_states[file_path] = {"hash": new_hash, "content": new_content}
                            continue
                        
                        print(f"   📊 Changes: {len(diff)} lines in diff")
                        
                        # Get file-specific artifact paths
                        artifact_paths = get_artifact_paths(file_path)
                        file_doc_path = artifact_paths["doc"]
                        
                        # Save artifacts with file-specific directories
                        save_snapshot(new_content, file_path, snapshot_dir=artifact_paths["snapshot_dir"])
                        save_diff_file(diff, file_path, diff_dir=artifact_paths["diff_dir"])
                        
                        if enable_html_diff:
                            generate_html_diff(prev_content, new_content, file_path, html_dir=artifact_paths["html_dir"])
                        
                        # Run AI Documentation Agent
                        print(f"\n   🤖 Running AI Documentation Agent...")
                        print(f"   {'─'*66}")
                        
                        try:
                            diff_text = ''.join(diff)
                            
                            # Process change with LangGraph workflow
                            updated_doc = process_change(
                                diff=diff_text,
                                filename=os.path.basename(file_path),
                                current_doc_path=file_doc_path,
                                openrouter_key=openrouter_key,
                                groq_key=groq_key
                            )
                            
                            # Save updated documentation
                            save_documentation(updated_doc, file_doc_path)
                            
                            print(f"   {'─'*66}")
                            print(f"   ✅ Documentation updated successfully!")
                            
                        except Exception as e:
                            print(f"   ❌ Error in documentation workflow: {e}")
                            print(f"   Continuing to monitor...\n")
                        
                        print(f"{'─'*70}\n")
                        
                        # Update state
                        file_states[file_path] = {"hash": new_hash, "content": new_content}
            else:
                # Watch single file
                # Check if file exists
                if not os.path.exists(path):
                    print(f"⚠️  File not found: {path}")
                    time.sleep(interval)
                    continue
                
                # Check for changes
                new_hash = generate_hash(path)
                
                if new_hash != prev_hash:
                    change_count += 1
                    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    
                    print(f"\n{'─'*70}")
                    print(f"✏️  Change #{change_count} detected at {timestamp}")
                    print(f"{'─'*70}")
                    
                    # Read new content
                    new_content = read_file(path)
                    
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
                    
                    # Get file-specific artifact paths (for single file watching)
                    artifact_paths = get_artifact_paths(path)
                    file_doc_path = artifact_paths["doc"]
                    
                    # Save artifacts with file-specific directories
                    save_snapshot(new_content, path, snapshot_dir=artifact_paths["snapshot_dir"])
                    save_diff_file(diff, path, diff_dir=artifact_paths["diff_dir"])
                    
                    if enable_html_diff:
                        generate_html_diff(prev_content, new_content, path, html_dir=artifact_paths["html_dir"])
                    
                    # Run AI Documentation Agent
                    print(f"\n   🤖 Running AI Documentation Agent...")
                    print(f"   {'─'*66}")
                    
                    try:
                        diff_text = ''.join(diff)
                        
                        # Process change with LangGraph workflow
                        updated_doc = process_change(
                            diff=diff_text,
                            filename=os.path.basename(path),
                            current_doc_path=file_doc_path,
                            openrouter_key=openrouter_key,
                            groq_key=groq_key
                        )
                        
                        # Save updated documentation
                        save_documentation(updated_doc, file_doc_path)
                        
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
        'path',
        help='File or directory to watch for changes'
    )
    parser.add_argument(
        '--pattern',
        default='*.py',
        help='Glob pattern for files to watch (default: *.py)'
    )
    parser.add_argument(
        '--exclude',
        default=".git,__pycache__,.venv,node_modules",
        help='Comma-separated patterns to exclude'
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
    if not os.path.exists(args.path):
        print(f"❌ Error: Path not found: {args.path}")
        return 1
    
    # Start watching
    watch_with_documentation(
        path=args.path,
        interval=args.interval,
        doc_path=args.doc,
        enable_html_diff=not args.no_html,
        pattern=args.pattern,
        exclude=args.exclude,
        openrouter_key=os.getenv("OPENROUTER_API_KEY"),
        groq_key=os.getenv("GROQ_API_KEY")
    )
    
    return 0


if __name__ == "__main__":
    exit(main())