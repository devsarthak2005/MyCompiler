"""
Abstract Syntax Tree (AST) Node Definitions for MyLang
Defines the structure of the parse tree representing MyLang programs.
"""

from abc import ABC, abstractmethod
from typing import List, Any, Optional
from dataclasses import dataclass


class ASTNode(ABC):
    """Base class for all AST nodes"""
    
    @abstractmethod
    def accept(self, visitor):
        """Accept method for visitor pattern implementation"""
        pass
    
    def __repr__(self):
        return f"{self.__class__.__name__}({self.__dict__})"


class ExpressionNode(ASTNode):
    """Base class for all expression nodes"""
    pass


class StatementNode(ASTNode):
    """Base class for all statement nodes"""
    pass


@dataclass
class NumberNode(ExpressionNode):
    """
    AST node representing a numeric literal.
    
    Attributes:
        value: The integer value of the number
    """
    value: int
    
    def accept(self, visitor):
        return visitor.visit_number_node(self)
    
    def __str__(self):
        return str(self.value)


@dataclass
class BooleanNode(ExpressionNode):
    """
    AST node representing a boolean literal (true/false).
    
    Attributes:
        value: The boolean value
    """
    value: bool
    
    def accept(self, visitor):
        return visitor.visit_boolean_node(self)
    
    def __str__(self):
        return str(self.value).lower()


@dataclass
class VariableNode(ExpressionNode):
    """
    AST node representing a variable reference.
    
    Attributes:
        name: The name of the variable
    """
    name: str
    
    def accept(self, visitor):
        return visitor.visit_variable_node(self)
    
    def __str__(self):
        return self.name


@dataclass
class BinaryOpNode(ExpressionNode):
    """
    AST node representing a binary operation (e.g., +, -, *, /, ==, !=, <, >).
    
    Attributes:
        left_node: The left operand expression
        operator: The operator token (as string)
        right_node: The right operand expression
    """
    left_node: ExpressionNode
    operator: str
    right_node: ExpressionNode
    
    def accept(self, visitor):
        return visitor.visit_binary_op_node(self)
    
    def __str__(self):
        return f"({self.left_node} {self.operator} {self.right_node})"


@dataclass
class UnaryOpNode(ExpressionNode):
    """
    AST node representing a unary operation (e.g., -x, !x).
    
    Attributes:
        operator: The unary operator
        operand: The operand expression
    """
    operator: str
    operand: ExpressionNode
    
    def accept(self, visitor):
        return visitor.visit_unary_op_node(self)
    
    def __str__(self):
        return f"({self.operator}{self.operand})"


@dataclass
class VarDeclareNode(StatementNode):
    """
    AST node representing a variable declaration.
    Syntax: let <name>: <type> = <expression>;
    
    Attributes:
        name: The variable name
        var_type: The declared type ('int' or 'bool')
        value_node: The initialization expression
    """
    name: str
    var_type: str
    value_node: ExpressionNode
    
    def accept(self, visitor):
        return visitor.visit_var_declare_node(self)
    
    def __str__(self):
        return f"let {self.name}: {self.var_type} = {self.value_node};"


@dataclass
class AssignNode(StatementNode):
    """
    AST node representing a variable assignment.
    Syntax: <name> = <expression>;
    
    Attributes:
        name: The variable name being assigned to
        value_node: The expression to assign
    """
    name: str
    value_node: ExpressionNode
    
    def accept(self, visitor):
        return visitor.visit_assign_node(self)
    
    def __str__(self):
        return f"{self.name} = {self.value_node};"


@dataclass
class BlockNode(StatementNode):
    """
    AST node representing a block of statements enclosed in braces.
    
    Attributes:
        statements: List of statement nodes in the block
    """
    statements: List[StatementNode]
    
    def accept(self, visitor):
        return visitor.visit_block_node(self)
    
    def __str__(self):
        statements_str = '\n'.join(f"  {stmt}" for stmt in self.statements)
        return f"{{\n{statements_str}\n}}"


