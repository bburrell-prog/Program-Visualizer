#!/usr/bin/env python3
"""
code2mermaid.py - Codebase Visualizer with Mermaid Diagrams

A Python CLI tool that scans a folder of source code files (multi-language) and
generates Mermaid diagrams to visualize the program's structure, dependencies, and classes.
"""

import os
import ast
import re
import argparse
import fnmatch
from pathlib import Path
from typing import List, Dict, Set, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict

@dataclass
class FileModel:
    """Data model for parsed file information"""
    path: str
    language: str
    imports: List[str] = field(default_factory=list)
    classes: List[Dict] = field(default_factory=list)
    functions: List[str] = field(default_factory=list)
    relative_path: str = ""

class LanguageDetector:
    """Detects programming language by file extension"""
    
    LANGUAGE_MAP = {
        '.py': 'python',
        '.js': 'javascript',
        '.ts': 'typescript',
        '.jsx': 'javascript',
        '.tsx': 'typescript',
        '.java': 'java',
        '.cs': 'csharp',
        '.go': 'go',
        '.cpp': 'cpp',
        '.c': 'c',
        '.h': 'c',
        '.hpp': 'cpp'
    }
    
    @classmethod
    def detect(cls, file_path: str) -> Optional[str]:
        """Detect language from file extension"""
        ext = Path(file_path).suffix.lower()
        return cls.LANGUAGE_MAP.get(ext)

class PythonParser:
    """AST-based parser for Python files"""
    
    @staticmethod
    def parse(file_path: str) -> Tuple[List[str], List[Dict], List[str]]:
        """Parse Python file and extract imports, classes, and functions"""
        imports = []
        classes = []
        functions = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.append(node.module)
                elif isinstance(node, ast.ClassDef):
                    bases = [base.id if isinstance(base, ast.Name) else str(base) 
                            for base in node.bases]
                    methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                    classes.append({
                        'name': node.name,
                        'bases': bases,
                        'methods': methods
                    })
                elif isinstance(node, ast.FunctionDef):
                    # Only top-level functions
                    if isinstance(tree, ast.Module) and node in tree.body:
                        functions.append(node.name)
        
        except Exception as e:
            print(f"Warning: Could not parse {file_path}: {e}")
        
        return imports, classes, functions

class RegexParser:
    """Regex-based parser for other languages"""
    
    PATTERNS = {
        'javascript': {
            'imports': [
                r'import\s+.*?from\s+[\'"]([^\'"]+)[\'"]',
                r'require\s*\(\s*[\'"]([^\'"]+)[\'"]\s*\)',
                r'import\s*\(\s*[\'"]([^\'"]+)[\'"]\s*\)'
            ],
            'classes': [r'class\s+(\w+)(?:\s+extends\s+(\w+))?'],
            'functions': [r'function\s+(\w+)\s*\(', r'const\s+(\w+)\s*=\s*(?:async\s*)?\(']
        },
        'typescript': {
            'imports': [
                r'import\s+.*?from\s+[\'"]([^\'"]+)[\'"]',
                r'import\s*\(\s*[\'"]([^\'"]+)[\'"]\s*\)'
            ],
            'classes': [r'class\s+(\w+)(?:\s+extends\s+(\w+))?'],
            'functions': [r'function\s+(\w+)\s*\(', r'const\s+(\w+)\s*=\s*(?:async\s*)?\(']
        },
        'java': {
            'imports': [r'import\s+([^;]+);'],
            'classes': [r'class\s+(\w+)(?:\s+extends\s+(\w+))?'],
            'functions': [r'(?:public|private|protected)?\s*(?:static\s+)?[\w<>\[\]]+\s+(\w+)\s*\(']
        },
        'csharp': {
            'imports': [r'using\s+([^;]+);'],
            'classes': [r'class\s+(\w+)(?:\s*:\s*(\w+))?'],
            'functions': [r'(?:public|private|protected)?\s*(?:static\s+)?[\w<>\[\]]+\s+(\w+)\s*\(']
        },
        'go': {
            'imports': [r'import\s+[\'"]([^\'"]+)[\'"]', r'import\s*\(\s*[\'"]([^\'"]+)[\'"]'],
            'classes': [r'type\s+(\w+)\s+struct'],
            'functions': [r'func\s+(?:\(\w+\s+\*?\w+\)\s+)?(\w+)\s*\(']
        }
    }
    
    @classmethod
    def parse(cls, file_path: str, language: str) -> Tuple[List[str], List[Dict], List[str]]:
        """Parse file using regex patterns"""
        imports = []
        classes = []
        functions = []
        
        if language not in cls.PATTERNS:
            return imports, classes, functions
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            patterns = cls.PATTERNS[language]
            
            # Extract imports
            for pattern in patterns.get('imports', []):
                matches = re.findall(pattern, content, re.MULTILINE)
                imports.extend(matches)
            
            # Extract classes
            for pattern in patterns.get('classes', []):
                matches = re.findall(pattern, content, re.MULTILINE)
                for match in matches:
                    if isinstance(match, tuple):
                        name, base = match
                        classes.append({
                            'name': name,
                            'bases': [base] if base else [],
                            'methods': []  # Methods extraction would require more complex parsing
                        })
                    else:
                        classes.append({
                            'name': match,
                            'bases': [],
                            'methods': []
                        })
            
            # Extract functions
            for pattern in patterns.get('functions', []):
                matches = re.findall(pattern, content, re.MULTILINE)
                functions.extend(matches)
        
        except Exception as e:
            print(f"Warning: Could not parse {file_path}: {e}")
        
        return imports, classes, functions

