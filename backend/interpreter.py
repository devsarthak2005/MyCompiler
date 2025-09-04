"""
MyLang Interpreter - Executes MyLang programs directly
Provides runtime execution and variable tracking
"""

from typing import Dict, Any, List, Optional
from ast_nodes import *


class RuntimeError(Exception):
    """Exception raised during program execution"""
    pass


class MyLangInterpreter:
    """
    Interpreter for MyLang that executes programs directly.
    Maintains runtime state and provides execution results.
    """
    
    def __init__(self):
        self.variables: Dict[str, Any] = {}
        self.execution_log: List[str] = []
        self.final_state: Dict[str, Any] = {}
        self.output: List[str] = []  # Buffer for print statement output
    
    def reset(self):
        """Reset interpreter state for a new execution"""
        self.variables.clear()
        self.execution_log.clear()
        self.final_state.clear()
        self.output.clear()
    
    def log(self, message: str):
        """Log an execution step"""
        self.execution_log.append(message)
    
    def execute_program(self, ast: ProgramNode) -> Dict[str, Any]:
        """
        Execute a MyLang program from its AST.
        
        Args:
            ast: The program AST to execute
            
        Returns:
            Dictionary with execution results
        """
        self.reset()
        
        try:
            self.log("Starting program execution...")
            
            # Execute all statements
            for statement in ast.statements:
                self.execute_statement(statement)
            
            # Capture final state
            self.final_state = self.variables.copy()
            self.log("Program execution completed successfully")
            
            return {
                'success': True,
                'execution_log': self.execution_log,
                'final_variables': self.final_state,
                'print_output': self.output,  # Separate print output
                'formatted_output': self.format_output(),
                'error': None
            }
            
        except RuntimeError as e:
            return {
                'success': False,
                'execution_log': self.execution_log,
                'final_variables': self.variables.copy(),
                'print_output': self.output,
                'formatted_output': self.format_output(),
                'error': str(e)
            }
        except Exception as e:
            return {
                'success': False,
                'execution_log': self.execution_log,
                'final_variables': self.variables.copy(),
                'print_output': self.output,
                'formatted_output': self.format_output(),
                'error': f"Unexpected execution error: {str(e)}"
            }
    
    def execute_statement(self, stmt: StatementNode):
        """Execute a single statement"""
        if isinstance(stmt, VarDeclareNode):
            self.execute_var_declare(stmt)
        elif isinstance(stmt, AssignNode):
            self.execute_assign(stmt)
        elif isinstance(stmt, IfNode):
            self.execute_if(stmt)
        elif isinstance(stmt, BlockNode):
            self.execute_block(stmt)
        elif isinstance(stmt, PrintNode):
            self.execute_print(stmt)
        else:
            raise RuntimeError(f"Unknown statement type: {type(stmt).__name__}")
    
    def execute_var_declare(self, stmt: VarDeclareNode):
        """Execute a variable declaration"""
        value = self.evaluate_expression(stmt.value_node)
        
        # Type checking at runtime
        expected_type = self.mylang_to_python_type(stmt.var_type)
        if not isinstance(value, expected_type):
            raise RuntimeError(f"Type mismatch: cannot assign {type(value).__name__} to {stmt.var_type}")
        
        self.variables[stmt.name] = value
        self.log(f"Declared variable '{stmt.name}': {stmt.var_type} = {value}")
    
    def execute_assign(self, stmt: AssignNode):
        """Execute a variable assignment"""
        if stmt.name not in self.variables:
            raise RuntimeError(f"Undefined variable: '{stmt.name}'")
        
        old_value = self.variables[stmt.name]
        new_value = self.evaluate_expression(stmt.value_node)
        
        # Type checking - ensure same type as original declaration
        if type(old_value) != type(new_value):
            raise RuntimeError(f"Type mismatch: cannot assign {type(new_value).__name__} to {type(old_value).__name__}")
        
        self.variables[stmt.name] = new_value
        self.log(f"Assigned '{stmt.name}': {old_value} -> {new_value}")
    
    def execute_if(self, stmt: IfNode):
        """Execute an if statement"""
        condition_value = self.evaluate_expression(stmt.condition_node)
        
        if not isinstance(condition_value, bool):
            raise RuntimeError(f"If condition must be boolean, got {type(condition_value).__name__}")
        
        if condition_value:
            self.log(f"If condition is True - executing then block")
            self.execute_block(stmt.body_block)
        elif stmt.else_block:
            self.log(f"If condition is False - executing else block")
            self.execute_block(stmt.else_block)
        else:
            self.log(f"If condition is False - no else block")
    
    def execute_block(self, block: BlockNode):
        """Execute a block of statements"""
        for statement in block.statements:
            self.execute_statement(statement)
    
    def execute_print(self, stmt: 'PrintNode'):
        """Execute a print statement"""
        value = self.evaluate_expression(stmt.expression)
        output = str(value)
        
        # Add to output buffer
        self.output.append(output)
        self.log(f"Print: {output}")
    
    def evaluate_expression(self, expr: ExpressionNode) -> Any:
        """Evaluate an expression and return its value"""
        if isinstance(expr, NumberNode):
            return expr.value
        elif isinstance(expr, BooleanNode):
            return expr.value
        elif isinstance(expr, VariableNode):
            if expr.name not in self.variables:
                raise RuntimeError(f"Undefined variable: '{expr.name}'")
            return self.variables[expr.name]
        elif isinstance(expr, BinaryOpNode):
            return self.evaluate_binary_op(expr)
        elif isinstance(expr, UnaryOpNode):
            return self.evaluate_unary_op(expr)
        else:
            raise RuntimeError(f"Unknown expression type: {type(expr).__name__}")
    
    def evaluate_binary_op(self, expr: BinaryOpNode) -> Any:
        """Evaluate a binary operation"""
        left_val = self.evaluate_expression(expr.left_node)
        right_val = self.evaluate_expression(expr.right_node)
        op = expr.operator
        
        # Arithmetic operations
        if op == '+':
            if isinstance(left_val, int) and isinstance(right_val, int):
                return left_val + right_val
            else:
                raise RuntimeError(f"Addition requires int operands, got {type(left_val).__name__} and {type(right_val).__name__}")
        
        elif op == '-':
            if isinstance(left_val, int) and isinstance(right_val, int):
                return left_val - right_val
            else:
                raise RuntimeError(f"Subtraction requires int operands")
        
        elif op == '*':
            if isinstance(left_val, int) and isinstance(right_val, int):
                return left_val * right_val
            else:
                raise RuntimeError(f"Multiplication requires int operands")
        
        elif op == '/':
            if isinstance(left_val, int) and isinstance(right_val, int):
                if right_val == 0:
                    raise RuntimeError("Division by zero")
                return left_val // right_val  # Integer division
            else:
                raise RuntimeError(f"Division requires int operands")
        
        # Comparison operations
        elif op == '==':
            return left_val == right_val
        
        elif op == '!=':
            return left_val != right_val
        
        elif op == '<':
            if isinstance(left_val, int) and isinstance(right_val, int):
                return left_val < right_val
            else:
                raise RuntimeError(f"Less than requires int operands")
        
        elif op == '>':
            if isinstance(left_val, int) and isinstance(right_val, int):
                return left_val > right_val
            else:
                raise RuntimeError(f"Greater than requires int operands")
        
        else:
            raise RuntimeError(f"Unknown binary operator: {op}")
    
    def evaluate_unary_op(self, expr: UnaryOpNode) -> Any:
        """Evaluate a unary operation"""
        operand_val = self.evaluate_expression(expr.operand)
        op = expr.operator
        
        if op == '-':
            if isinstance(operand_val, int):
                return -operand_val
            else:
                raise RuntimeError(f"Unary minus requires int operand")
        
        elif op == '!':
            if isinstance(operand_val, bool):
                return not operand_val
            else:
                raise RuntimeError(f"Logical not requires bool operand")
        
        else:
            raise RuntimeError(f"Unknown unary operator: {op}")
    
    def mylang_to_python_type(self, mylang_type: str) -> type:
        """Convert MyLang type to Python type"""
        type_map = {
            'int': int,
            'bool': bool
        }
        return type_map.get(mylang_type, object)
    
    def format_output(self) -> str:
        """Format the execution output for display"""
        output_lines = []
        
        # Show print output first if there is any
        if self.output:
            output_lines.append("=== Program Output ===")
            for output_line in self.output:
                output_lines.append(output_line)
            output_lines.append("")
        
        # Show execution log
        output_lines.append("=== Execution Trace ===")
        for log_entry in self.execution_log:
            output_lines.append(log_entry)
        
        output_lines.append("")
        output_lines.append("=== Final Variable Values ===")
        
        if self.final_state:
            for name, value in sorted(self.final_state.items()):
                value_type = "int" if isinstance(value, int) else "bool" if isinstance(value, bool) else "unknown"
                output_lines.append(f"{name}: {value_type} = {value}")
        else:
            output_lines.append("No variables defined")
        
        return "\n".join(output_lines)


# Example usage and testing
if __name__ == "__main__":
    from lexer import Lexer
    from parser import Parser
    from semantic_analyzer import SemanticAnalyzer
    
    # Test the interpreter with sample code
    sample_code = """
    let x: int = 10;
    let y: bool = true;
    
    if (x > 5) {
        y = false;
        x = x + 5;
    } else {
        x = x * 2;
    }
    
    let result: int = x * 2;
    """
    
    print("MyLang Interpreter Test")
    print("=" * 40)
    print("Source code:")
    print(sample_code)
    print()
    
    try:
        # Compile to AST
        lexer = Lexer(sample_code)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        ast = parser.parse()
        
        # Semantic analysis
        analyzer = SemanticAnalyzer()
        if not analyzer.analyze(ast):
            print("Semantic errors:")
            for error in analyzer.errors:
                print(f"  {error}")
        else:
            # Execute the program
            interpreter = MyLangInterpreter()
            result = interpreter.execute_program(ast)
            
            if result['success']:
                print("Execution Results:")
                print(result['output'])
            else:
                print("Execution failed:")
                print(f"Error: {result['error']}")
                print("\nExecution log:")
                print(result['output'])
    
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
