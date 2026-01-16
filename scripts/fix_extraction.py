"""
Quick fix for extraction - add logging and faster detection
"""
import sys
from pathlib import Path

# Read the file
file_path = Path("d:/seobodyguard/backend/app/automation/model_adapters.py")
content = file_path.read_text()

# Add print statement after "Wait for ChatGPT to finish generating"
old_line = '        """Wait for ChatGPT to finish generating"""'
new_line = '        """Wait for ChatGPT to finish generating"""\n        print(f"[{self.model_name}] Waiting for response...")'

content = content.replace(old_line, new_line)

# Reduce timeout from 90 to 30 seconds
content = content.replace('timeout_seconds: int = 90', 'timeout_seconds: int = 30')

# Write back
file_path.write_text(content)
print("✓ Updated model_adapters.py with logging and faster timeout")