class DirectoryScanner:
    """Scans directories and filters files"""
    
    DEFAULT_EXCLUDES = [
        'node_modules', '.git', '__pycache__', '.pytest_cache', 
        'venv', 'env', '.env', 'dist', 'build', 'target',
        '*.pyc', '*.pyo', '*.pyd', '.DS_Store', 'Thumbs.db'
    ]
    
    def __init__(self, exclude_patterns: List[str] = None):
        self.exclude_patterns = self.DEFAULT_EXCLUDES + (exclude_patterns or [])
    
    def should_exclude(self, path: str) -> bool:
        """Check if path should be excluded"""
        path_name = os.path.basename(path)
        for pattern in self.exclude_patterns:
            if fnmatch.fnmatch(path_name, pattern) or fnmatch.fnmatch(path, pattern):
                return True
        return False
    
    def scan(self, root_dir: str) -> List[str]:
        """Scan directory and return list of source files"""
        files = []
        root_path = Path(root_dir)
        
        for file_path in root_path.rglob('*'):
            if file_path.is_file():
                str_path = str(file_path)
                if not self.should_exclude(str_path) and LanguageDetector.detect(str_path):
                    files.append(str_path)
        
        return files

class CodebaseAnalyzer:
    """Main analyzer that coordinates parsing and analysis"""
    
    def __init__(self, root_dir: str, exclude_patterns: List[str] = None):
        self.root_dir = Path(root_dir).resolve()
        self.scanner = DirectoryScanner(exclude_patterns)
        self.files: List[FileModel] = []
    
    def analyze(self) -> List[FileModel]:
        """Analyze codebase and return file models"""
        file_paths = self.scanner.scan(str(self.root_dir))
        
        for file_path in file_paths:
            language = LanguageDetector.detect(file_path)
            if not language:
                continue
            
            # Parse file based on language
            if language == 'python':
                imports, classes, functions = PythonParser.parse(file_path)
            else:
                imports, classes, functions = RegexParser.parse(file_path, language)
            
            # Create file model
            file_model = FileModel(
                path=file_path,
                language=language,
                imports=imports,
                classes=classes,
                functions=functions,
                relative_path=os.path.relpath(file_path, self.root_dir)
            )
            self.files.append(file_model)
        
        return self.files

