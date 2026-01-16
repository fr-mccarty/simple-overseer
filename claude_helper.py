#!/usr/bin/env python3
"""
Claude Helper - Abstracted functions for invoking Claude Code

Provides reusable functions for invoking Claude CLI from various scripts
including overseer.py and ingest-specs.py.
"""

import subprocess
import time
from pathlib import Path
from typing import Tuple, Optional


def run_claude_prompt(
    prompt: str,
    working_dir: Path,
    timeout: int = 300,
    skip_permissions: bool = True,
    debug: bool = False
) -> Tuple[bool, str]:
    """
    Execute claude -p with the provided prompt

    Args:
        prompt: The prompt to send to Claude
        working_dir: Directory where Claude should execute
        timeout: Timeout in seconds (default: 300)
        skip_permissions: Whether to use --dangerously-skip-permissions (default: True)
        debug: Whether to print debug information (default: False)

    Returns:
        Tuple of (success: bool, output: str)
        - success: True if Claude executed successfully, False otherwise
        - output: stdout from Claude if successful, error message if failed
    """
    try:
        # Build command
        cmd = ["claude", "-p"]
        if skip_permissions:
            cmd.append("--dangerously-skip-permissions")
        cmd.append(prompt)

        if debug:
            print(f"[DEBUG] Running Claude in {working_dir}")
            print(f"[DEBUG] Prompt length: {len(prompt)} chars")

        start_time = time.time()

        # Execute Claude
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=working_dir,
            timeout=timeout
        )

        duration = time.time() - start_time

        if debug:
            print(f"[DEBUG] Claude execution took {duration:.2f}s, exit code: {result.returncode}")

        # Check result
        if result.returncode != 0:
            error_msg = f"Claude exited with code {result.returncode}\n{result.stderr}"
            return False, error_msg

        return True, result.stdout

    except subprocess.TimeoutExpired:
        error_msg = f"Claude execution timed out after {timeout} seconds"
        return False, error_msg

    except FileNotFoundError:
        error_msg = "claude command not found. Is Claude CLI installed?"
        return False, error_msg

    except Exception as e:
        error_msg = f"Failed to run claude: {str(e)}"
        return False, error_msg


def run_claude_interactive(
    working_dir: Path,
    initial_message: Optional[str] = None,
    timeout: int = 300,
    skip_permissions: bool = True,
    debug: bool = False
) -> Tuple[bool, str]:
    """
    Launch Claude in interactive mode

    Args:
        working_dir: Directory where Claude should execute
        initial_message: Optional initial message to send
        timeout: Timeout in seconds (default: 300)
        skip_permissions: Whether to use --dangerously-skip-permissions (default: True)
        debug: Whether to print debug information (default: False)

    Returns:
        Tuple of (success: bool, output: str)
    """
    try:
        # Build command
        cmd = ["claude"]
        if skip_permissions:
            cmd.append("--dangerously-skip-permissions")
        if initial_message:
            cmd.extend(["-m", initial_message])

        if debug:
            print(f"[DEBUG] Running Claude interactively in {working_dir}")

        start_time = time.time()

        # Execute Claude
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=working_dir,
            timeout=timeout
        )

        duration = time.time() - start_time

        if debug:
            print(f"[DEBUG] Claude execution took {duration:.2f}s")

        if result.returncode != 0:
            error_msg = f"Claude exited with code {result.returncode}\n{result.stderr}"
            return False, error_msg

        return True, result.stdout

    except subprocess.TimeoutExpired:
        error_msg = f"Claude execution timed out after {timeout} seconds"
        return False, error_msg

    except FileNotFoundError:
        error_msg = "claude command not found. Is Claude CLI installed?"
        return False, error_msg

    except Exception as e:
        error_msg = f"Failed to run claude: {str(e)}"
        return False, error_msg


def check_claude_installed() -> bool:
    """
    Check if Claude CLI is installed and available

    Returns:
        True if Claude is installed, False otherwise
    """
    try:
        result = subprocess.run(
            ["claude", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def truncate_text(text: str, max_start: int = 500, max_end: int = 200) -> str:
    """
    Truncate text for display, showing start and end

    Args:
        text: Text to truncate
        max_start: Maximum characters to show at start (default: 500)
        max_end: Maximum characters to show at end (default: 200)

    Returns:
        Truncated text
    """
    if len(text) <= max_start + max_end:
        return text
    return f"{text[:max_start]}\n...\n[{len(text) - max_start - max_end} chars omitted]\n...\n{text[-max_end:]}"
