import os
import re

def audit_directory(root_dir):
    print(f"Auditing {root_dir}...")
    
    findings = {
        "secrets": [],
        "todos": [],
        "fixmes": [],
        "missing_docstrings": []
    }
    
    secret_patterns = [
        r'api_key\s*=\s*["\']sk-',
        r'password\s*=\s*["\']',
        r'Authorization:\s*Bearer',
    ]
    
    exclude_dirs = ["node_modules", "__pycache__", ".git", ".next", "venv", "env"]
    
    for root, dirs, files in os.walk(root_dir):
        # Filter directories
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        for file in files:
            if file.endswith((".py", ".ts", ".tsx", ".js")):
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()
                        lines = content.splitlines()
                        
                        # 1. Check for Secrets
                        for pattern in secret_patterns:
                            if re.search(pattern, content, re.IGNORECASE):
                                findings["secrets"].append(path)
                        
                        # 2. Check for TODOs/FIXMEs
                        for i, line in enumerate(lines):
                            if "TODO" in line:
                                findings["todos"].append(f"{path}:{i+1}")
                            if "FIXME" in line:
                                findings["fixmes"].append(f"{path}:{i+1}")
                                
                        # 3. Check Docstrings (Python only)
                        if file.endswith(".py") and "test" not in path:
                            if not re.match(r'\s*"""', content) and not re.match(r"\s*'''", content):
                                # Very basic check for module-level docstring
                                findings["missing_docstrings"].append(path)
                                
                except Exception as e:
                    print(f"Error reading {path}: {e}")

    print("\n--- Audit Report ---")
    
    print(f"\n[SECRETS] Found: {len(findings['secrets'])}")
    for f in findings["secrets"]:
        print(f"  - {f} (Potential)")
        
    print(f"\n[FIXMEs] Found: {len(findings['fixmes'])}")
    for f in findings["fixmes"]:
        print(f"  - {f}")
        
    print(f"\n[TODOs] Found: {len(findings['todos'])}")
    # Limit TODO output
    for f in findings["todos"][:10]:
        print(f"  - {f}")
    if len(findings["todos"]) > 10:
        print(f"  ... and {len(findings['todos']) - 10} more.")

    print(f"\n[MISSING DOCSTRINGS] Found: {len(findings['missing_docstrings'])}")
    for f in findings["missing_docstrings"][:10]:
        print(f"  - {f}")

if __name__ == "__main__":
    audit_directory(".")