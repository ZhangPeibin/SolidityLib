import unittest

from tools.evm import EVM


class TestEVM(unittest.TestCase):
    def testAdd(self):
        code = b'\x60\x02\x60\x04\x01'
        evm = EVM(code=code)
        evm.run()
        self.assertEqual(evm.stack[0],6)

    def testMul(self):
        code = b'\x60\x02\x60\x04\x02'
        evm = EVM(code=code)
        evm.run()
        self.assertEqual(evm.stack[0],8)

    def testSub(self):
        code = b'\x60\x02\x60\x04\x03'
        evm = EVM(code=code)
        evm.run()
        self.assertEqual(evm.stack[0],2)

    def testDiv(self):
        code = b'\x60\x03\x60\x04\x04'
        evm = EVM(code=code)
        evm.run()
        self.assertEqual(evm.stack[0],1)

    def testMod(self):
        code = b'\x60\x03\x60\x04\x06'
        evm = EVM(code=code)
        evm.run()
        self.assertEqual(evm.stack[0],1)

    def testJob(self):
        code = b'\x60\x03\x60\x04\x60\x02\x09'
        evm = EVM(code=code)
        evm.run()
        self.assertEqual(evm.stack[0],2)

    def testLt(self):
        code = b'\x60\x03\x60\x04\x10'
        evm = EVM(code=code)
        evm.run()
        self.assertEqual(evm.stack[0],0)

    def testGt(self):
        code = b'\x60\x03\x60\x04\x11'
        evm = EVM(code=code)
        evm.run()
        self.assertEqual(evm.stack[0],1)

    def testEq(self):
        code = b'\x60\x03\x60\x04\x14'
        evm = EVM(code=code)
        evm.run()
        self.assertEqual(evm.stack[0],0)

    def testIsZero(self):
        code = b'\x60\x03\x60\x00\x15'
        evm = EVM(code=code)
        evm.run()
        self.assertEqual(evm.stack[1],1)

    def testShiftLeft(self):
        code = b'\x60\x01\x60\x02\x1b'
        evm = EVM(code=code)
        evm.run()
        self.assertEqual(evm.stack[0], 4)

    def testBlockContext(self):
        code = b'\x42\x43\x44\x45\x46\x47\x48'
        evm = EVM(code=code)
        evm.run()
        self.assertEqual(
            evm.stack,
            [1625900000, 17871709, evm.current_block['prevrandao'], 30, 1, 100, 30],
        )

    def testUnsupportedOpcode(self):
        evm = EVM(code=b'\xff')
        with self.assertRaisesRegex(ValueError, "Unsupported opcode"):
            evm.run()

if __name__ == '__main__':
    unittest.main()
