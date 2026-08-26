# EVM Opcode Interpreter

This dependency-free Python module executes a small, educational subset of EVM
bytecode. It is useful for studying stack, memory, storage, jump, arithmetic,
and block-context opcodes. It is not a consensus implementation.

Run its tests from the repository root:

```sh
python3 -m unittest discover -s tools/evm -t . -p 'test_*.py'
```
