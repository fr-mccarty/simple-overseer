#!/usr/bin/env python3
"""
Simple Overseer - Process project tasks and tests sequentially

This script:
1. Scans the projects/ folder for project files (.md) and test files (.yaml)
2. Filters out completed projects
3. Processes them sequentially starting from 00
4. Uses Claude to execute each project task
5. Runs test commands and handles failures based on strategy
"""

import sys
import re
import subprocess
import yaml
from pathlib import Path
from typing import List, Optional, Union
from datetime import datetime

# Add parent directory to path to import claude_helper
sys.path.insert(0, str(Path(__file__).parent.parent / "overseer"))

try:
    from claude_helper import run_claude_prompt, check_claude_installed
except ImportError:
    print("Error: Could not import claude_helper from overseer project")
    print("Make sure the overseer project exists at ../overseer/")
    sys.exit(1)


class ProjectFile:
    """Represents a regular project file (.md) with parsed metadata"""

    def __init__(self, path: Path):
        self.path = path
        self.filename = path.name
        self.number = None
        self.name = None
        self.status = None
        self.is_test = False
        self._parse_filename()

    def _parse_filename(self):
        """Parse the filename to extract number, name, and status"""
        # Expected format: NN-project-name-STATUS.md
        pattern = r'^(\d{2})-(.+)-([^-]+)\.md$'
        match = re.match(pattern, self.filename)

        if match:
            self.number = int(match.group(1))
            self.name = match.group(2)
            self.status = match.group(3)

    def is_valid(self) -> bool:
        """Check if the file was parsed successfully"""
        return self.number is not None

    def is_complete(self) -> bool:
        """Check if the project is marked as complete"""
        if self.status is None:
            return False
        return self.status == 'COMPLETE'

    def __repr__(self):
        return f"ProjectFile({self.number:02d}-{self.name}-{self.status})"


class TestProject:
    """Represents a test project file (.yaml) with parsed metadata"""

    def __init__(self, path: Path):
        self.path = path
        self.filename = path.name
        self.number = None
        self.name = None
        self.status = None
        self.is_test = True
        self.config = None
        self._parse_file()

    def _parse_file(self):
        """Parse the YAML file to extract metadata"""
        # Expected format: NN-test-name-STATUS.yaml
        pattern = r'^(\d{2})-(.+)-([^-]+)\.yaml$'
        match = re.match(pattern, self.filename)

        if match:
            self.number = int(match.group(1))
            self.name = match.group(2)
            self.status = match.group(3)

            # Load YAML config
            try:
                with open(self.path, 'r') as f:
                    self.config = yaml.safe_load(f)
            except Exception as e:
                print(f"Warning: Could not load YAML config from {self.filename}: {e}")
                self.config = None

    def is_valid(self) -> bool:
        """Check if the file was parsed successfully"""
        return self.number is not None and self.config is not None

    def is_complete(self) -> bool:
        """Check if the test is marked as complete"""
        if self.status is None:
            return False
        return self.status == 'PASSED_TEST'

    def __repr__(self):
        return f"TestProject({self.number:02d}-{self.name}-{self.status})"


def find_all_projects(projects_dir: Path) -> List[Union[ProjectFile, TestProject]]:
    """
    Find and parse all project files (.md and .yaml) in the projects directory

    Returns:
        List of ProjectFile and TestProject objects, sorted by number
    """
    all_projects = []

    if not projects_dir.exists():
        print(f"Error: Projects directory not found: {projects_dir}")
        return all_projects

    # Find markdown project files
    for md_file in projects_dir.glob("*.md"):
        project = ProjectFile(md_file)
        if project.is_valid():
            all_projects.append(project)
        else:
            # Ignore non-numbered files like PROJECT_SUMMARY.md
            if not md_file.name.startswith('PROJECT'):
                print(f"Warning: Could not parse filename: {md_file.name}")

    # Find YAML test files
    for yaml_file in projects_dir.glob("*.yaml"):
        test = TestProject(yaml_file)
        if test.is_valid():
            all_projects.append(test)
        else:
            print(f"Warning: Could not parse test file: {yaml_file.name}")

    # Sort by project number
    all_projects.sort(key=lambda p: p.number)

    return all_projects


