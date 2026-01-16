"""
Debug wrapper for scan runner
"""
import sys
import traceback
import subprocess

if __name__ == "__main__":
    try:
        # Redirect stdout and stderr to a log file
        with open("d:/seobodyguard/scan_crash.log", "w") as f:
            f.write(f"Starting scan with args: {sys.argv}\n")
            
            try:
                # Run the actual scan script
                # We construct the command exactly as main.py does
                cmd = ["python", "scripts/run_scan.py"] + sys.argv[1:]
                f.write(f"Executing: {cmd}\n")
                
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                f.write("\nSTDOUT:\n")
                f.write(result.stdout)
                f.write("\nSTDERR:\n")
                f.write(result.stderr)
                f.write(f"\nExit code: {result.returncode}\n")
                
            except Exception as e:
                f.write(f"\nCRITICAL ERROR:\n{traceback.format_exc()}\n")
                
    except:
        pass
