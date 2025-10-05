# Code2Mermaid Usage Examples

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
