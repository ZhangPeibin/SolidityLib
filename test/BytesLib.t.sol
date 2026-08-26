// SPDX-License-Identifier: Unlicense
pragma solidity ^0.8.20;

import {Test} from "forge-std/Test.sol";
import {BytesLib} from "../src/libraries/BytesLib.sol";

contract BytesLibTest is Test {
    using BytesLib for bytes;

    function testConcatAndSlice() public pure {
        bytes memory left = hex"aabbcc";
        bytes memory right = hex"ddeeff";

        bytes memory combined = left.concat(right);

        assertEq(combined, hex"aabbccddeeff");
        assertEq(combined.slice(2, 3), hex"ccddee");
    }

    function testTypeConversions() public pure {
        address account = 0x1234567890123456789012345678901234567890;
        bytes memory encoded = abi.encodePacked(account, uint32(42));

        assertEq(encoded.toAddress(0), account);
        assertEq(encoded.toUint32(20), 42);
    }
}