class MermaidRenderer:
    """Renders Mermaid diagrams from analyzed codebase"""
    
    def __init__(self, files: List[FileModel], group_folders: bool = True):
        self.files = files
        self.group_folders = group_folders
    
    def render_structure(self) -> str:
        """Render folder/file hierarchy as Mermaid flowchart"""
        lines = ["flowchart LR"]
        
        if self.group_folders:
            # Group by top-level directories
            folders = defaultdict(list)
            for file in self.files:
                parts = Path(file.relative_path).parts
                if len(parts) > 1:
                    top_folder = parts[0]
                    folders[top_folder].append(file)
                else:
                    folders['root'].append(file)
            
            for folder, folder_files in folders.items():
                if folder != 'root':
                    lines.append(f"  subgraph {self._sanitize_id(folder)}[\"{folder}\"]")
                
                for file in folder_files:
                    file_id = self._sanitize_id(file.relative_path)
                    file_name = Path(file.relative_path).name
                    lines.append(f"    {file_id}[\"{file_name}\\n({file.language})\"]")
                
                if folder != 'root':
                    lines.append("  end")
        else:
            # Simple file listing
            for file in self.files:
                file_id = self._sanitize_id(file.relative_path)
                file_name = Path(file.relative_path).name
                lines.append(f"  {file_id}[\"{file_name}\\n({file.language})\"]")
        
        return "\n".join(lines)
    
    def render_dependencies(self) -> str:
        """Render import/dependency graph as Mermaid flowchart"""
        lines = ["flowchart LR"]
        
        # Collect all internal and external modules
        internal_modules = set()
        external_modules = set()
        
        # First pass: identify internal vs external
        file_modules = {}
        for file in self.files:
            module_name = Path(file.relative_path).stem
            file_modules[module_name] = file
            internal_modules.add(module_name)
        
        # Second pass: create dependency graph
        for file in self.files:
            file_id = self._sanitize_id(file.relative_path)
            file_name = Path(file.relative_path).stem
            
            for imp in file.imports:
                # Clean import name
                import_name = imp.split('.')[0]
                
                if import_name in internal_modules:
                    # Internal dependency
                    target_id = self._sanitize_id(file_modules[import_name].relative_path)
                    lines.append(f"  {file_id} --> {target_id}")
                else:
                    # External dependency
                    external_modules.add(import_name)
                    ext_id = self._sanitize_id(f"ext_{import_name}")
                    lines.append(f"  {file_id} --> {ext_id}")
        
        # Add node definitions
        for file in self.files:
            file_id = self._sanitize_id(file.relative_path)
            file_name = Path(file.relative_path).stem
            lines.append(f"  {file_id}[\"{file_name}\"]")
        
        # Add external dependencies with special styling
        for ext_mod in external_modules:
            ext_id = self._sanitize_id(f"ext_{ext_mod}")
            lines.append(f"  {ext_id}[\"{ext_mod}\"]")
            lines.append(f"  classDef external fill:#f9f,stroke:#333,stroke-width:2px")
            lines.append(f"  class {ext_id} external")
        
        return "\n".join(lines)
    
    def render_classes(self) -> str:
        """Render class diagram"""
        lines = ["classDiagram"]
        
        all_classes = {}
        
        # Collect all classes
        for file in self.files:
            for cls in file.classes:
                class_name = cls['name']
                all_classes[class_name] = cls
        
        # Define classes and relationships
        for class_name, cls_info in all_classes.items():
            # Class definition
            lines.append(f"  class {class_name} {{")
            
            # Add methods
            for method in cls_info.get('methods', []):
                lines.append(f"    +{method}()")
            
            lines.append("  }")
            
            # Inheritance relationships
            for base in cls_info.get('bases', []):
                if base in all_classes:
                    lines.append(f"  {base} <|-- {class_name}")
        
        return "\n".join(lines)
    
    def _sanitize_id(self, name: str) -> str:
        """Sanitize name for use as Mermaid node ID"""
        # Replace invalid characters with underscores
        sanitized = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        # Ensure it starts with a letter or underscore
        if sanitized and sanitized[0].isdigit():
            sanitized = f"_{sanitized}"
        return sanitized or "unknown"

