"""
File inspection utility script.

Traverses the current working directory and prints the contents of all
regular files found, excluding the script itself. Useful for quick
inspection of small text files in a directory.
"""

# Import the Path class from pathlib module for object-oriented path handling
from pathlib import Path

# Get the current working directory as a Path object
current_dir = Path.cwd()

# Get the name of the current script file (e.g., 'script.py')
current_file = Path(__file__).name

# Print a header indicating which directory we're inspecting
print(f"Files in {current_dir}:")

# Iterate through all items (files and directories) in the current directory
for filepath in current_dir.iterdir():
    # Skip the current script file itself to avoid processing it
    if filepath.name == current_file:
        continue

    # Print the name of each file or directory with indentation
    print(f"  - {filepath.name}")

    # Check if the current item is a regular file (not a directory)
    if filepath.is_file():
        # Read the entire content of the file as UTF-8 encoded text
        content = filepath.read_text(encoding='utf-8')
        # Print the file content with indentation
        print(f"    Content: {content}")