@dataclass
class IfNode(StatementNode):
    """
    AST node representing an if-else statement.
    Syntax: if (<condition>) { <body_block> } else { <else_block> }
    
    Attributes:
        condition_node: The boolean condition expression
        body_block: The statement block to execute if condition is true
        else_block: The statement block to execute if condition is false (optional)
    """
    condition_node: ExpressionNode
    body_block: BlockNode
    else_block: Optional[BlockNode] = None
    
    def accept(self, visitor):
        return visitor.visit_if_node(self)
    
    def __str__(self):
        result = f"if ({self.condition_node}) {self.body_block}"
        if self.else_block:
            result += f" else {self.else_block}"
        return result


@dataclass
class FunctionDeclNode(StatementNode):
    """
    AST node representing a function declaration.
    Syntax: fun <name>(<parameters>) { <body> }
    
    Attributes:
        name: The function name
        parameters: List of parameter (name, type) tuples
        body: The function body block
        return_type: The return type (optional, defaults to 'void')
    """
    name: str
    parameters: List[tuple[str, str]]  # (name, type) pairs
    body: BlockNode
    return_type: str = 'void'
    
    def accept(self, visitor):
        return visitor.visit_function_decl_node(self)
    
    def __str__(self):
        params = ', '.join(f"{name}: {typ}" for name, typ in self.parameters)
        return f"fun {self.name}({params}) {self.body}"


@dataclass
class PrintNode(StatementNode):
    """
    AST node representing a print statement.
    Syntax: print(<expression>);
    
    Attributes:
        expression: The expression to print
    """
    expression: ExpressionNode
    
    def accept(self, visitor):
        return visitor.visit_print_node(self)
    
    def __str__(self):
        return f"print({self.expression})"


@dataclass
class ReturnNode(StatementNode):
    """
    AST node representing a return statement.
    Syntax: return <expression>;
    
    Attributes:
        expression: The expression to return (optional)
    """
    expression: Optional[ExpressionNode] = None
    
    def accept(self, visitor):
        return visitor.visit_return_node(self)
    
    def __str__(self):
        if self.expression:
            return f"return {self.expression};"
        return "return;"


@dataclass
class FunctionCallNode(ExpressionNode):
    """
    AST node representing a function call.
    Syntax: <function_name>(<arguments>)
    
    Attributes:
        name: The function name
        arguments: List of argument expressions
    """
    name: str
    arguments: List[ExpressionNode]
    
    def accept(self, visitor):
        return visitor.visit_function_call_node(self)
    
    def __str__(self):
        args = ', '.join(str(arg) for arg in self.arguments)
        return f"{self.name}({args})"


@dataclass
class ProgramNode(ASTNode):
    """
    AST node representing the entire program (root node).
    
    Attributes:
        statements: List of top-level statements
    """
    statements: List[StatementNode]
    
    def accept(self, visitor):
        return visitor.visit_program_node(self)
    
    def __str__(self):
        return '\n'.join(str(stmt) for stmt in self.statements)


# Visitor interface for traversing the AST
class ASTVisitor(ABC):
    """Abstract base class for implementing the visitor pattern on AST nodes"""
    
    @abstractmethod
    def visit_number_node(self, node: NumberNode):
        pass
    
    @abstractmethod
    def visit_boolean_node(self, node: BooleanNode):
        pass
    
    @abstractmethod
    def visit_variable_node(self, node: VariableNode):
        pass
    
    @abstractmethod
    def visit_binary_op_node(self, node: BinaryOpNode):
        pass
    
    @abstractmethod
    def visit_unary_op_node(self, node: UnaryOpNode):
        pass
    
    @abstractmethod
    def visit_var_declare_node(self, node: VarDeclareNode):
        pass
    
    @abstractmethod
    def visit_assign_node(self, node: AssignNode):
        pass
    
    @abstractmethod
    def visit_block_node(self, node: BlockNode):
        pass
    
    @abstractmethod
    def visit_if_node(self, node: IfNode):
        pass
    
    @abstractmethod
    def visit_function_decl_node(self, node: FunctionDeclNode):
        pass
    
    @abstractmethod
    def visit_return_node(self, node: ReturnNode):
        pass
    
    @abstractmethod
    def visit_function_call_node(self, node: FunctionCallNode):
        pass
    
    @abstractmethod
    def visit_program_node(self, node: ProgramNode):
        pass


