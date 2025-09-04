"""
Semantic Analyzer for MyLang Programming Language
Performs type checking and builds symbol tables to ensure program correctness.
"""

from typing import Dict, List, Optional, Union, Any
from ast_nodes import *


class SemanticError(Exception):
    """Exception raised when semantic analysis encounters an error"""
    pass


class Symbol:
    """Represents a symbol in the symbol table"""
    def __init__(self, name: str, symbol_type: str, value_type: Optional[str] = None):
        self.name = name
        self.symbol_type = symbol_type  # 'variable', 'function', etc.
        self.value_type = value_type    # 'int', 'bool', etc.
        self.declared = True
        self.initialized = False
    
    def __repr__(self):
        return f"Symbol({self.name}, {self.symbol_type}, {self.value_type})"


class SymbolTable:
    """Symbol table for tracking variables and their types"""
    
    def __init__(self, parent: Optional['SymbolTable'] = None):
        self.symbols: Dict[str, Symbol] = {}
        self.parent = parent
        self.scope_name = "global" if parent is None else "local"
    
    def define(self, name: str, symbol_type: str, value_type: Optional[str] = None) -> Symbol:
        """
        Define a new symbol in this scope.
        
        Args:
            name: Symbol name
            symbol_type: Type of symbol ('variable', 'function')
            value_type: Value type ('int', 'bool', etc.)
            
        Returns:
            The created symbol
            
        Raises:
            SemanticError: If symbol is already defined in this scope
        """
        if name in self.symbols:
            raise SemanticError(f"Symbol '{name}' is already defined in this scope")
        
        symbol = Symbol(name, symbol_type, value_type)
        self.symbols[name] = symbol
        return symbol
    
    def lookup(self, name: str) -> Optional[Symbol]:
        """
        Look up a symbol, checking parent scopes if not found locally.
        
        Args:
            name: Symbol name to look up
            
        Returns:
            Symbol if found, None otherwise
        """
        if name in self.symbols:
            return self.symbols[name]
        elif self.parent:
            return self.parent.lookup(name)
        else:
            return None
    
    def exists(self, name: str) -> bool:
        """Check if a symbol exists in this scope or parent scopes"""
        return self.lookup(name) is not None
    
    def __repr__(self):
        return f"SymbolTable({self.scope_name}, {list(self.symbols.keys())})"


