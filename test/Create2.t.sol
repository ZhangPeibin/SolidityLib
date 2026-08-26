// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Test} from "forge-std/Test.sol";
import {Create2} from "../src/libraries/Create2.sol";

contract Create2Harness {
    function deploy(uint256 amount, bytes32 salt, bytes memory bytecode) external returns (address) {
        return Create2.deploy(amount, salt, bytecode);
    }

    function computeAddress(bytes32 salt, bytes32 bytecodeHash) external view returns (address) {
        return Create2.computeAddress(salt, bytecodeHash);
    }

    receive() external payable {}
}

contract Create2Target {
    uint256 public immutable value;

    constructor(uint256 value_) payable {
        value = value_;
    }
}

contract Create2Test is Test {
    Create2Harness private harness;

    function setUp() public {
        harness = new Create2Harness();
    }

    function testDeploysAtComputedAddress() public {
        bytes32 salt = keccak256("solidity-lib");
        bytes memory bytecode = abi.encodePacked(type(Create2Target).creationCode, abi.encode(42));
        address expected = harness.computeAddress(salt, keccak256(bytecode));

        address deployed = harness.deploy(0, salt, bytecode);

        assertEq(deployed, expected);
        assertEq(Create2Target(deployed).value(), 42);
    }

    function testRejectsEmptyBytecode() public {
        vm.expectRevert(Create2.Create2EmptyBytecode.selector);
        harness.deploy(0, bytes32(0), bytes(""));
    }
}