def load_project_instructions(project: ProjectFile) -> Optional[str]:
    """
    Load the project instructions from the file

    Returns:
        Project content as string, or None on error
    """
    try:
        content = project.path.read_text()
        return content
    except Exception as e:
        print(f"Error: Could not read {project.filename}: {e}")
        return None


def update_project_status(project: Union[ProjectFile, TestProject], new_status: str):
    """
    Update the project file status by renaming it

    Args:
        project: The ProjectFile or TestProject to update
        new_status: The new status string
    """
    # Determine file extension
    ext = '.yaml' if project.is_test else '.md'
    new_filename = f"{project.number:02d}-{project.name}-{new_status}{ext}"
    new_path = project.path.parent / new_filename

    try:
        project.path.rename(new_path)
        print(f"  Renamed: {project.filename} -> {new_filename}")
        project.path = new_path
        project.filename = new_filename
        project.status = new_status
    except Exception as e:
        print(f"  Warning: Could not rename file: {e}")


def write_log_file(project: Union[ProjectFile, TestProject], script_dir: Path,
                   success: bool, output: str, error_details: str = ""):
    """
    Write execution log for a project or test

    Args:
        project: The ProjectFile or TestProject
        script_dir: Script directory
        success: Whether execution was successful
        output: Stdout/output from execution
        error_details: Additional error information
    """
    logs_dir = script_dir / "project-logs"
    logs_dir.mkdir(exist_ok=True)

    # Log filename matches project filename but with .log extension
    log_filename = f"{project.number:02d}-{project.name}-{project.status}.log"
    log_path = logs_dir / log_filename

    # Build log content
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status_str = "SUCCESS" if success else "FAILED"
    item_type = "TEST" if project.is_test else "PROJECT"

    log_content = f"""{'=' * 80}
{item_type} EXECUTION LOG
{'=' * 80}
Timestamp: {timestamp}
Item: {project.filename}
Status: {status_str}
{'=' * 80}

OUTPUT:
{output}
"""

    if error_details:
        log_content += f"""
{'=' * 80}
ERROR DETAILS:
{error_details}
"""

    log_content += f"\n{'=' * 80}\nEnd of log\n"

    try:
        log_path.write_text(log_content)
        print(f"  Log written: project-logs/{log_filename}")
    except Exception as e:
        print(f"  Warning: Could not write log file: {e}")


def run_test_command(test: TestProject, script_dir: Path) -> tuple[bool, str, int]:
    """
    Run the test command(s) specified in the test config

    Returns:
        Tuple of (success, output, exit_code)
    """
    config = test.config
    test_info = config.get('test', {})

    # Get command
    command = test_info.get('command')
    if not command:
        return False, "No command specified in test config", -1

    # Get working directory
    working_dir = test_info.get('working_directory', '.')
    if not Path(working_dir).is_absolute():
        working_dir = script_dir / working_dir

    # Get timeout
    timeout = test_info.get('timeout', 300)

    # Prepare command
    if isinstance(command, list):
        # Multiple commands - join with &&
        cmd_str = ' && '.join(command)
    else:
        cmd_str = command

    print(f"  Command: {cmd_str}")
    print(f"  Working directory: {working_dir}")
    print(f"  Timeout: {timeout}s")
    print()

    try:
        # Run command
        result = subprocess.run(
            cmd_str,
            shell=True,
            capture_output=True,
            text=True,
            cwd=working_dir,
            timeout=timeout
        )

        return True, result.stdout + "\n" + result.stderr, result.returncode

    except subprocess.TimeoutExpired:
        return False, f"Command timed out after {timeout} seconds", -1
    except Exception as e:
        return False, f"Failed to run command: {str(e)}", -1


def check_success_criteria(test: TestProject, output: str, exit_code: int) -> tuple[bool, str]:
    """
    Check if the test output meets success criteria

    Returns:
        Tuple of (success, failure_reason)
    """
    config = test.config
    test_info = config.get('test', {})
    criteria = test_info.get('success_criteria', [])

    for criterion in criteria:
        # Check exit code
        if 'exit_code' in criterion:
            expected_code = criterion['exit_code']
            if exit_code != expected_code:
                return False, f"Exit code was {exit_code}, expected {expected_code}"

        # Check output contains
        if 'output_contains' in criterion:
            patterns = criterion['output_contains']
            if isinstance(patterns, str):
                patterns = [patterns]
            for pattern in patterns:
                if pattern not in output:
                    return False, f"Output does not contain: '{pattern}'"

        # Check output not contains
        if 'output_not_contains' in criterion:
            patterns = criterion['output_not_contains']
            if isinstance(patterns, str):
                patterns = [patterns]
            for pattern in patterns:
                if pattern in output:
                    return False, f"Output contains forbidden pattern: '{pattern}'"

    return True, ""