def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Generate Mermaid diagrams from codebase structure"
    )
    
    parser.add_argument(
        "directory",
        help="Directory to analyze"
    )
    
    parser.add_argument(
        "-o", "--output",
        default="./diagrams",
        help="Output directory for Mermaid files (default: ./diagrams)"
    )
    
    parser.add_argument(
        "--diagram",
        choices=["all", "structure", "deps", "classes"],
        default="all",
        help="Type of diagram to generate (default: all)"
    )
    
    parser.add_argument(
        "--exclude",
        action="append",
        help="Additional patterns to exclude (can be used multiple times)"
    )
    
    parser.add_argument(
        "--no-group-folders",
        action="store_true",
        help="Don't group files by folders in structure diagram"
    )
    
    parser.add_argument(
        "--max-nodes",
        type=int,
        default=100,
        help="Maximum number of nodes per diagram (default: 100)"
    )
    
    args = parser.parse_args()
    
    # Analyze codebase
    print(f"Analyzing codebase in {args.directory}...")
    analyzer = CodebaseAnalyzer(args.directory, args.exclude)
    files = analyzer.analyze()
    
    if not files:
        print("No source files found!")
        return
    
    print(f"Found {len(files)} source files")
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate diagrams
    renderer = MermaidRenderer(files, not args.no_group_folders)
    
    if args.diagram in ["all", "structure"]:
        print("Generating structure diagram...")
        structure_mmd = renderer.render_structure()
        (output_dir / "structure.mmd").write_text(structure_mmd)
    
    if args.diagram in ["all", "deps"]:
        print("Generating dependencies diagram...")
        deps_mmd = renderer.render_dependencies()
        (output_dir / "deps.mmd").write_text(deps_mmd)
    
    if args.diagram in ["all", "classes"]:
        print("Generating class diagram...")
        classes_mmd = renderer.render_classes()
        (output_dir / "classes.mmd").write_text(classes_mmd)
    
    print(f"\nDiagrams saved to {output_dir}")
    print("View them at: https://mermaid.live/")

if __name__ == "__main__":
    main()

