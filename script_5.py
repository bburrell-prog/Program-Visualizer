# Display the generated Mermaid diagrams
import os

print("📊 GENERATED MERMAID DIAGRAMS")
print("=" * 60)

output_files = ['structure.mmd', 'deps.mmd', 'classes.mmd']
output_dir = './test_output'

for filename in output_files:
    filepath = os.path.join(output_dir, filename)
    if os.path.exists(filepath):
        print(f"\n🎨 {filename.upper()}")
        print("-" * 40)
        with open(filepath, 'r') as f:
            content = f.read()
            print(content)
        print("-" * 40)

print("\n✅ All diagrams generated successfully!")
print("\n🌐 To visualize these diagrams:")
print("1. Copy any diagram content above")
print("2. Go to https://mermaid.live/")
print("3. Paste the content and see the visual diagram!")

# Create example usage file
usage_example = '''# Code2Mermaid Usage Examples

## Quick Start
```bash
python3 code2mermaid.py ./sample_project
```

## View Results
1. Open the generated `.mmd` files in `./diagrams/` directory
2. Copy the content and paste into https://mermaid.live/
3. See beautiful visualizations of your codebase!

## Different Diagram Types

### Structure Diagram (structure.mmd)
Shows the folder and file hierarchy of your project.

### Dependencies Diagram (deps.mmd)  
Visualizes import relationships between modules.

### Classes Diagram (classes.mmd)
Displays class inheritance and methods.

## Advanced Usage
```bash
# Only generate dependency diagram
python3 code2mermaid.py ./my-project --diagram deps

# Exclude test files and output to custom directory
python3 code2mermaid.py ./my-project -o ./docs/diagrams --exclude "test*"

# Don't group files by folders
python3 code2mermaid.py ./my-project --no-group-folders
```
'''

with open('USAGE_EXAMPLES.md', 'w') as f:
    f.write(usage_example)

print(f"\n📝 Created USAGE_EXAMPLES.md with practical examples!")