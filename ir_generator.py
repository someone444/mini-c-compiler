class IRGenerator:
    def __init__(self):
        self.ir = []
        self.temp_count = 0
        self.label_count = 0

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def generate(self, node, indent=0):
        pad = '  ' * indent
        method = getattr(self, f'gen_{node.node_type.lower()}', self.gen_default)
        return method(node, indent)

    def gen_program(self, node, indent):
        for child in node.children:
            self.generate(child, indent)

    def gen_function(self, node, indent):
        pad = '  ' * indent
        self.ir.append(f"{pad}.func {node.value}")
        for child in node.children:
            self.generate(child, indent + 1)
        self.ir.append(f"{pad}.endfunc")

    def gen_block(self, node, indent):
        for child in node.children:
            self.generate(child, indent)

    def gen_declaration(self, node, indent):
        pad = '  ' * indent
        typ, name = node.value.split()
        self.ir.append(f"{pad}.decl {typ} {name}")
        if node.children:
            rhs = self.generate(node.children[0], indent + 1)
            self.ir.append(f"{pad}{name} = {rhs}")

    def gen_assignment(self, node, indent):
        pad = '  ' * indent
        self.ir.append(f"{pad}.decl {node.value}")
        var = node.value
        expr = node.children[0]
        rhs = self.generate(expr, indent + 1)
        self.ir.append(f"{pad}{var} = {rhs}")

    def gen_binaryop(self, node, indent):
        pad = '  ' * indent
        left = self.generate(node.children[0], indent + 1)
        right = self.generate(node.children[1], indent + 1)
        temp = self.new_temp()
        self.ir.append(f"{pad}{temp} = {left} {node.value} {right}")
        return temp

    def gen_literal(self, node, indent):
        return str(node.value)

    def gen_identifier(self, node, indent):
        return node.value

    def gen_return(self, node, indent):
        pad = '  ' * indent
        if node.children:
            val = self.generate(node.children[0], indent + 1)
        else:
            val = node.value
        self.ir.append(f"{pad}.return {val}")

    def gen_if(self, node, indent):
        pad = '  ' * indent
        cond = self.generate(node.children[0], indent + 1)
        endif = self.new_label()
        self.ir.append(f"{pad}ifFalse {cond} goto {endif}")
        self.generate(node.children[1], indent + 1)
        self.ir.append(f"{pad}{endif}:")

    def gen_ifelse(self, node, indent):
        pad = '  ' * indent
        cond = self.generate(node.children[0], indent + 1)
        else_label = self.new_label()
        end_label = self.new_label()
        self.ir.append(f"{pad}ifFalse {cond} goto {else_label}")
        self.generate(node.children[1], indent + 1)
        self.ir.append(f"{pad}goto {end_label}")
        self.ir.append(f"{pad}{else_label}:")
        self.generate(node.children[2], indent + 1)
        self.ir.append(f"{pad}{end_label}:")

    def gen_while(self, node, indent):
        pad = '  ' * indent
        start_label = self.new_label()
        end_label = self.new_label()
        self.ir.append(f"{pad}{start_label}:")
        cond = self.generate(node.children[0], indent + 1)
        self.ir.append(f"{pad}ifFalse {cond} goto {end_label}")
        self.generate(node.children[1], indent + 1)
        self.ir.append(f"{pad}goto {start_label}")
        self.ir.append(f"{pad}{end_label}:")

    def gen_funccall(self, node, indent):
        pad = '  ' * indent
        self.ir.append(f"{pad}call {node.value}")
        return node.value

    def gen_switch(self, node, indent):
        pad = '  ' * indent
        expr = self.generate(node.children[0], indent + 1)
        case_labels = [self.new_label() for _ in node.children[1:]]
        end_label = self.new_label()

        # condition checks
        for i, case in enumerate(node.children[1:]):
            if case.value != 'default':
                self.ir.append(f"{pad}if {expr} == {case.value} goto {case_labels[i]}")
        # cases
        for i, case in enumerate(node.children[1:]):
            label = case_labels[i]
            if case.value == 'default':
                continue
            self.ir.append(f"{pad}{label}:")
            self.generate(case.children[0], indent + 1)
            self.ir.append(f"{pad}goto {end_label}")
        # default
        for i, case in enumerate(node.children[1:]):
            if case.value == 'default':
                default_label = case_labels[i]
                self.ir.append(f"{pad}{default_label}:")
                self.generate(case.children[0], indent + 1)
        self.ir.append(f"{pad}{end_label}:")

    def gen_default(self, node, indent):
        pad = '  ' * indent
        self.ir.append(f"{pad}# Unhandled node: {node.node_type}")

    def get_ir(self):
        return self.ir
