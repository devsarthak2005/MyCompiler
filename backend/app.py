"""
Flask API Backend for MyLang Compiler
Provides REST API endpoints for compiling MyLang code
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os
import traceback

# Add the current directory to Python path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from lexer import Lexer, LexerError
from parser import Parser, ParseError
from semantic_analyzer import SemanticAnalyzer, SemanticError
from code_generator import PythonCodeGenerator, CodeGenerationError
from ast_nodes import ASTPrinter
from interpreter import MyLangInterpreter
from examples import get_all_examples

app = Flask(__name__)
CORS(app)  # Enable CORS for all domains on all routes

class CompilerAPI:
    """API interface for the MyLang compiler"""
    
    def __init__(self):
        self.compiler = PythonCodeGenerator()
        self.interpreter = MyLangInterpreter()
    
    def compile_code(self, source_code: str):
        """
        Compile MyLang source code and return detailed results
        
        Args:
            source_code: MyLang source code as string
            
        Returns:
            Dictionary with compilation results
        """
        token_data = []
        try:
            # Initialize components
            lexer = Lexer(source_code)
            tokens = lexer.tokenize()
            
            # Convert tokens to serializable format
            token_data = [
                {
                    'type': token.type.value,
                    'value': token.value,
                    'line': token.line,
                    'column': token.column
                }
                for token in tokens if token.type.value != 'EOF'
            ]
            
            # Parse tokens to AST
            parser = Parser(tokens)
            ast = parser.parse()
            
            # Get AST representation
            ast_printer = ASTPrinter()
            ast_lines = []
            
            # Temporarily redirect print to capture AST representation
            import builtins
            original_print = builtins.print
            
            def capture_print(*args, **kwargs):
                ast_lines.append(' '.join(str(arg) for arg in args))
            
            builtins.print = capture_print
            ast.accept(ast_printer)
            builtins.print = original_print
            
            ast_representation = '\n'.join(ast_lines)
            
            # Perform semantic analysis
            semantic_analyzer = SemanticAnalyzer()
            semantic_success = semantic_analyzer.analyze(ast)
            
            # Generate Python code if semantic analysis passed
            python_code = ""
            execution_result = None
            
            if semantic_success:
                from code_generator import CodeGenerator
                code_gen = CodeGenerator()
                python_code = code_gen.generate(ast)
                
                # Execute the program
                execution_result = self.interpreter.execute_program(ast)
            
            return {
                'success': semantic_success,
                'tokens': token_data,
                'ast': ast_representation,
                'python_code': python_code,
                'execution': execution_result,
                'errors': semantic_analyzer.errors if not semantic_success else [],
                'warnings': []
            }
            
        except LexerError as e:
            return {
                'success': False,
                'tokens': [],
                'ast': '',
                'python_code': '',
                'errors': [str(e)],
                'warnings': []
            }
        except ParseError as e:
            return {
                'success': False,
                'tokens': token_data if 'token_data' in locals() else [],
                'ast': '',
                'python_code': '',
                'errors': [str(e)],
                'warnings': []
            }
        except Exception as e:
            return {
                'success': False,
                'tokens': [],
                'ast': '',
                'python_code': '',
                'errors': [f"Unexpected error: {str(e)}"],
                'warnings': []
            }


# Initialize API
compiler_api = CompilerAPI()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'MyLang Compiler API',
        'version': '1.0'
    })

@app.route('/compile', methods=['POST'])
def compile_code():
    """
    Compile MyLang source code
    
    Expected JSON payload:
    {
        "source_code": "let x: int = 5;"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'source_code' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing source_code in request body'
            }), 400
        
        source_code = data['source_code']
        
        if not isinstance(source_code, str):
            return jsonify({
                'success': False,
                'error': 'source_code must be a string'
            }), 400
        
        # Compile the code
        result = compiler_api.compile_code(source_code)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}',
            'traceback': traceback.format_exc()
        }), 500

@app.route('/examples', methods=['GET'])
def get_examples():
    """Get example MyLang programs"""
    try:
        examples_dict = get_all_examples()
        examples_list = []
        
        for name, example in examples_dict.items():
            examples_list.append({
                'name': name,
                'title': example['title'],
                'description': example['description'],
                'code': example['code']
            })
        
        return jsonify({'examples': examples_list})
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to load examples: {str(e)}'
        }), 500

@app.route('/execute', methods=['POST'])
def execute_code():
    """
    Execute MyLang source code and return runtime results
    
    Expected JSON payload:
    {
        "source_code": "let x: int = 5;"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'source_code' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing source_code in request body'
            }), 400
        
        source_code = data['source_code']
        
        if not isinstance(source_code, str):
            return jsonify({
                'success': False,
                'error': 'source_code must be a string'
            }), 400
        
        # Compile and execute the code
        try:
            lexer = Lexer(source_code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            
            # Semantic analysis first
            semantic_analyzer = SemanticAnalyzer()
            if not semantic_analyzer.analyze(ast):
                return jsonify({
                    'success': False,
                    'execution_output': '',
                    'final_variables': {},
                    'execution_log': [],
                    'errors': semantic_analyzer.errors
                })
            
            # Execute the program
            execution_result = compiler_api.interpreter.execute_program(ast)
            
            return jsonify({
                'success': execution_result['success'],
                'execution_output': execution_result.get('formatted_output', ''),
                'final_variables': execution_result['final_variables'],
                'execution_log': execution_result['execution_log'],
                'errors': [execution_result['error']] if execution_result['error'] else []
            })
            
        except (LexerError, ParseError) as e:
            return jsonify({
                'success': False,
                'execution_output': '',
                'final_variables': {},
                'execution_log': [],
                'errors': [str(e)]
            })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}',
            'traceback': traceback.format_exc()
        }), 500


@app.route('/validate', methods=['POST'])
def validate_syntax():
    """
    Validate MyLang syntax without full compilation
    """
    try:
        data = request.get_json()
        
        if not data or 'source_code' not in data:
            return jsonify({
                'valid': False,
                'errors': ['Missing source_code in request body']
            }), 400
        
        source_code = data['source_code']
        
        try:
            # Try lexing and parsing
            lexer = Lexer(source_code)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            
            return jsonify({
                'valid': True,
                'errors': []
            })
            
        except (LexerError, ParseError) as e:
            return jsonify({
                'valid': False,
                'errors': [str(e)]
            })
            
    except Exception as e:
        return jsonify({
            'valid': False,
            'errors': [f'Server error: {str(e)}']
        }), 500

if __name__ == '__main__':
    print("Starting MyLang Compiler API...")
    print("Available endpoints:")
    print("  GET  /health     - Health check")
    print("  POST /compile    - Compile MyLang code")
    print("  POST /execute    - Execute MyLang code")
    print("  POST /validate   - Validate syntax")
    print("  GET  /examples   - Get example programs")
    print()
    app.run(debug=True, host='0.0.0.0', port=5000)