def process_test(test: TestProject, script_dir: Path, retry_count: int = 0) -> bool:
    """
    Process a test project by running the test command

    Args:
        test: The TestProject to process
        script_dir: The script directory
        retry_count: Current retry attempt number

    Returns:
        True if successful, False otherwise
    """
    print(f"\n{'=' * 60}")
    print(f"Running Test: {test.filename}")
    if retry_count > 0:
        print(f"Retry attempt: {retry_count}")
    print(f"{'=' * 60}")

    config = test.config
    on_failure = config.get('on_failure', {})
    strategy = on_failure.get('strategy', 'stop')
    max_retries = on_failure.get('max_retries', 1)

    # Update status to IN_PROGRESS
    if test.status != 'IN_PROGRESS':
        update_project_status(test, "IN_PROGRESS")

    # Run the test command
    print("\nExecuting test command...")
    ran_ok, output, exit_code = run_test_command(test, script_dir)

    if not ran_ok:
        print(f"\nERROR: Test command failed to run")
        print(output)
        update_project_status(test, "FAILED")
        return False

    print(f"Exit code: {exit_code}")
    print(f"\nTest output:\n{'-' * 60}")
    print(output)
    print('-' * 60)

    # Check success criteria
    success, failure_reason = check_success_criteria(test, output, exit_code)

    if success:
        print(f"\n{'=' * 60}")
        print(f"SUCCESS: Test {test.number:02d} passed")
        print(f"{'=' * 60}")
        update_project_status(test, "PASSED_TEST")
        write_log_file(test, script_dir, True, output)
        return True

    # Test failed - handle based on strategy
    print(f"\nTest failed: {failure_reason}")
    print(f"Failure strategy: {strategy}")

    if strategy == 'stop':
        # Just stop and mark as failed
        print("Stopping execution (strategy: stop)")
        update_project_status(test, "FAILED")
        write_log_file(test, script_dir, False, output, f"Test failed: {failure_reason}")
        return False

    elif strategy == 'pause_and_notify':
        # Pause and optionally send Telegram notification
        print("Pausing execution (strategy: pause_and_notify)")

        telegram_config = on_failure.get('telegram', {})
        if telegram_config.get('enabled', False):
            # TODO: Send Telegram notification
            print("  (Telegram notification would be sent here)")

        update_project_status(test, "FAILED")
        write_log_file(test, script_dir, False, output, f"Test failed: {failure_reason}\nStrategy: pause_and_notify")
        return False

    elif strategy == 'recycle':
        # Retry with Claude fixing the code
        if retry_count >= max_retries:
            print(f"Maximum retries ({max_retries}) reached. Stopping.")
            update_project_status(test, "FAILED")
            write_log_file(test, script_dir, False, output,
                          f"Test failed after {max_retries} retries: {failure_reason}")
            return False

        print(f"Retrying with Claude fixing the code (attempt {retry_count + 1}/{max_retries})")

        agent_instructions = on_failure.get('agent_instructions', '')
        # Replace {max_retries} placeholder
        agent_instructions = agent_instructions.replace('{max_retries}', str(max_retries))

        # Build prompt for Claude
        prompt = f"""Test Failed: {test.name}

## Test Output (Attempt {retry_count + 1})
Exit code: {exit_code}
Failure reason: {failure_reason}

```
{output}
```

## Your Task
{agent_instructions}

This is attempt {retry_count + 1} of {max_retries}. The test will automatically re-run after you make your fixes.
"""

        # Get working directory
        test_info = config.get('test', {})
        working_dir = test_info.get('working_directory', '.')
        if not Path(working_dir).is_absolute():
            working_dir = script_dir / working_dir

        # Run Claude
        print("\nInvoking Claude to fix the issue...")
        claude_success, claude_output = run_claude_prompt(
            prompt=prompt,
            working_dir=working_dir,
            timeout=600,
            skip_permissions=True,
            debug=True
        )

        print(f"\nClaude output:\n{claude_output}")

        if not claude_success:
            print("ERROR: Claude failed to fix the issue")
            update_project_status(test, "FAILED")
            return False

        # Re-run the test
        print("\n" + "=" * 60)
        print(f"Re-running test (retry {retry_count + 1})...")
        print("=" * 60)
        return process_test(test, script_dir, retry_count=retry_count + 1)

    else:
        print(f"Unknown strategy: {strategy}")
        update_project_status(test, "FAILED")
        return False


