"""
Lexer (Tokenizer) for MyLang Programming Language
Converts source code into a stream of tokens for parsing.
"""

import re
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional


class TokenType(Enum):
    """Enumeration of all token types in MyLang"""
    # Keywords
    LET = "LET"
    IF = "IF"
    ELSE = "ELSE"
    FUN = "FUN"
    RETURN = "RETURN"
    TRUE = "TRUE"
    FALSE = "FALSE"
    PRINT = "PRINT"
    
    # Data Types
    INT_TYPE = "INT_TYPE"
    BOOL_TYPE = "BOOL_TYPE"
    
    # Operators
    PLUS = "PLUS"           # +
    MINUS = "MINUS"         # -
    MULTIPLY = "MULTIPLY"   # *
    DIVIDE = "DIVIDE"       # /
    MODULUS = "MODULUS"     # %
    ASSIGN = "ASSIGN"       # =
    EQUALS = "EQUALS"       # ==
    NOT_EQUALS = "NOT_EQUALS"  # !=
    LESS_THAN = "LESS_THAN"    # <
    GREATER_THAN = "GREATER_THAN"  # >
    LESS_EQUAL = "LESS_EQUAL"      # <=
    GREATER_EQUAL = "GREATER_EQUAL"  # >=
    
    # Logical operators
    AND = "AND"                    # &&
    OR = "OR"                      # ||
    NOT = "NOT"                    # !
    
    # Punctuation
    LPAREN = "LPAREN"       # (
    RPAREN = "RPAREN"       # )
    LBRACE = "LBRACE"       # {
    RBRACE = "RBRACE"       # }
    SEMICOLON = "SEMICOLON" # ;
    COLON = "COLON"         # :
    COMMA = "COMMA"         # ,
    
    # Literals and Identifiers
    IDENTIFIER = "IDENTIFIER"
    INTEGER = "INTEGER"
    
    # Special
    EOF = "EOF"
    NEWLINE = "NEWLINE"


@dataclass
class Token:
    """Represents a single token with its type and value"""
    type: TokenType
    value: str
    line: int = 1
    column: int = 1
    
    def __repr__(self):
        return f"Token({self.type.value}, '{self.value}', {self.line}:{self.column})"


class LexerError(Exception):
    """Exception raised when the lexer encounters an invalid character or sequence"""
    pass


