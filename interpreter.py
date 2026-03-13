# interpreter.py
from parser import ASTNode

class Interpreter:
    def __init__(self):
        self.env = {}          # variable environment
        self.return_val = None
        self.functions = {}    # function name -> AST node

    def interpret(self, node: ASTNode):
        if node.node_type != "Program":
            raise ValueError("Root must be Program")

        # Register functions
        for func_node in node.children:
            if func_node.node_type in ("FunctionDecl", "Function"):
                self.functions[func_node.value] = func_node

        # Run main()
        if "main" not in self.functions:
            raise RuntimeError("main function not found")
        return self._call_function("main")

    def _call_function(self, name):
        if name not in self.functions:
            raise RuntimeError(f"Function '{name}' not defined")
        func_node = self.functions[name]
        block = func_node.children[0]  # assume first child is the block
        # New local scope
        old_env = self.env.copy()
        self.return_val = None
        self.env = {}

        result = self._eval_block(block)
        # Restore outer scope
        self.env = old_env
        return result

    def _eval_block(self, block: ASTNode):
        for stmt in block.children:
            self._eval_node(stmt)
            if self.return_val is not None:
                return self.return_val
        return 0  # default return if none

    def _eval_node(self, node: ASTNode):
        nt = node.node_type
        if nt == "Declaration":
            typ, name = node.value.split()
            self.env[name] = 0
            if node.children:
                self.env[name] = self._eval_node(node.children[0])
        elif nt == "Assignment":
            val = self._eval_node(node.children[0])
            self.env[node.value] = val
        elif nt == "BinaryOp":
            left = self._eval_node(node.children[0])
            right = self._eval_node(node.children[1])
            return self._apply_op(left, right, node.value)
        elif nt == "Literal":
            return int(node.value)
        elif nt == "Identifier":
            return self.env.get(node.value, 0)
        elif nt == "Return":
            self.return_val = self._eval_node(node.children[0]) if node.children else 0
        elif nt in ("FuncCall", "Call"):  # function call
            return self._call_function(node.value)
        elif nt == "If":
            cond = self._eval_node(node.children[0])
            if cond:
                return self._eval_block(node.children[1])
        elif nt == "IfElse":
            cond = self._eval_node(node.children[0])
            if cond:
                return self._eval_block(node.children[1])
            else:
                return self._eval_block(node.children[2])
        elif nt == "While":
            while self._eval_node(node.children[0]):
                val = self._eval_block(node.children[1])
                if self.return_val is not None:
                    return val
        else:
            raise NotImplementedError(f"Unhandled node type: {nt}")

    def _apply_op(self, l, r, op):
        if op == "+":  return l + r
        if op == "-":  return l - r
        if op == "*":  return l * r
        if op == "/":  return l // r  # integer div
        if op == "%":  return l % r    # modulus
        if op == "==": return int(l == r)
        if op == "!=": return int(l != r)
        if op == "<":  return int(l < r)
        if op == ">":  return int(l > r)
        if op == "<=": return int(l <= r)
        if op == ">=": return int(l >= r)
        raise ValueError(f"Unknown operator: {op}")