def process_project(project: ProjectFile, working_dir: Path) -> bool:
    """
    Process a single project by invoking Claude

    Args:
        project: The ProjectFile to process
        working_dir: The directory where Claude should work

    Returns:
        True if successful, False otherwise
    """
    print(f"\n{'=' * 60}")
    print(f"Processing: {project.filename}")
    print(f"{'=' * 60}")

    # Load project instructions
    instructions = load_project_instructions(project)
    if not instructions:
        print("Error: Could not load project instructions")
        return False

    print(f"Project instructions loaded ({len(instructions)} chars)")
    print()

    # Update status to IN_PROGRESS
    update_project_status(project, "IN_PROGRESS")

    # Run Claude with the project instructions
    print("Invoking Claude...")
    success, output = run_claude_prompt(
        prompt=instructions,
        working_dir=working_dir,
        timeout=600,  # 10 minutes timeout
        skip_permissions=True,
        debug=True
    )

    print()
    print(f"{'=' * 60}")
    if success:
        print(f"SUCCESS: Project {project.number:02d} completed")
        print(f"{'=' * 60}")
        print("\nClaude output:")
        print(output)

        # Update status to COMPLETE
        update_project_status(project, "COMPLETE")
        write_log_file(project, working_dir.parent, True, output)
        return True
    else:
        print(f"FAILED: Project {project.number:02d} encountered an error")
        print(f"{'=' * 60}")
        print(f"\nError details:\n{output}")

        # Update status to FAILED
        update_project_status(project, "FAILED")
        write_log_file(project, working_dir.parent, False, output, "Claude execution failed")
        return False


def main():
    """Main execution function"""
    print("=" * 60)
    print("SIMPLE OVERSEER - Sequential Project Processor")
    print("=" * 60)

    # Check if Claude is installed
    if not check_claude_installed():
        print("\nError: Claude CLI is not installed or not in PATH")
        print("Please install Claude CLI first")
        sys.exit(1)

    # Setup paths
    script_dir = Path(__file__).parent
    projects_dir = script_dir / "projects"

    print(f"\nProjects directory: {projects_dir}")
    print()

    # Find all project and test files
    print("Scanning for project and test files...")
    all_projects = find_all_projects(projects_dir)

    if not all_projects:
        print("No valid project files found.")
        sys.exit(0)

    print(f"Found {len(all_projects)} project/test file(s):")
    for item in all_projects:
        status_marker = "✓" if item.is_complete() else "○"
        type_marker = "[TEST]" if item.is_test else "[PROJ]"
        print(f"  {status_marker} {type_marker} {item.filename}")

    # Filter out completed projects
    pending_projects = [p for p in all_projects if not p.is_complete()]

    if not pending_projects:
        print("\nAll projects are complete!")
        sys.exit(0)

    print(f"\n{len(pending_projects)} project(s) pending processing")

    # Process each project sequentially
    for i, item in enumerate(pending_projects, 1):
        print(f"\n\n{'#' * 60}")
        print(f"# Item {i} of {len(pending_projects)}")
        print(f"{'#' * 60}")

        if item.is_test:
            success = process_test(item, script_dir)
        else:
            success = process_project(item, projects_dir)

        if not success:
            print(f"\nStopping due to failure in item {item.number:02d}")
            print("Fix the issue and run simple-overseer.py again to continue")
            sys.exit(1)

    # All projects completed
    print("\n\n" + "=" * 60)
    print("ALL PROJECTS COMPLETED!")
    print("=" * 60)


if __name__ == "__main__":
    main()
