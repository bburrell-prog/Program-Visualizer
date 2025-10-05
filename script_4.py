# Test the code2mermaid tool on our sample project
import subprocess
import sys
import os

# Run the tool on the sample project
print("Testing code2mermaid.py on sample project...")
print("=" * 50)

try:
    # Run the command and capture output
    result = subprocess.run([
        sys.executable, 'code2mermaid.py', 
        './sample_project', 
        '-o', './test_output'
    ], capture_output=True, text=True, timeout=30)
    
    print("STDOUT:")
    print(result.stdout)
    
    if result.stderr:
        print("\nSTDERR:")
        print(result.stderr)
    
    print(f"\nReturn code: {result.returncode}")
    
    # Check if output files were created
    output_dir = './test_output'
    if os.path.exists(output_dir):
        print(f"\nOutput files created in {output_dir}:")
        for file in os.listdir(output_dir):
            if file.endswith('.mmd'):
                print(f"  📄 {file}")
                # Show first few lines of each file
                with open(os.path.join(output_dir, file), 'r') as f:
                    content = f.read()
                    lines = content.split('\n')[:10]  # First 10 lines
                    print(f"    Preview: {lines[0]}")
                    if len(lines) > 1:
                        print(f"             {lines[1]}")
                        if len(lines) > 2:
                            print(f"             ...")
                    print(f"    Total lines: {len(content.split(chr(10)))}")
                    print()
    
except subprocess.TimeoutExpired:
    print("❌ Command timed out")
except Exception as e:
    print(f"❌ Error running command: {e}")

print("=" * 50)