#!/usr/bin/env python3
"""
Ingest Script - Process brain dump markdown files and create project tasks

This script:
1. Loads all .md files from the ingest/ folder
2. Loads the ingest brainstorming prompt
3. Sends them to Claude agent to divide into project tasks
4. Creates project files in the projects/ folder
"""

import sys
from pathlib import Path
from typing import List

# Add parent directory to path to import claude_helper
sys.path.insert(0, str(Path(__file__).parent.parent / "overseer"))

try:
    from claude_helper import run_claude_prompt, check_claude_installed
except ImportError:
    print("Error: Could not import claude_helper from overseer project")
    print("Make sure the overseer project exists at ../overseer/")
    sys.exit(1)


def load_markdown_files(ingest_dir: Path) -> List[tuple[str, str]]:
    """
    Load all markdown files from the ingest directory

    Returns:
        List of tuples (filename, content)
    """
    md_files = []

    if not ingest_dir.exists():
        print(f"Error: Ingest directory not found: {ingest_dir}")
        return md_files

    for md_file in sorted(ingest_dir.glob("*.md")):
        try:
            content = md_file.read_text()
            md_files.append((md_file.name, content))
            print(f"Loaded: {md_file.name} ({len(content)} chars)")
        except Exception as e:
            print(f"Warning: Could not read {md_file.name}: {e}")

    return md_files


def load_prompt_file(prompt_path: Path) -> str:
    """
    Load the ingest brainstorming prompt

    Returns:
        Prompt content as string
    """
    if not prompt_path.exists():
        print(f"Error: Prompt file not found: {prompt_path}")
        return ""

    try:
        content = prompt_path.read_text()
        print(f"Loaded prompt: {prompt_path.name} ({len(content)} chars)")
        return content
    except Exception as e:
        print(f"Error: Could not read prompt file: {e}")
        return ""


def load_test_template(template_path: Path) -> str:
    """
    Load the test template file

    Returns:
        Template content as string
    """
    if not template_path.exists():
        print(f"Warning: Test template not found: {template_path}")
        return ""

    try:
        content = template_path.read_text()
        print(f"Loaded test template: {template_path.name} ({len(content)} chars)")
        return content
    except Exception as e:
        print(f"Warning: Could not read test template: {e}")
        return ""


def build_full_prompt(prompt_template: str, md_files: List[tuple[str, str]], test_template: str) -> str:
    """
    Build the full prompt by combining the template, test template, and markdown files

    Returns:
        Complete prompt string
    """
    parts = [prompt_template]

    # Add test template reference
    if test_template:
        parts.append("\n\n---\n\n# Test Template Reference\n")
        parts.append("\nThe test template structure is already included in the instructions above.")
        parts.append("Use that exact format when creating test files.\n")

    parts.append("\n\n---\n\n# Brain Dump Content\n")

    for filename, content in md_files:
        parts.append(f"\n## Source: {filename}\n\n{content}\n")

    return "\n".join(parts)


def main():
    """Main execution function"""
    print("=" * 60)
    print("INGEST SCRIPT - Brain Dump to Project Tasks")
    print("=" * 60)

    # Check if Claude is installed
    if not check_claude_installed():
        print("\nError: Claude CLI is not installed or not in PATH")
        print("Please install Claude CLI first")
        sys.exit(1)

    # Setup paths
    script_dir = Path(__file__).parent
    ingest_dir = script_dir / "ingest"
    prompt_path = script_dir / "prompt-ingesting-braindump.md"
    test_template_path = script_dir / "test-template.yaml"
    projects_dir = script_dir / "projects"

    # Ensure projects directory exists
    projects_dir.mkdir(exist_ok=True)

    print(f"\nIngest directory: {ingest_dir}")
    print(f"Prompt file: {prompt_path}")
    print(f"Test template: {test_template_path}")
    print(f"Output directory: {projects_dir}")
    print()

    # Load prompt template
    prompt_template = load_prompt_file(prompt_path)
    if not prompt_template:
        print("Error: Could not load prompt template")
        sys.exit(1)

    # Load test template
    test_template = load_test_template(test_template_path)

    # Load markdown files from ingest directory
    print("\nLoading markdown files from ingest directory...")
    md_files = load_markdown_files(ingest_dir)

    if not md_files:
        print("Warning: No markdown files found in ingest directory")
        print("Nothing to process.")
        sys.exit(0)

    print(f"\nFound {len(md_files)} markdown file(s)")

    # Build complete prompt
    print("\nBuilding prompt...")
    full_prompt = build_full_prompt(prompt_template, md_files, test_template)
    print(f"Total prompt length: {len(full_prompt)} characters")

    # Run Claude to process the brain dump
    print("\n" + "=" * 60)
    print("Invoking Claude to process brain dump...")
    print("=" * 60)
    print()

    success, output = run_claude_prompt(
        prompt=full_prompt,
        working_dir=projects_dir,
        timeout=600,  # 10 minutes timeout
        skip_permissions=True,
        debug=True
    )

    print("\n" + "=" * 60)
    if success:
        print("SUCCESS: Claude completed processing")
        print("=" * 60)
        print("\nClaude output:")
        print(output)

        # List created project files
        print("\n" + "=" * 60)
        print("Created project files:")
        print("=" * 60)
        project_files = sorted(projects_dir.glob("*.md"))
        if project_files:
            for pf in project_files:
                print(f"  - {pf.name}")
        else:
            print("  (No .md files found in projects directory)")

    else:
        print("FAILED: Claude encountered an error")
        print("=" * 60)
        print(f"\nError details:\n{output}")
        sys.exit(1)


if __name__ == "__main__":
    main()
