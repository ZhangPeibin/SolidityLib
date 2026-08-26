// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Test} from "forge-std/Test.sol";
import {Bitmaps} from "../src/libraries/Bitmaps.sol";

contract BitmapHarness {
    using Bitmaps for Bitmaps.BitMap;

    Bitmaps.BitMap private bitmap;

    function get(uint256 index) external view returns (bool) {
        return bitmap.get(index);
    }

    function set(uint256 index) external {
        bitmap.set(index);
    }

    function setTo(uint256 index, bool value) external {
        bitmap.setTo(index, value);
    }

    function unset(uint256 index) external {
        bitmap.unset(index);
    }
}

contract BitmapsTest is Test {
    BitmapHarness private harness;

    function setUp() public {
        harness = new BitmapHarness();
    }

    function testSetAndUnsetAcrossBuckets() public {
        harness.set(1);
        harness.set(257);

        assertTrue(harness.get(1));
        assertTrue(harness.get(257));
        assertFalse(harness.get(2));

        harness.unset(1);
        assertFalse(harness.get(1));
        assertTrue(harness.get(257));
    }

    function testSetToUpdatesValue() public {
        harness.setTo(42, true);
        assertTrue(harness.get(42));

        harness.setTo(42, false);
        assertFalse(harness.get(42));
    }
}