# Save the complete code to a file
code_content = '''#!/usr/bin/env python3
"""
code2mermaid.py - Codebase Visualizer with Mermaid Diagrams

A Python CLI tool that scans a folder of source code files (multi-language) and
generates Mermaid diagrams to visualize the program's structure, dependencies, and classes.
"""

import os
import ast
import re
import argparse
import fnmatch
from pathlib import Path
from typing import List, Dict, Set, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict

@dataclass
class FileModel:
    """Data model for parsed file information"""
    path: str
    language: str
    imports: List[str] = field(default_factory=list)
    classes: List[Dict] = field(default_factory=list)
    functions: List[str] = field(default_factory=list)
    relative_path: str = ""

class LanguageDetector:
    """Detects programming language by file extension"""
    
    LANGUAGE_MAP = {
        '.py': 'python',
        '.js': 'javascript',
        '.ts': 'typescript',
        '.jsx': 'javascript',
        '.tsx': 'typescript',
        '.java': 'java',
        '.cs': 'csharp',
        '.go': 'go',
        '.cpp': 'cpp',
        '.c': 'c',
        '.h': 'c',
        '.hpp': 'cpp'
    }
    
    @classmethod
    def detect(cls, file_path: str) -> Optional[str]:
        """Detect language from file extension"""
        ext = Path(file_path).suffix.lower()
        return cls.LANGUAGE_MAP.get(ext)

class PythonParser:
    """AST-based parser for Python files"""
    
    @staticmethod
    def parse(file_path: str) -> Tuple[List[str], List[Dict], List[str]]:
        """Parse Python file and extract imports, classes, and functions"""
        imports = []
        classes = []
        functions = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.append(node.module)
                elif isinstance(node, ast.ClassDef):
                    bases = [base.id if isinstance(base, ast.Name) else str(base) 
                            for base in node.bases]
                    methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                    classes.append({
                        'name': node.name,
                        'bases': bases,
                        'methods': methods
                    })
                elif isinstance(node, ast.FunctionDef):
                    # Only top-level functions
                    if isinstance(tree, ast.Module) and node in tree.body:
                        functions.append(node.name)
        
        except Exception as e:
            print(f"Warning: Could not parse {file_path}: {e}")
        
        return imports, classes, functions

class RegexParser:
    """Regex-based parser for other languages"""
    
    PATTERNS = {
        'javascript': {
            'imports': [
                r'import\\s+.*?from\\s+[\\'\\"]([^\\'\\\"]+)[\\'\\"]',
                r'require\\s*\\(\\s*[\\'\\"]([^\\'\\\"]+)[\\'\\\"]\\s*\\)',
                r'import\\s*\\(\\s*[\\'\\"]([^\\'\\\"]+)[\\'\\\"]\\s*\\)'
            ],
            'classes': [r'class\\s+(\\w+)(?:\\s+extends\\s+(\\w+))?'],
            'functions': [r'function\\s+(\\w+)\\s*\\(', r'const\\s+(\\w+)\\s*=\\s*(?:async\\s*)?\\(']
        },
        'typescript': {
            'imports': [
                r'import\\s+.*?from\\s+[\\'\\"]([^\\'\\\"]+)[\\'\\"]',
                r'import\\s*\\(\\s*[\\'\\"]([^\\'\\\"]+)[\\'\\\"]\\s*\\)'
            ],
            'classes': [r'class\\s+(\\w+)(?:\\s+extends\\s+(\\w+))?'],
            'functions': [r'function\\s+(\\w+)\\s*\\(', r'const\\s+(\\w+)\\s*=\\s*(?:async\\s*)?\\(']
        },
        'java': {
            'imports': [r'import\\s+([^;]+);'],
            'classes': [r'class\\s+(\\w+)(?:\\s+extends\\s+(\\w+))?'],
            'functions': [r'(?:public|private|protected)?\\s*(?:static\\s+)?[\\w<>\\[\\]]+\\s+(\\w+)\\s*\\(']
        },
        'csharp': {
            'imports': [r'using\\s+([^;]+);'],
            'classes': [r'class\\s+(\\w+)(?:\\s*:\\s*(\\w+))?'],
            'functions': [r'(?:public|private|protected)?\\s*(?:static\\s+)?[\\w<>\\[\\]]+\\s+(\\w+)\\s*\\(']
        },
        'go': {
            'imports': [r'import\\s+[\\'\\"]([^\\'\\\"]+)[\\'\\"]', r'import\\s*\\(\\s*[\\'\\"]([^\\'\\\"]+)[\\'\\"]'],
            'classes': [r'type\\s+(\\w+)\\s+struct'],
            'functions': [r'func\\s+(?:\\(\\w+\\s+\\*?\\w+\\)\\s+)?(\\w+)\\s*\\(']
        }
    }
    
    @classmethod
    def parse(cls, file_path: str, language: str) -> Tuple[List[str], List[Dict], List[str]]:
        """Parse file using regex patterns"""
        imports = []
        classes = []
        functions = []
        
        if language not in cls.PATTERNS:
            return imports, classes, functions
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            patterns = cls.PATTERNS[language]
            
            # Extract imports
            for pattern in patterns.get('imports', []):
                matches = re.findall(pattern, content, re.MULTILINE)
                imports.extend(matches)
            
            # Extract classes
            for pattern in patterns.get('classes', []):
                matches = re.findall(pattern, content, re.MULTILINE)
                for match in matches:
                    if isinstance(match, tuple):
                        name, base = match
                        classes.append({
                            'name': name,
                            'bases': [base] if base else [],
                            'methods': []  # Methods extraction would require more complex parsing
                        })
                    else:
                        classes.append({
                            'name': match,
                            'bases': [],
                            'methods': []
                        })
            
            # Extract functions
            for pattern in patterns.get('functions', []):
                matches = re.findall(pattern, content, re.MULTILINE)
                functions.extend(matches)
        
        except Exception as e:
            print(f"Warning: Could not parse {file_path}: {e}")
        
        return imports, classes, functions

class DirectoryScanner:
    """Scans directories and filters files"""
    
    DEFAULT_EXCLUDES = [
        'node_modules', '.git', '__pycache__', '.pytest_cache', 
        'venv', 'env', '.env', 'dist', 'build', 'target',
        '*.pyc', '*.pyo', '*.pyd', '.DS_Store', 'Thumbs.db'
    ]
    
    def __init__(self, exclude_patterns: List[str] = None):
        self.exclude_patterns = self.DEFAULT_EXCLUDES + (exclude_patterns or [])
    
    def should_exclude(self, path: str) -> bool:
        """Check if path should be excluded"""
        path_name = os.path.basename(path)
        for pattern in self.exclude_patterns:
            if fnmatch.fnmatch(path_name, pattern) or fnmatch.fnmatch(path, pattern):
                return True
        return False
    
    def scan(self, root_dir: str) -> List[str]:
        """Scan directory and return list of source files"""
        files = []
        root_path = Path(root_dir)
        
        for file_path in root_path.rglob('*'):
            if file_path.is_file():
                str_path = str(file_path)
                if not self.should_exclude(str_path) and LanguageDetector.detect(str_path):
                    files.append(str_path)
        
        return files

class CodebaseAnalyzer:
    """Main analyzer that coordinates parsing and analysis"""
    
    def __init__(self, root_dir: str, exclude_patterns: List[str] = None):
        self.root_dir = Path(root_dir).resolve()
        self.scanner = DirectoryScanner(exclude_patterns)
        self.files: List[FileModel] = []
    
    def analyze(self) -> List[FileModel]:
        """Analyze codebase and return file models"""
        file_paths = self.scanner.scan(str(self.root_dir))
        
        for file_path in file_paths:
            language = LanguageDetector.detect(file_path)
            if not language:
                continue
            
            # Parse file based on language
            if language == 'python':
                imports, classes, functions = PythonParser.parse(file_path)
            else:
                imports, classes, functions = RegexParser.parse(file_path, language)
            
            # Create file model
            file_model = FileModel(
                path=file_path,
                language=language,
                imports=imports,
                classes=classes,
                functions=functions,
                relative_path=os.path.relpath(file_path, self.root_dir)
            )
            self.files.append(file_model)
        
        return self.files

class MermaidRenderer:
    """Renders Mermaid diagrams from analyzed codebase"""
    
    def __init__(self, files: List[FileModel], group_folders: bool = True):
        self.files = files
        self.group_folders = group_folders
    
    def render_structure(self) -> str:
        """Render folder/file hierarchy as Mermaid flowchart"""
        lines = ["flowchart LR"]
        
        if self.group_folders:
            # Group by top-level directories
            folders = defaultdict(list)
            for file in self.files:
                parts = Path(file.relative_path).parts
                if len(parts) > 1:
                    top_folder = parts[0]
                    folders[top_folder].append(file)
                else:
                    folders['root'].append(file)
            
            for folder, folder_files in folders.items():
                if folder != 'root':
                    lines.append(f"  subgraph {self._sanitize_id(folder)}[\\"{folder}\\"]")
                
                for file in folder_files:
                    file_id = self._sanitize_id(file.relative_path)
                    file_name = Path(file.relative_path).name
                    lines.append(f"    {file_id}[\\"{file_name}\\\\n({file.language})\\"]")
                
                if folder != 'root':
                    lines.append("  end")
        else:
            # Simple file listing
            for file in self.files:
                file_id = self._sanitize_id(file.relative_path)
                file_name = Path(file.relative_path).name
                lines.append(f"  {file_id}[\\"{file_name}\\\\n({file.language})\\"]")
        
        return "\\n".join(lines)
    
    def render_dependencies(self) -> str:
        """Render import/dependency graph as Mermaid flowchart"""
        lines = ["flowchart LR"]
        
        # Collect all internal and external modules
        internal_modules = set()
        external_modules = set()
        
        # First pass: identify internal vs external
        file_modules = {}
        for file in self.files:
            module_name = Path(file.relative_path).stem
            file_modules[module_name] = file
            internal_modules.add(module_name)
        
        # Second pass: create dependency graph
        for file in self.files:
            file_id = self._sanitize_id(file.relative_path)
            file_name = Path(file.relative_path).stem
            
            for imp in file.imports:
                # Clean import name
                import_name = imp.split('.')[0]
                
                if import_name in internal_modules:
                    # Internal dependency
                    target_id = self._sanitize_id(file_modules[import_name].relative_path)
                    lines.append(f"  {file_id} --> {target_id}")
                else:
                    # External dependency
                    external_modules.add(import_name)
                    ext_id = self._sanitize_id(f"ext_{import_name}")
                    lines.append(f"  {file_id} --> {ext_id}")
        
        # Add node definitions
        for file in self.files:
            file_id = self._sanitize_id(file.relative_path)
            file_name = Path(file.relative_path).stem
            lines.append(f"  {file_id}[\\"{file_name}\\"]")
        
        # Add external dependencies with special styling
        for ext_mod in external_modules:
            ext_id = self._sanitize_id(f"ext_{ext_mod}")
            lines.append(f"  {ext_id}[\\"{ext_mod}\\"]")
            lines.append(f"  classDef external fill:#f9f,stroke:#333,stroke-width:2px")
            lines.append(f"  class {ext_id} external")
        
        return "\\n".join(lines)
    
    def render_classes(self) -> str:
        """Render class diagram"""
        lines = ["classDiagram"]
        
        all_classes = {}
        
        # Collect all classes
        for file in self.files:
            for cls in file.classes:
                class_name = cls['name']
                all_classes[class_name] = cls
        
        # Define classes and relationships
        for class_name, cls_info in all_classes.items():
            # Class definition
            lines.append(f"  class {class_name} {{")
            
            # Add methods
            for method in cls_info.get('methods', []):
                lines.append(f"    +{method}()")
            
            lines.append("  }")
            
            # Inheritance relationships
            for base in cls_info.get('bases', []):
                if base in all_classes:
                    lines.append(f"  {base} <|-- {class_name}")
        
        return "\\n".join(lines)
    
    def _sanitize_id(self, name: str) -> str:
        """Sanitize name for use as Mermaid node ID"""
        # Replace invalid characters with underscores
        sanitized = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        # Ensure it starts with a letter or underscore
        if sanitized and sanitized[0].isdigit():
            sanitized = f"_{sanitized}"
        return sanitized or "unknown"

def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Generate Mermaid diagrams from codebase structure"
    )
    
    parser.add_argument(
        "directory",
        help="Directory to analyze"
    )
    
    parser.add_argument(
        "-o", "--output",
        default="./diagrams",
        help="Output directory for Mermaid files (default: ./diagrams)"
    )
    
    parser.add_argument(
        "--diagram",
        choices=["all", "structure", "deps", "classes"],
        default="all",
        help="Type of diagram to generate (default: all)"
    )
    
    parser.add_argument(
        "--exclude",
        action="append",
        help="Additional patterns to exclude (can be used multiple times)"
    )
    
    parser.add_argument(
        "--no-group-folders",
        action="store_true",
        help="Don't group files by folders in structure diagram"
    )
    
    parser.add_argument(
        "--max-nodes",
        type=int,
        default=100,
        help="Maximum number of nodes per diagram (default: 100)"
    )
    
    args = parser.parse_args()
    
    # Analyze codebase
    print(f"Analyzing codebase in {args.directory}...")
    analyzer = CodebaseAnalyzer(args.directory, args.exclude)
    files = analyzer.analyze()
    
    if not files:
        print("No source files found!")
        return
    
    print(f"Found {len(files)} source files")
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate diagrams
    renderer = MermaidRenderer(files, not args.no_group_folders)
    
    if args.diagram in ["all", "structure"]:
        print("Generating structure diagram...")
        structure_mmd = renderer.render_structure()
        (output_dir / "structure.mmd").write_text(structure_mmd)
    
    if args.diagram in ["all", "deps"]:
        print("Generating dependencies diagram...")
        deps_mmd = renderer.render_dependencies()
        (output_dir / "deps.mmd").write_text(deps_mmd)
    
    if args.diagram in ["all", "classes"]:
        print("Generating class diagram...")
        classes_mmd = renderer.render_classes()
        (output_dir / "classes.mmd").write_text(classes_mmd)
    
    print(f"\\nDiagrams saved to {output_dir}")
    print("View them at: https://mermaid.live/")

if __name__ == "__main__":
    main()
'''

with open('code2mermaid.py', 'w') as f:
    f.write(code_content)

print("✅ Created code2mermaid.py - Complete Codebase Visualizer!")