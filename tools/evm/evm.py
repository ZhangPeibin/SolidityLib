# -*- coding: utf-8 -*-

from . import opcodes


class EVM:

    def __init__(self, code):
        self.code = code  # 初始化字节码， bytes 对象
        self.pc = 0  # 初始化程序计数器为0
        self.stack = []  # 初始化堆栈
        self.memory = bytearray()  # 初始化内存
        self.storage = {}
        self.validJumDest = {}
        self.findValidJumpDestinations()
        self.current_block = {
            "blockhash": 0x7527123fc877fe753b3122dc592671b4902ebf2b325dd2c7224a43c0cbeee3ca,
            "coinbase": 0x388C818CA8B9251b393131C08a736A67ccB19297,
            "timestamp": 1625900000,
            "number": 17871709,
            "prevrandao": 0xce124dee50136f3f93f19667fb4198c6b94eecbacfa300469e5280012757be94,
            "gaslimit": 30,
            "chainid": 1,
            "selfbalance": 100,
            "basefee": 30,
        }

    def findValidJumpDestinations(self):
        pc = 0
        while pc < len(self.code):
            op = self.code[pc]
            if op == opcodes.JUMPDEST:
                self.validJumDest[pc] = True
            elif op >= opcodes.PUSH1 and op <= opcodes.PUSH32:
                pc += op - opcodes.PUSH1 + 1

            pc += 1

    # 获取下一个code指令

    def next_instruction(self):
        op = self.code[self.pc]
        self.pc += 1
        return op

    # push1 - push 32

    def push(self, size):
        data = self.code[self.pc:self.pc+size]
        value = int.from_bytes(data, 'big')
        self.stack.append(value)
        self.pc += 1

    def pop(self):
        if len(self.stack) == 0:
            raise Exception("Stack underflow")

        return self.stack.pop()

    def add(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")
        a = self.stack.pop()
        b = self.stack.pop()
        # 防止溢出
        res = (a + b) % (2**256)
        self.stack.append(res)

    def mul(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")

        a = self.stack.pop()
        b = self.stack.pop()

        res = (a * b) % (2**256)
        self.stack.append(res)

    def sub(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")
        a = self.stack.pop()
        b = self.stack.pop()
        res = (a - b) % (2**256)
        self.stack.append(res)

    def div(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")
        a = self.stack.pop()
        b = self.stack.pop()
        if b == 0 or b > a:
            self.stack.append(0)
        elif a == b:
            self.stack.append(1)
        else:
            res = a // b % (2**256)
            self.stack.append(res)

    def sdiv(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")
        a = self.stack.pop()
        b = self.stack.pop()
        res = a // b % (2**256) if b != 0 else 0
        self.stack.append(res)

    def mode(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")
        a = self.stack.pop()
        b = self.stack.pop()
        res = a % b if b != 0 else 0
        self.stack.append(res)

    def smode(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")
        a = self.stack.pop()
        b = self.stack.pop()
        res = a % b if b != 0 else 0
        self.stack.append(res)

    def addmode(self):
        if len(self.stack) < 3:
            raise Exception("Stack underflow")
        a = self.stack.pop()
        b = self.stack.pop()
        c = self.stack.pop()
        res = (a + b) % c if c != 0 else 0
        self.stack.append(res)

    def mulmode(self):
        if len(self.stack) < 3:
            raise Exception("stack underflow")
        a = self.stack.pop()
        b = self.stack.pop()
        c = self.stack.pop()
        res = (a * b) % c if c != 0 else 0
        self.stack.append(res)

    def exp(self):
        if len(self.stack) < 2:
            raise Exception("stack underflow")
        # 指数
        a = self.stack.pop()
        # 底数
        b = self.stack.pop()
        res = pow(a, b) % (2**256)
        self.stack.append(res)

    def signextend(self):
        if len(self.stack) < 2:
            raise Exception('Stack underflow')
        b = self.stack.pop()
        x = self.stack.pop()
        if b < 32:  # 如果b>=32，则不需要扩展
            sign_bit = 1 << (8 * b - 1)  # b 字节的最高位（符号位）对应的掩码值，将用来检测 x 的符号位是否为1
        x = x & ((1 << (8 * b)) - 1)  # 对 x 进行掩码操作，保留 x 的前 b+1 字节的值，其余字节全部置0
        if x & sign_bit:  # 检查 x 的符号位是否为1
            x = x | ~((1 << (8 * b)) - 1)  # 将 x 的剩余部分全部置1
        self.stack.append(x)

    def lt(self):
        if len(self.stack) < 2:
            raise Exception('Stack underflow')
        a = self.stack.pop()
        b = self.stack.pop()
        self.stack.append(int(a < b))

    def gt(self):
        if len(self.stack) < 2:
            raise Exception('Stack underflow')
        a = self.stack.pop()
        b = self.stack.pop()
        self.stack.append(int(a > b))

    def eq(self):
        if len(self.stack) < 2:
            raise Exception('Stack underflow')
        a = self.stack.pop()
        b = self.stack.pop()
        self.stack.append(int(a == b))

    def slt(self):
        if len(self.stack) < 2:
            raise Exception('Stack underflow')
        a = self.stack.pop()
        b = self.stack.pop()
        self.stack.append(int(a < b))

    def sgt(self):
        if len(self.stack) < 2:
            raise Exception('Stack underflow')
        a = self.stack.pop()
        b = self.stack.pop()
        self.stack.append(int(a > b))

    def isZero(self):
        if len(self.stack) < 1:
            raise Exception('Stack underflow')
        a = self.stack.pop()
        self.stack.append(int(a == 0))

    def and_op(self):
        if len(self.stack) < 2:
            raise Exception('Stack underflow')
        a = self.stack.pop()
        b = self.stack.pop()
        self.stack.append(a & b)

    def or_op(self):
        if len(self.stack) < 2:
            raise Exception('Stack underflow')
        a = self.stack.pop()
        b = self.stack.pop()
        self.stack.append(a | b)

    def xor_op(self):
        if len(self.stack) < 2:
            raise Exception('Stack underflow')
        a = self.stack.pop()
        b = self.stack.pop()
        self.stack.append(a ^ b)

    def not_op(self):
        if len(self.stack) < 1:
            raise Exception('Stack underflow')
        a = self.stack.pop()
        self.stack.append(~a % (2**256))

    def shl_op(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")

        shift = self.stack.pop()
        value = self.stack.pop()

        self.stack.append((value << shift) % (2**256))

    def shr_op(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")

        shift = self.stack.pop()
        value = self.stack.pop()

        self.stack.append(value >> shift)

    def sar_op(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")

        shift = self.stack.pop()
        value = self.stack.pop()
        signed_value = value - 2**256 if value >= 2**255 else value

        self.stack.append((signed_value >> shift) % (2**256))

    def byte(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")

        n = self.stack.pop()
        v = self.stack.pop()

        if n >= 32:
            res = 0
        else:
            res = (v // pow(256, 31-n)) % 0xFF

        self.stack.append(res)

    def pop(self):
        if len(self.stack) < 1:
            raise Exception("Stack underflow")
        self.stack.pop()

    # 从stack 弹出2个数据，第一个数据是偏移量，第二个数据是value
    # 将value存放在offset偏移量的位置
    def mstore(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")
        offset = self.stack.pop()  # 偏移字节
        value = self.stack.pop()  # 值

        if offset + 32 > 2**64-1:
            raise Exception("invalid memory: store empty")

        # offset是起点.mstore每次存都是32个字节,所以后面还要加上32个字节
        while len(self.memory) < (offset + 32):
            self.memory.append(0)
        v = value.to_bytes(32, 'big')
        self.memory[offset:offset+32] = v

    def mstore8(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")
        offset = self.stack.pop()  # 偏移字节
        value = self.stack.pop()  # 值
        if (offset + 32) > (2**64-1):
            raise Exception("invalid memory: store empty")

        while len(self.memory) < offset + 32:
            self.memory.append(0)

        self.memory[offset] = value & 0xFF

    def mload(self):
        if len(self.stack) < 1:
            raise Exception("Stack underflow")

        offset = self.stack.pop()

        while len(self.memory) < offset + 32:
            self.memory.append(0)
        value = int.from_bytes(self.memory[offset:offset+32], "big")
        self.stack.append(value)

    def msize(self):
        self.stack.append(len(self.memory))

    def sstore(self):
        if len(self.stack) < 2:
            raise Exception("Stack underflow")
        loc = self.stack.pop()
        val = self.stack.pop()
        self.storage[loc] = val

    def sload(self):
        if len(self.stack) < 1:
            raise Exception("Stack underflow")
        loc = self.stack.pop()
        val = self.storage.get(loc, 0)
        self.stack.append(val)

    def jump(self):
        if len(self.stack) < 1:
            raise Exception("Stack underflow")
        dest = self.stack.pop()
        if dest not in self.validJumDest:
            raise Exception("Invlid jump destination")
        else:
            self.pc = dest

    def jumpi(self):
        if len(self.stack) < 2:
            raise Exception("stack underflow")
        pos = self.stack.pop()
        cond = self.stack.pop()

        if cond != 0:
            if pos not in self.validJumDest:
                raise Exception("Invalid jump destination")
            else:
                self.pc = pos

    # 啥也不干的
    def jumpdest(self):
        pass

    def blockhash(self):
        if len(self.stack) < 1:
            raise Exception("Stack underflow")
        number = self.stack.pop()
        if number == self.current_block['number']:
            self.stack.append(self.current_block['blockhash'])
        else:
            self.stack.append(0)

    def coinbase(self):
        self.stack.append(self.current_block['coinbase'])


    def run(self):
        while self.pc < len(self.code):
            op = self.next_instruction()
            if opcodes.PUSH1 <= op <= opcodes.PUSH32:
                size = op - opcodes.PUSH1 + 1
                self.push(size=size)
            elif op == opcodes.PUSH0:
                self.stack.append(0)
            elif op == opcodes.POP:
                self.pop()
            elif op == opcodes.STOP:
                break
            elif op == opcodes.ADD:
                self.add()
            elif op == opcodes.SUB:
                self.sub()
            elif op == opcodes.MUL:
                self.mul()
            elif op == opcodes.DIV:
                self.div()
            elif op == opcodes.SDIV:
                self.sdiv()
            elif op == opcodes.MOD:
                self.mode()
            elif op == opcodes.SMOD:
                self.smode()
            elif op == opcodes.ADDMOD:
                self.addmode()
            elif op == opcodes.MULMOD:
                self.mulmode()
            elif op == opcodes.EXP:
                self.exp()
            elif op == opcodes.SIGNEXTEND:
                self.signextend()
            elif op == opcodes.LT:
                self.lt()
            elif op == opcodes.GT:
                self.gt()
            elif op == opcodes.SLT:
                self.slt()
            elif op == opcodes.SGT:
                self.sgt()
            elif op == opcodes.EQ:
                self.eq()
            elif op == opcodes.ISZERO:
                self.isZero()
            elif op == opcodes.AND:
                self.and_op()
            elif op == opcodes.OR:
                self.or_op()
            elif op == opcodes.XOR:
                self.xor_op()
            elif op == opcodes.NOT:
                self.not_op()
            elif op == opcodes.SHL:
                self.shl_op()
            elif op == opcodes.SHR:
                self.shr_op()
            elif op == opcodes.BYTE:
                self.byte()
            elif op == opcodes.SAR:
                self.sar_op()
            elif op == opcodes.MSTORE:
                self.mstore()
            elif op == opcodes.MSTORE8:
                self.mstore8()
            elif op == opcodes.MLOAD:
                self.mload()
            elif op == opcodes.MSIZE:
                self.msize()
            elif op == opcodes.SLOAD:
                self.sload()
            elif op == opcodes.SSTORE:
                self.sstore()
            elif op == opcodes.JUMPDEST:
                self.jumpdest()
            elif op == opcodes.JUMP:
                self.jump()
            elif op == opcodes.JUMPI:
                self.jumpi()
            elif op == opcodes.BLOCKHASH:
                self.blockhash()
            elif op == opcodes.COINBASE:
                self.coinbase()
            elif op == opcodes.TIMESTAMP:
                self.stack.append(self.current_block['timestamp'])
            elif op == opcodes.NUMBER:
                self.stack.append(self.current_block['number'])
            elif op == opcodes.PREVRANDAO:
                self.stack.append(self.current_block['prevrandao'])
            elif op == opcodes.GASLIMIT:
                self.stack.append(self.current_block['gaslimit'])
            elif op == opcodes.CHAINID:
                self.stack.append(self.current_block['chainid'])
            elif op == opcodes.SELFBALANCE:
                self.stack.append(self.current_block['selfbalance'])
            elif op == opcodes.BASEFEE:
                self.stack.append(self.current_block['basefee'])
            else:
                raise ValueError(f"Unsupported opcode: 0x{op:02x}")