class Lexer:
    """
    Lexer for MyLang programming language.
    Converts source code into a stream of tokens.
    """
    
    # Keywords mapping
    KEYWORDS = {
        'let': TokenType.LET,
        'if': TokenType.IF,
        'else': TokenType.ELSE,
        'fun': TokenType.FUN,
        'return': TokenType.RETURN,
        'true': TokenType.TRUE,
        'false': TokenType.FALSE,
        'int': TokenType.INT_TYPE,
        'bool': TokenType.BOOL_TYPE,
        'print': TokenType.PRINT,
    }
    
    # Single character tokens
    SINGLE_CHAR_TOKENS = {
        '+': TokenType.PLUS,
        '-': TokenType.MINUS,
        '*': TokenType.MULTIPLY,
        '/': TokenType.DIVIDE,
        '%': TokenType.MODULUS,
        '(': TokenType.LPAREN,
        ')': TokenType.RPAREN,
        '{': TokenType.LBRACE,
        '}': TokenType.RBRACE,
        ';': TokenType.SEMICOLON,
        ':': TokenType.COLON,
        ',': TokenType.COMMA,
    }
    
    def __init__(self, source_code: str):
        """
        Initialize the lexer with source code.
        
        Args:
            source_code: The source code to tokenize
        """
        self.source_code = source_code
        self.position = 0
        self.current_char = self.source_code[0] if source_code else None
        self.line = 1
        self.column = 1
    
    def error(self, message: str):
        """Raise a lexer error with position information"""
        raise LexerError(f"Lexer error at line {self.line}, column {self.column}: {message}")
    
    def advance(self):
        """Move to the next character in the source code"""
        if self.current_char == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
            
        self.position += 1
        if self.position >= len(self.source_code):
            self.current_char = None
        else:
            self.current_char = self.source_code[self.position]
    
    def peek(self, offset: int = 1) -> Optional[str]:
        """Look ahead at the character at current position + offset"""
        peek_pos = self.position + offset
        if peek_pos >= len(self.source_code):
            return None
        return self.source_code[peek_pos]
    
    def skip_whitespace(self):
        """Skip whitespace characters except newlines"""
        while self.current_char is not None and self.current_char in ' \t\r':
            self.advance()
    
    def skip_comment(self):
        """Skip single-line comments starting with //"""
        if self.current_char == '/' and self.peek() == '/':
            while self.current_char is not None and self.current_char != '\n':
                self.advance()
    
    def read_number(self) -> Token:
        """Read an integer literal"""
        start_line, start_column = self.line, self.column
        number_str = ''
        
        while self.current_char is not None and self.current_char.isdigit():
            number_str += self.current_char
            self.advance()
        
        return Token(TokenType.INTEGER, number_str, start_line, start_column)
    
    def read_identifier(self) -> Token:
        """Read an identifier or keyword"""
        start_line, start_column = self.line, self.column
        identifier = ''
        
        # Identifiers can start with letter or underscore, followed by letters, digits, or underscores
        while (self.current_char is not None and 
               (self.current_char.isalnum() or self.current_char == '_')):
            identifier += self.current_char
            self.advance()
        
        # Check if it's a keyword
        token_type = self.KEYWORDS.get(identifier, TokenType.IDENTIFIER)
        return Token(token_type, identifier, start_line, start_column)
    
    def read_two_char_operator(self) -> Optional[Token]:
        """Read two-character operators like == or !="""
        start_line, start_column = self.line, self.column
        
        if self.current_char == '=' and self.peek() == '=':
            self.advance()  # consume first =
            self.advance()  # consume second =
            return Token(TokenType.EQUALS, '==', start_line, start_column)
        
        if self.current_char == '!' and self.peek() == '=':
            self.advance()  # consume !
            self.advance()  # consume =
            return Token(TokenType.NOT_EQUALS, '!=', start_line, start_column)
        
        if self.current_char == '<' and self.peek() == '=':
            self.advance()  # consume <
            self.advance()  # consume =
            return Token(TokenType.LESS_EQUAL, '<=', start_line, start_column)
        elif self.current_char == '<':
            self.advance()
            return Token(TokenType.LESS_THAN, '<', start_line, start_column)
            
        if self.current_char == '>' and self.peek() == '=':
            self.advance()  # consume >
            self.advance()  # consume =
            return Token(TokenType.GREATER_EQUAL, '>=', start_line, start_column)
        elif self.current_char == '>':
            self.advance()
            return Token(TokenType.GREATER_THAN, '>', start_line, start_column)
        
        if self.current_char == '&' and self.peek() == '&':
            self.advance()  # consume first &
            self.advance()  # consume second &
            return Token(TokenType.AND, '&&', start_line, start_column)
        
        if self.current_char == '|' and self.peek() == '|':
            self.advance()  # consume first |
            self.advance()  # consume second |
            return Token(TokenType.OR, '||', start_line, start_column)
        
        if self.current_char == '!':
            self.advance()
            return Token(TokenType.NOT, '!', start_line, start_column)
        
        return None
    
    def get_next_token(self) -> Token:
        """Get the next token from the source code"""
        while self.current_char is not None:
            start_line, start_column = self.line, self.column
            
            # Skip whitespace
            if self.current_char in ' \t\r':
                self.skip_whitespace()
                continue
            
            # Handle newlines
            if self.current_char == '\n':
                self.advance()
                return Token(TokenType.NEWLINE, '\n', start_line, start_column)
            
            # Skip comments
            if self.current_char == '/' and self.peek() == '/':
                self.skip_comment()
                continue
            
            # Read numbers
            if self.current_char.isdigit():
                return self.read_number()
            
            # Read identifiers and keywords
            if self.current_char.isalpha() or self.current_char == '_':
                return self.read_identifier()
            
            # Handle two-character operators first
            two_char_token = self.read_two_char_operator()
            if two_char_token:
                return two_char_token
            
            # Handle assignment operator
            if self.current_char == '=':
                self.advance()
                return Token(TokenType.ASSIGN, '=', start_line, start_column)
            
            # Handle single character tokens
            if self.current_char in self.SINGLE_CHAR_TOKENS:
                char = self.current_char
                token_type = self.SINGLE_CHAR_TOKENS[char]
                self.advance()
                return Token(token_type, char, start_line, start_column)
            
            # Unknown character
            self.error(f"Unknown character: '{self.current_char}'")
        
        # End of file
        return Token(TokenType.EOF, '', self.line, self.column)
    
    def tokenize(self) -> List[Token]:
        """Tokenize the entire source code and return a list of tokens"""
        tokens = []
        
        while True:
            token = self.get_next_token()
            # Skip newline tokens for simplicity (can be added back if needed)
            if token.type != TokenType.NEWLINE:
                tokens.append(token)
            if token.type == TokenType.EOF:
                break
        
        return tokens


# Example usage and testing
if __name__ == "__main__":
    # Test the lexer with sample code
    sample_code = """
    let x: int = 10;
    let y: bool = true;
    if (x > 5) {
        y = false;
    } else {
        x = x + 1;
    }
    """
    
    lexer = Lexer(sample_code)
    tokens = lexer.tokenize()
    
    print("Tokens generated:")
    for token in tokens:
        print(f"  {token}")