# Example AST printer for debugging
class ASTPrinter(ASTVisitor):
    """Visitor that prints the AST structure for debugging purposes"""
    
    def __init__(self):
        self.indent_level = 0
    
    def indent(self):
        return "  " * self.indent_level
    
    def visit_number_node(self, node: NumberNode):
        print(f"{self.indent()}Number: {node.value}")
    
    def visit_boolean_node(self, node: BooleanNode):
        print(f"{self.indent()}Boolean: {node.value}")
    
    def visit_variable_node(self, node: VariableNode):
        print(f"{self.indent()}Variable: {node.name}")
    
    def visit_binary_op_node(self, node: BinaryOpNode):
        print(f"{self.indent()}BinaryOp: {node.operator}")
        self.indent_level += 1
        node.left_node.accept(self)
        node.right_node.accept(self)
        self.indent_level -= 1
    
    def visit_unary_op_node(self, node: UnaryOpNode):
        print(f"{self.indent()}UnaryOp: {node.operator}")
        self.indent_level += 1
        node.operand.accept(self)
        self.indent_level -= 1
    
    def visit_var_declare_node(self, node: VarDeclareNode):
        print(f"{self.indent()}VarDeclare: {node.name}: {node.var_type}")
        self.indent_level += 1
        node.value_node.accept(self)
        self.indent_level -= 1
    
    def visit_assign_node(self, node: AssignNode):
        print(f"{self.indent()}Assign: {node.name}")
        self.indent_level += 1
        node.value_node.accept(self)
        self.indent_level -= 1
    
    def visit_block_node(self, node: BlockNode):
        print(f"{self.indent()}Block:")
        self.indent_level += 1
        for stmt in node.statements:
            stmt.accept(self)
        self.indent_level -= 1
    
    def visit_if_node(self, node: IfNode):
        print(f"{self.indent()}If:")
        self.indent_level += 1
        print(f"{self.indent()}Condition:")
        self.indent_level += 1
        node.condition_node.accept(self)
        self.indent_level -= 1
        print(f"{self.indent()}Body:")
        node.body_block.accept(self)
        if node.else_block:
            print(f"{self.indent()}Else:")
            node.else_block.accept(self)
        self.indent_level -= 1
    
    def visit_function_decl_node(self, node: FunctionDeclNode):
        params = ', '.join(f"{name}: {typ}" for name, typ in node.parameters)
        print(f"{self.indent()}FunctionDecl: {node.name}({params}) -> {node.return_type}")
        self.indent_level += 1
        node.body.accept(self)
        self.indent_level -= 1
    
    def visit_return_node(self, node: ReturnNode):
        print(f"{self.indent()}Return:")
        if node.expression:
            self.indent_level += 1
            node.expression.accept(self)
            self.indent_level -= 1
    
    def visit_function_call_node(self, node: FunctionCallNode):
        print(f"{self.indent()}FunctionCall: {node.name}")
        self.indent_level += 1
        for arg in node.arguments:
            arg.accept(self)
        self.indent_level -= 1
    
    def visit_program_node(self, node: ProgramNode):
        print("Program:")
        self.indent_level += 1
        for stmt in node.statements:
            stmt.accept(self)
        self.indent_level -= 1


# Example usage
if __name__ == "__main__":
    # Create a sample AST for: let x: int = 5 + 3;
    sample_ast = ProgramNode([
        VarDeclareNode(
            name="x",
            var_type="int", 
            value_node=BinaryOpNode(
                left_node=NumberNode(5),
                operator="+",
                right_node=NumberNode(3)
            )
        )
    ])
    
    # Print the AST
    printer = ASTPrinter()
    sample_ast.accept(printer)
