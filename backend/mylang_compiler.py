"""
MyLang Compiler - Main Entry Point
A complete compiler for the MyLang programming language that compiles to Python.

Usage:
    python mylang_compiler.py <input_file> [output_file]
    
Example:
    python mylang_compiler.py program.mylang program.py
"""

import sys
import os
from typing import Optional
from lexer import Lexer
from parser import Parser
from semantic_analyzer import SemanticAnalyzer
from code_generator import PythonCodeGenerator


class MyLangCompiler:
    """Main compiler class that orchestrates the compilation process"""
    
    def __init__(self):
        self.verbose = False
    
    def compile_file(self, input_file: str, output_file: Optional[str] = None) -> bool:
        """
        Compile a MyLang source file to Python.
        
        Args:
            input_file: Path to the MyLang source file
            output_file: Path for the output Python file (optional)
            
        Returns:
            True if compilation succeeded, False otherwise
        """
        # Determine output file name
        if output_file is None:
            base_name = os.path.splitext(input_file)[0]
            output_file = base_name + ".py"
        
        # Read source file
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                source_code = f.read()
        except IOError as e:
            print(f"Error reading input file '{input_file}': {e}")
            return False
        
        if self.verbose:
            print(f"Read {len(source_code)} characters from {input_file}")
        
        # Compile the source code
        compiler = PythonCodeGenerator()
        success = compiler.compile_and_save(source_code, output_file)
        
        if success and self.verbose:
            print(f"Compilation successful! Output written to {output_file}")
        
        return success
    
    def compile_string(self, source_code: str) -> tuple[str, list[str]]:
        """
        Compile MyLang source code from a string.
        
        Args:
            source_code: MyLang source code as a string
            
        Returns:
            Tuple of (generated_python_code, errors)
        """
        compiler = PythonCodeGenerator()
        return compiler.compile(source_code)


def print_usage():
    """Print usage information"""
    print("MyLang Compiler")
    print("===============")
    print()
    print("Usage:")
    print("  python mylang_compiler.py <input_file> [output_file]")
    print("  python mylang_compiler.py --help")
    print("  python mylang_compiler.py --version")
    print()
    print("Arguments:")
    print("  input_file    MyLang source file to compile")
    print("  output_file   Output Python file (optional, defaults to input_file.py)")
    print()
    print("Options:")
    print("  --help        Show this help message")
    print("  --version     Show version information") 
    print("  --verbose     Enable verbose output")
    print()
    print("Examples:")
    print("  python mylang_compiler.py program.mylang")
    print("  python mylang_compiler.py program.mylang output.py")
    print("  python mylang_compiler.py --verbose program.mylang")


def print_version():
    """Print version information"""
    print("MyLang Compiler v1.0")
    print("A compiler for the MyLang programming language")


def create_sample_program():
    """Create a sample MyLang program for testing"""
    sample_code = """let x: int = 42;
let y: bool = true;
let z: int = x + 8;

if (x > 40) {
    y = false;
    z = z * 2;
} else {
    z = z + 10;
}

let final_result: int = z - x;
"""
    
    with open("sample.mylang", 'w', encoding='utf-8') as f:
        f.write(sample_code)
    
    print("Created sample.mylang")
    return "sample.mylang"


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Error: No input file specified")
        print()
        print_usage()
        return 1
    
    # Handle special arguments
    if sys.argv[1] == "--help":
        print_usage()
        return 0
    elif sys.argv[1] == "--version":
        print_version()
        return 0
    elif sys.argv[1] == "--sample":
        sample_file = create_sample_program()
        print(f"Sample program created: {sample_file}")
        print("You can compile it with: python mylang_compiler.py sample.mylang")
        return 0
    
    # Check for verbose flag
    verbose = "--verbose" in sys.argv
    if verbose:
        sys.argv.remove("--verbose")
    
    # Get input and output files
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"Error: Input file '{input_file}' does not exist")
        return 1
    
    # Create compiler and compile
    compiler = MyLangCompiler()
    compiler.verbose = verbose
    
    print(f"Compiling {input_file}...")
    
    success = compiler.compile_file(input_file, output_file)
    
    if success:
        print("Compilation completed successfully!")
        return 0
    else:
        print("Compilation failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
