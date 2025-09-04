"""
Parser for MyLang Programming Language
Converts tokens into an Abstract Syntax Tree (AST) using recursive descent parsing
with operator precedence handling.
"""

from typing import List, Optional, Union
from lexer import Token, TokenType, Lexer
from ast_nodes import *


class ParseError(Exception):
    """Exception raised when the parser encounters a syntax error"""
    pass


class Parser:
    """
    Recursive descent parser for MyLang with operator precedence parsing.
    Converts a stream of tokens into an Abstract Syntax Tree.
    """
    
    # Operator precedence levels (higher number = higher precedence)
    PRECEDENCE = {
        '==': 1, '!=': 1,           # Equality
        '<': 2, '>': 2,             # Comparison  
        '+': 3, '-': 3,             # Addition/Subtraction
        '*': 4, '/': 4,             # Multiplication/Division
    }
    
    def __init__(self, tokens: List[Token]):
        """
        Initialize the parser with a list of tokens.
        
        Args:
            tokens: List of tokens from the lexer
        """
        self.tokens = tokens
        self.position = 0
        self.current_token = self.tokens[0] if tokens else None
    
    def error(self, message: str):
        """Raise a parse error with current token information"""
        if self.current_token:
            raise ParseError(f"Parse error at line {self.current_token.line}, "
                           f"column {self.current_token.column}: {message}. "
                           f"Got token: {self.current_token}")
        else:
            raise ParseError(f"Parse error: {message}. Unexpected end of input.")
    
    def advance(self):
        """Move to the next token"""
        self.position += 1
        if self.position >= len(self.tokens):
            self.current_token = None
        else:
            self.current_token = self.tokens[self.position]
    
    def peek(self, offset: int = 1) -> Optional[Token]:
        """Look ahead at the token at current position + offset"""
        peek_pos = self.position + offset
        if peek_pos >= len(self.tokens):
            return None
        return self.tokens[peek_pos]
    
    def match(self, *token_types: TokenType) -> bool:
        """Check if current token matches any of the given types"""
        if self.current_token is None:
            return False
        return self.current_token.type in token_types
    
    def consume(self, token_type: TokenType, message: str = "") -> Token:
        """
        Consume a token of the expected type, or raise an error.
        
        Args:
            token_type: Expected token type
            message: Custom error message
            
        Returns:
            The consumed token
        """
        if self.current_token is None or self.current_token.type != token_type:
            error_msg = message or f"Expected {token_type.value}"
            self.error(error_msg)
        
        token = self.current_token
        self.advance()
        return token
    
    def parse(self) -> ProgramNode:
        """
        Parse the entire program.
        
        Returns:
            ProgramNode representing the entire program
        """
        statements = []
        
        while self.current_token and self.current_token.type != TokenType.EOF:
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)
        
        return ProgramNode(statements)
    
    def parse_statement(self) -> Optional[StatementNode]:
        """
        Parse a single statement.
        
        Returns:
            A StatementNode or None
        """
        if not self.current_token:
            return None
        
        # Variable declaration: let <name>: <type> = <expression>; OR <type> <name> = <expression>;
        if self.match(TokenType.LET):
            return self.parse_variable_declaration()
        elif self.match(TokenType.INT_TYPE, TokenType.BOOL_TYPE):
            return self.parse_typed_variable_declaration()
        
        # If statement: if (<condition>) { <body> } else { <else_body> }
        elif self.match(TokenType.IF):
            return self.parse_if_statement()
        
        # Print statement: print(<expression>);
        elif self.match(TokenType.PRINT):
            return self.parse_print_statement()
        
        # Function declaration: fun <name>(<params>) { <body> }
        elif self.match(TokenType.FUN):
            return self.parse_function_declaration()
        
        # Return statement: return <expression>;
        elif self.match(TokenType.RETURN):
            return self.parse_return_statement()
        
        # Assignment or expression statement
        elif self.match(TokenType.IDENTIFIER):
            # Look ahead to see if it's an assignment
            next_token = self.peek()
            if next_token and next_token.type == TokenType.ASSIGN:
                return self.parse_assignment()
            else:
                # For now, we'll treat this as an assignment without explicit assignment
                # In a more complete parser, we might handle expression statements differently
                self.error(f"Unexpected identifier without assignment: {self.current_token.value}")
        
        else:
            self.error(f"Unexpected token: {self.current_token.value}")
    
    def parse_variable_declaration(self) -> VarDeclareNode:
        """
        Parse a variable declaration: let <name>: <type> = <expression>;
        """
        self.consume(TokenType.LET)
        
        # Get variable name
        name_token = self.consume(TokenType.IDENTIFIER, "Expected variable name")
        name = name_token.value
        
        # Consume colon
        self.consume(TokenType.COLON, "Expected ':' after variable name")
        
        # Get type
        if self.match(TokenType.INT_TYPE):
            if self.current_token is not None:
                var_type = self.current_token.value
                self.advance()
            else:
                self.error("Expected type (int or bool), but got end of input")
        elif self.match(TokenType.BOOL_TYPE):
            if self.current_token is not None:
                var_type = self.current_token.value
                self.advance()
            else:
                self.error("Expected type (int or bool), but got end of input")
        else:
            self.error("Expected type (int or bool)")
            var_type = ""  # This line won't be reached due to error, but helps type checker
        
        # Consume assignment operator
        self.consume(TokenType.ASSIGN, "Expected '=' after type")
        
        # Parse initialization expression
        value_node = self.parse_expression()
        
        # Consume semicolon
        self.consume(TokenType.SEMICOLON, "Expected ';' after variable declaration")
        
        return VarDeclareNode(name, var_type, value_node)
    
    def parse_typed_variable_declaration(self) -> VarDeclareNode:
        """
        Parse a typed variable declaration: <type> <name> = <expression>;
        """
        # Get type (already matched)
        if self.current_token is not None:
            var_type = self.current_token.value
            self.advance()
        else:
            self.error("Expected type (int or bool), but got end of input")
            var_type = ""  # This line won't be reached due to error
        
        # Get variable name
        name_token = self.consume(TokenType.IDENTIFIER, "Expected variable name")
        name = name_token.value
        
        # Consume assignment operator
        self.consume(TokenType.ASSIGN, "Expected '=' after variable name")
        
        # Parse initialization expression
        value_node = self.parse_expression()
        
        # Consume semicolon
        self.consume(TokenType.SEMICOLON, "Expected ';' after variable declaration")
        
        return VarDeclareNode(name, var_type, value_node)
    
    def parse_assignment(self) -> AssignNode:
        """
        Parse an assignment statement: <name> = <expression>;
        """
        name_token = self.consume(TokenType.IDENTIFIER, "Expected variable name")
        name = name_token.value
        
        self.consume(TokenType.ASSIGN, "Expected '='")
        
        value_node = self.parse_expression()
        
        self.consume(TokenType.SEMICOLON, "Expected ';' after assignment")
        
        return AssignNode(name, value_node)
    
    def parse_if_statement(self) -> IfNode:
        """
        Parse an if statement: if (<condition>) { <body> } else { <else_body> }
        """
        self.consume(TokenType.IF)
        
        # Parse condition
        self.consume(TokenType.LPAREN, "Expected '(' after 'if'")
        condition = self.parse_expression()
        self.consume(TokenType.RPAREN, "Expected ')' after if condition")
        
        # Parse body block
        body_block = self.parse_block()
        
        # Parse optional else block
        else_block = None
        if self.match(TokenType.ELSE):
            self.advance()  # consume 'else'
            else_block = self.parse_block()
        
        return IfNode(condition, body_block, else_block)
    
    def parse_print_statement(self) -> 'PrintNode':
        """
        Parse a print statement: print(<expression>);
        """
        self.consume(TokenType.PRINT)
        self.consume(TokenType.LPAREN, "Expected '(' after 'print'")
        
        # Parse the expression to print
        expression = self.parse_expression()
        
        self.consume(TokenType.RPAREN, "Expected ')' after expression")
        self.consume(TokenType.SEMICOLON, "Expected ';' after print statement")
        
        return PrintNode(expression)
    
    def parse_function_declaration(self) -> FunctionDeclNode:
        """
        Parse a function declaration: fun <name>(<params>) { <body> }
        """
        self.consume(TokenType.FUN)
        
        # Function name
        name_token = self.consume(TokenType.IDENTIFIER, "Expected function name")
        name = name_token.value
        
        # Parameters
        self.consume(TokenType.LPAREN, "Expected '(' after function name")
        parameters = []
        
        if not self.match(TokenType.RPAREN):
            # Parse parameter list
            while True:
                param_name = self.consume(TokenType.IDENTIFIER, "Expected parameter name").value
                self.consume(TokenType.COLON, "Expected ':' after parameter name")
                
                if self.match(TokenType.INT_TYPE, TokenType.BOOL_TYPE):
                    if self.current_token is not None:
                        param_type = self.current_token.value
                        self.advance()
                    else:
                        self.error("Expected parameter type, but got end of input")
                else:
                    self.error("Expected parameter type")
                    param_type = ""  # Won't be reached, but helps type checker
                
                parameters.append((param_name, param_type))
                
                if self.match(TokenType.RPAREN):
                    break
                
                self.consume(TokenType.COMMA, "Expected ',' between parameters")
        
        self.consume(TokenType.RPAREN, "Expected ')' after parameters")
        
        # Function body
        body = self.parse_block()
        
        return FunctionDeclNode(name, parameters, body)
    
    def parse_return_statement(self) -> ReturnNode:
        """
        Parse a return statement: return <expression>;
        """
        self.consume(TokenType.RETURN)
        
        expression = None
        if not self.match(TokenType.SEMICOLON):
            expression = self.parse_expression()
        
        self.consume(TokenType.SEMICOLON, "Expected ';' after return statement")
        
        return ReturnNode(expression)
    
    def parse_block(self) -> BlockNode:
        """
        Parse a block of statements: { <statements> }
        """
        self.consume(TokenType.LBRACE, "Expected '{'")
        
        statements = []
        while not self.match(TokenType.RBRACE) and self.current_token:
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)
        
        self.consume(TokenType.RBRACE, "Expected '}'")
        
        return BlockNode(statements)
    
    def parse_expression(self) -> ExpressionNode:
        """
        Parse an expression using operator precedence.
        """
        return self.parse_binary_expression(0)
    
    def parse_binary_expression(self, min_precedence: int) -> ExpressionNode:
        """
        Parse binary expressions with operator precedence using Pratt parsing.
        
        Args:
            min_precedence: Minimum precedence level to parse
            
        Returns:
            ExpressionNode representing the parsed expression
        """
        # Parse left side (primary expression)
        left = self.parse_primary_expression()
        
        # Handle binary operators
        while (self.current_token and 
               self.current_token.value in self.PRECEDENCE and
               self.PRECEDENCE[self.current_token.value] >= min_precedence):
            
            operator = self.current_token.value
            precedence = self.PRECEDENCE[operator]
            self.advance()  # consume operator
            
            # Parse right side with higher precedence
            right = self.parse_binary_expression(precedence + 1)
            
            # Create binary operation node
            left = BinaryOpNode(left, operator, right)
        
        return left
    
    def parse_primary_expression(self) -> ExpressionNode:
        """
        Parse a primary expression (numbers, identifiers, parenthesized expressions).
        """
        if not self.current_token:
            self.error("Unexpected end of input in expression")
        
        # Integer literal
        if self.match(TokenType.INTEGER):
            value = int(self.current_token.value)
            self.advance()
            return NumberNode(value)
        
        # Boolean literals
        elif self.match(TokenType.TRUE):
            self.advance()
            return BooleanNode(True)
        
        elif self.match(TokenType.FALSE):
            self.advance()
            return BooleanNode(False)
        
        # Variable reference or function call
        elif self.match(TokenType.IDENTIFIER):
            name = self.current_token.value
            self.advance()
            
            # Check if it's a function call
            if self.match(TokenType.LPAREN):
                self.advance()  # consume '('
                
                arguments = []
                if not self.match(TokenType.RPAREN):
                    while True:
                        arg = self.parse_expression()
                        arguments.append(arg)
                        
                        if self.match(TokenType.RPAREN):
                            break
                        
                        self.consume(TokenType.COMMA, "Expected ',' between function arguments")
                
                self.consume(TokenType.RPAREN, "Expected ')' after function arguments")
                return FunctionCallNode(name, arguments)
            
            else:
                # Variable reference
                return VariableNode(name)
        
        # Parenthesized expression
        elif self.match(TokenType.LPAREN):
            self.advance()  # consume '('
            expr = self.parse_expression()
            self.consume(TokenType.RPAREN, "Expected ')' after expression")
            return expr
        
        # Unary operators
        elif self.match(TokenType.MINUS):
            operator = self.current_token.value
            self.advance()
            operand = self.parse_primary_expression()
            return UnaryOpNode(operator, operand)
        
        else:
            self.error(f"Unexpected token in expression: {self.current_token.value}")


# Example usage and testing
if __name__ == "__main__":
    # Test the parser with sample code
    sample_code = """
    let x: int = 10 + 5 * 2;
    let y: bool = true;
    if (x > 15) {
        y = false;
        x = x - 1;
    } else {
        x = x + 1;
    }
    """
    
    # Tokenize
    lexer = Lexer(sample_code)
    tokens = lexer.tokenize()
    
    print("Tokens:")
    for token in tokens:
        print(f"  {token}")
    
    print("\nParsing...")
    
    # Parse
    parser = Parser(tokens)
    ast = parser.parse()
    
    print("\nAST Structure:")
    printer = ASTPrinter()
    ast.accept(printer)
    
    print(f"\nProgram representation:\n{ast}")