class SemanticAnalyzer(ASTVisitor):
    """
    Semantic analyzer that performs type checking and builds symbol tables.
    Uses the visitor pattern to traverse the AST.
    """
    
    # Type compatibility rules
    NUMERIC_TYPES = {'int'}
    BOOLEAN_TYPES = {'bool'}
    ALL_TYPES = NUMERIC_TYPES | BOOLEAN_TYPES
    
    # Operator type rules
    ARITHMETIC_OPS = {'+', '-', '*', '/'}
    COMPARISON_OPS = {'==', '!=', '<', '>'}
    LOGICAL_OPS = {'&&', '||'}  # For future extension
    
    def __init__(self):
        """Initialize the semantic analyzer"""
        self.symbol_table = SymbolTable()
        self.current_function = None
        self.errors = []
    
    def error(self, message: str):
        """Add a semantic error to the error list"""
        error_msg = f"Semantic error: {message}"
        self.errors.append(error_msg)
        raise SemanticError(error_msg)
    
    def warning(self, message: str):
        """Add a warning (non-fatal error)"""
        self.errors.append(f"Warning: {message}")
    
    def analyze(self, ast: ProgramNode) -> bool:
        """
        Analyze the AST for semantic correctness.
        
        Args:
            ast: The program AST to analyze
            
        Returns:
            True if analysis succeeds, False if there are errors
        """
        try:
            ast.accept(self)
            return len(self.errors) == 0
        except SemanticError:
            return False
    
    def get_expression_type(self, expr: ExpressionNode) -> str:
        """
        Determine the type of an expression.
        
        Args:
            expr: The expression node
            
        Returns:
            The type string ('int', 'bool', etc.)
        """
        if isinstance(expr, NumberNode):
            return 'int'
        elif isinstance(expr, BooleanNode):
            return 'bool'
        elif isinstance(expr, VariableNode):
            symbol = self.symbol_table.lookup(expr.name)
            if not symbol:
                self.error(f"Undefined variable: '{expr.name}'")
            if not symbol.value_type:
                self.error(f"Variable '{expr.name}' has no type information")
            return symbol.value_type
        elif isinstance(expr, BinaryOpNode):
            return self.get_binary_op_type(expr)
        elif isinstance(expr, UnaryOpNode):
            return self.get_unary_op_type(expr)
        elif isinstance(expr, FunctionCallNode):
            # For now, assume function calls return int (can be extended)
            return 'int'
        else:
            self.error(f"Unknown expression type: {type(expr).__name__}")
    
    def get_binary_op_type(self, node: BinaryOpNode) -> str:
        """Determine the result type of a binary operation"""
        left_type = self.get_expression_type(node.left_node)
        right_type = self.get_expression_type(node.right_node)
        operator = node.operator
        
        # Arithmetic operations: require int operands, return int
        if operator in self.ARITHMETIC_OPS:
            if left_type != 'int' or right_type != 'int':
                self.error(f"Arithmetic operator '{operator}' requires int operands, "
                          f"got {left_type} and {right_type}")
            return 'int'
        
        # Comparison operations: require same types, return bool
        elif operator in self.COMPARISON_OPS:
            if operator in {'<', '>'}:
                # Relational operators require numeric types
                if left_type != 'int' or right_type != 'int':
                    self.error(f"Relational operator '{operator}' requires int operands, "
                              f"got {left_type} and {right_type}")
            else:
                # Equality operators require matching types
                if left_type != right_type:
                    self.error(f"Equality operator '{operator}' requires matching types, "
                              f"got {left_type} and {right_type}")
            return 'bool'
        
        else:
            self.error(f"Unknown binary operator: '{operator}'")
    
    def get_unary_op_type(self, node: UnaryOpNode) -> str:
        """Determine the result type of a unary operation"""
        operand_type = self.get_expression_type(node.operand)
        operator = node.operator
        
        if operator == '-':
            if operand_type != 'int':
                self.error(f"Unary minus requires int operand, got {operand_type}")
            return 'int'
        elif operator == '!':
            if operand_type != 'bool':
                self.error(f"Logical not requires bool operand, got {operand_type}")
            return 'bool'
        else:
            self.error(f"Unknown unary operator: '{operator}'")
    
    def check_type_compatibility(self, expected_type: str, actual_type: str, context: str):
        """Check if two types are compatible"""
        if expected_type != actual_type:
            self.error(f"{context}: expected {expected_type}, got {actual_type}")
    
    # Visitor methods for AST nodes
    
    def visit_program_node(self, node: ProgramNode):
        """Visit the program root node"""
        for statement in node.statements:
            statement.accept(self)
    
    def visit_number_node(self, node: NumberNode):
        """Visit a number literal node"""
        # Numbers are always valid
        pass
    
    def visit_boolean_node(self, node: BooleanNode):
        """Visit a boolean literal node"""
        # Booleans are always valid
        pass
    
    def visit_variable_node(self, node: VariableNode):
        """Visit a variable reference node"""
        symbol = self.symbol_table.lookup(node.name)
        if not symbol:
            self.error(f"Undefined variable: '{node.name}'")
        elif not symbol.initialized:
            self.warning(f"Variable '{node.name}' may be used before initialization")
    
    def visit_binary_op_node(self, node: BinaryOpNode):
        """Visit a binary operation node"""
        # Visit child nodes first
        node.left_node.accept(self)
        node.right_node.accept(self)
        
        # Type checking is handled by get_binary_op_type
        self.get_binary_op_type(node)
    
    def visit_unary_op_node(self, node: UnaryOpNode):
        """Visit a unary operation node"""
        node.operand.accept(self)
        self.get_unary_op_type(node)
    
    def visit_var_declare_node(self, node: VarDeclareNode):
        """Visit a variable declaration node"""
        # Check if variable is already declared in current scope
        if node.name in self.symbol_table.symbols:
            self.error(f"Variable '{node.name}' is already declared in this scope")
        
        # Analyze the initialization expression
        node.value_node.accept(self)
        
        # Check type compatibility
        expr_type = self.get_expression_type(node.value_node)
        self.check_type_compatibility(node.var_type, expr_type, 
                                    f"Variable declaration for '{node.name}'")
        
        # Add variable to symbol table
        symbol = self.symbol_table.define(node.name, 'variable', node.var_type)
        symbol.initialized = True
    
    def visit_assign_node(self, node: AssignNode):
        """Visit an assignment node"""
        # Check if variable is declared
        symbol = self.symbol_table.lookup(node.name)
        if not symbol:
            self.error(f"Assignment to undefined variable: '{node.name}'")
        if not symbol.value_type:
            self.error(f"Variable '{node.name}' has no type information")
        
        # Analyze the value expression
        node.value_node.accept(self)
        
        # Check type compatibility
        expr_type = self.get_expression_type(node.value_node)
        self.check_type_compatibility(symbol.value_type, expr_type,
                                    f"Assignment to variable '{node.name}'")
        
        # Mark variable as initialized
        symbol.initialized = True
    
    def visit_block_node(self, node: BlockNode):
        """Visit a block node (creates new scope)"""
        # Create new scope
        old_table = self.symbol_table
        self.symbol_table = SymbolTable(parent=old_table)
        
        try:
            # Visit all statements in the block
            for statement in node.statements:
                statement.accept(self)
        finally:
            # Restore previous scope
            self.symbol_table = old_table
    
    def visit_if_node(self, node: IfNode):
        """Visit an if statement node"""
        # Analyze condition
        node.condition_node.accept(self)
        
        # Check that condition is boolean
        condition_type = self.get_expression_type(node.condition_node)
        self.check_type_compatibility('bool', condition_type, "If condition")
        
        # Analyze body block
        node.body_block.accept(self)
        
        # Analyze else block if present
        if node.else_block:
            node.else_block.accept(self)
    
    def visit_print_node(self, node: 'PrintNode'):
        """Visit a print statement node"""
        # Validate that the expression is of a printable type
        expression_type = self.get_expression_type(node.expression)
        
        # Both int and bool are printable
        if expression_type not in ['int', 'bool']:
            self.error(f"Cannot print expression of type '{expression_type}'")
    
    def visit_function_decl_node(self, node: FunctionDeclNode):
        """Visit a function declaration node"""
        # Check if function is already declared
        if self.symbol_table.exists(node.name):
            self.error(f"Function '{node.name}' is already declared")
        
        # Add function to symbol table
        self.symbol_table.define(node.name, 'function', node.return_type)
        
        # Create new scope for function parameters and body
        old_table = self.symbol_table
        old_function = self.current_function
        self.symbol_table = SymbolTable(parent=old_table)
        self.current_function = node
        
        try:
            # Add parameters to function scope
            for param_name, param_type in node.parameters:
                if param_name in self.symbol_table.symbols:
                    self.error(f"Duplicate parameter name: '{param_name}'")
                symbol = self.symbol_table.define(param_name, 'variable', param_type)
                symbol.initialized = True
            
            # Analyze function body
            node.body.accept(self)
            
        finally:
            # Restore previous scope and function
            self.symbol_table = old_table
            self.current_function = old_function
    
    def visit_return_node(self, node: ReturnNode):
        """Visit a return statement node"""
        if not self.current_function:
            self.error("Return statement outside of function")
        
        if node.expression:
            node.expression.accept(self)
            expr_type = self.get_expression_type(node.expression)
            expected_type = self.current_function.return_type
            self.check_type_compatibility(expected_type, expr_type, "Return statement")
        else:
            # Void return
            if self.current_function.return_type != 'void':
                self.error(f"Function '{self.current_function.name}' expects return value of type "
                          f"{self.current_function.return_type}")
    
    def visit_function_call_node(self, node: FunctionCallNode):
        """Visit a function call node"""
        # Check if function is declared
        symbol = self.symbol_table.lookup(node.name)
        if not symbol:
            self.error(f"Undefined function: '{node.name}'")
        elif symbol.symbol_type != 'function':
            self.error(f"'{node.name}' is not a function")
        
        # For now, we'll skip parameter count and type checking
        # In a full implementation, we'd store function signatures
        
        # Analyze arguments
        for arg in node.arguments:
            arg.accept(self)


# Example usage and testing
if __name__ == "__main__":
    from lexer import Lexer
    from parser import Parser
    
    # Test the semantic analyzer with sample code
    sample_code = """
    let x: int = 10 + 5;
    let y: bool = true;
    let z: int = y;  // Type error: assigning bool to int
    if (x > 15) {
        y = false;
        x = x - 1;
    } else {
        x = x + 1;
    }
    """
    
    print("Sample code:")
    print(sample_code)
    print("\n" + "="*50)
    
    # Tokenize and parse
    lexer = Lexer(sample_code)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    ast = parser.parse()
    
    print("\nParsed AST:")
    printer = ASTPrinter()
    ast.accept(printer)
    
    # Perform semantic analysis
    print("\n" + "="*50)
    print("Semantic Analysis:")
    
    analyzer = SemanticAnalyzer()
    success = analyzer.analyze(ast)
    
    if analyzer.errors:
        print("\nErrors and warnings found:")
        for error in analyzer.errors:
            print(f"  {error}")
    else:
        print("\nNo semantic errors found!")
    
    print(f"\nSymbol table: {analyzer.symbol_table}")
    print(f"Analysis result: {'PASS' if success else 'FAIL'}")
