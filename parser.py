
from anytree import NodeMixin

class ASTNode(NodeMixin):
    def __init__(self, node_type, value=None, children=None, parent=None):
        self.node_type = node_type
        self.value = value
        self.name = f"{node_type}: {value}" if value is not None else node_type
        self.parent = parent
        self.children = []
        if children:
            for child in children:
                child.parent = self

    def __repr__(self, level=0):
        indent = '  ' * level
        result = f"{indent}{self.node_type}: {self.value}\n"
        for child in self.children:
            result += child.__repr__(level + 1)
        return result

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current_token(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def eat(self, expected_type=None, expected_value=None):
        token = self.current_token()
        if not token:
            raise SyntaxError("Unexpected end of input")
        if expected_type and token.type != expected_type:
            raise SyntaxError(f"Expected token type {expected_type}, got {token.type}")
        if expected_value and token.value != expected_value:
            raise SyntaxError(f"Expected token value {expected_value}, got {token.value}")
        self.pos += 1
        return token

    def parse(self):
        return self.parse_program()

    def parse_program(self):
        nodes = []
        while self.current_token():
            nodes.append(self.parse_function())
        return ASTNode("Program", children=nodes)

    def parse_function(self):
        return_type = self.eat("KEYWORD").value
        name = self.eat("IDENTIFIER").value
        self.eat("DELIMITER", "(")
        self.eat("DELIMITER", ")")
        self.eat("DELIMITER", "{")
        body = self.parse_block()
        self.eat("DELIMITER", "}")
        return ASTNode("Function", name, [body])

    def parse_block(self):
        children = []
        while self.current_token() and self.current_token().value != "}":
            tok = self.current_token()
            if tok.type == "KEYWORD" and tok.value in ("int", "float", "char", "void"):
                children.append(self.parse_declaration())
            elif tok.type == "KEYWORD" and tok.value == "return":
                children.append(self.parse_return())
            elif tok.type == "KEYWORD" and tok.value == "if":
                children.append(self.parse_if())
            elif tok.type == "KEYWORD" and tok.value == "while":
                children.append(self.parse_while())
            elif tok.type == "KEYWORD" and tok.value == "switch":
                children.append(self.parse_switch())
            elif tok.type == "IDENTIFIER":
                children.append(self.parse_expression_statement())
            else:
                # skip unknown or delimiters
                self.eat()
        return ASTNode("Block", children=children)

    def parse_declaration(self):
        # Handle optional initializer
        type_tok = self.eat("KEYWORD")
        id_tok = self.eat("IDENTIFIER")
        init_node = None
        if self.current_token() and self.current_token().value == "=":
            self.eat("OPERATOR", "=")
            init_node = self.parse_expression()
        self.eat("DELIMITER", ";")
        if init_node:
            return ASTNode("Declaration", f"{type_tok.value} {id_tok.value}", [init_node])
        return ASTNode("Declaration", f"{type_tok.value} {id_tok.value}")

    def parse_return(self):
        self.eat("KEYWORD", "return")
        expr = self.parse_expression()
        self.eat("DELIMITER", ";")
        return ASTNode("Return", children=[expr])

    def parse_if(self):
        self.eat("KEYWORD", "if")
        self.eat("DELIMITER", "(")
        cond = self.parse_expression()
        self.eat("DELIMITER", ")")
        self.eat("DELIMITER", "{")
        then_block = self.parse_block()
        self.eat("DELIMITER", "}")
        else_block = None
        if self.current_token() and self.current_token().value == "else":
            self.eat("KEYWORD", "else")
            self.eat("DELIMITER", "{")
            else_block = self.parse_block()
            self.eat("DELIMITER", "}")
        node_type = "IfElse" if else_block else "If"
        children = [cond, then_block] + ([else_block] if else_block else [])
        return ASTNode(node_type, children=children)

    def parse_while(self):
        self.eat("KEYWORD", "while")
        self.eat("DELIMITER", "(")
        cond = self.parse_expression()
        self.eat("DELIMITER", ")")
        self.eat("DELIMITER", "{")
        body = self.parse_block()
        self.eat("DELIMITER", "}")
        return ASTNode("While", children=[cond, body])

    def parse_comparison(self):
        node = self.parse_term()
        while self.current_token() and self.current_token().type == "OPERATOR" and self.current_token().value in (
        ">", "<", ">=", "<=", "==", "!="):
            op = self.eat("OPERATOR").value
            right = self.parse_term()
            node = ASTNode("BinaryOp", op, [node, right])
        return node

    def parse_switch(self):
        self.eat("KEYWORD", "switch")
        self.eat("DELIMITER", "(")
        expr = self.parse_expression()
        self.eat("DELIMITER", ")")
        self.eat("DELIMITER", "{")
        cases = []
        while self.current_token() and self.current_token().value != "}":
            cases.append(self.parse_case())
        self.eat("DELIMITER", "}")
        return ASTNode("Switch", children=[expr] + cases)

    def parse_case(self):
        tok = self.eat()
        if tok.value == "case":
            val = self.eat("NUMBER").value
            self.eat("DELIMITER", ":")
            block = self.parse_block()
            return ASTNode("Case", val, [block])
        if tok.value == "default":
            self.eat("DELIMITER", ":")
            block = self.parse_block()
            return ASTNode("Case", "default", [block])
        raise SyntaxError("Expected case or default")

    # Expression parsing with precedence
    def parse_primary(self):
        tok = self.current_token()
        if not tok:
            raise SyntaxError("Unexpected end in primary")
        if tok.type == "NUMBER":
            self.eat("NUMBER")
            return ASTNode("Literal", tok.value)
        if tok.type == "IDENTIFIER":
            id_val = self.eat("IDENTIFIER").value
            if self.current_token() and self.current_token().value == "(":
                self.eat("DELIMITER", "(")
                self.eat("DELIMITER", ")")
                return ASTNode("FuncCall", id_val)
            return ASTNode("Identifier", id_val)
        raise SyntaxError(f"Unexpected token in primary: {tok}")

    def parse_term(self):
        node = self.parse_primary()
        while self.current_token() and self.current_token().type == "OPERATOR" and self.current_token().value in ("*", "/", "%"):
            op = self.eat("OPERATOR").value
            right = self.parse_primary()
            node = ASTNode("BinaryOp", op, [node, right])
        return node

    def parse_expression(self):
        left = self.parse_comparison()  # <--- use the new one here!

        if self.current_token() and self.current_token().type == "OPERATOR" and self.current_token().value == "=":
            self.eat("OPERATOR", "=")
            right = self.parse_expression()
            if left.node_type != "Identifier":
                raise SyntaxError("Left side of assignment must be a variable")
            return ASTNode("Assignment", left.value, [right])

        node = left
        while self.current_token() and self.current_token().type == "OPERATOR" and self.current_token().value in (
        "+", "-"):
            op = self.eat("OPERATOR").value
            right = self.parse_term()
            node = ASTNode("BinaryOp", op, [node, right])
        return node

        # Otherwise parse + and - like: x + 3
        node = left
        while self.current_token() and self.current_token().type == "OPERATOR" and self.current_token().value in (
        "+", "-"):
            op = self.eat("OPERATOR").value
            right = self.parse_term()
            node = ASTNode("BinaryOp", op, [node, right])
        return node

    def parse_expression_statement(self):
        expr = self.parse_expression()
        self.eat("DELIMITER", ";")
        return expr

