// SPDX-License-Identifier: GPL-2.0-or-later
pragma solidity ^0.8.20;

import {Test} from "forge-std/Test.sol";
import {ERC20Lib} from "../src/libraries/ERC20Lib.sol";

contract ERC20LibHarness {
    function balanceOf(address token, address account) external view returns (uint256) {
        return ERC20Lib.balanceOf(token, account);
    }
}

contract BalanceToken {
    mapping(address account => uint256 balance) public balanceOf;

    function mint(address account, uint256 amount) external {
        balanceOf[account] += amount;
    }
}

contract EmptyReturnToken {
    fallback() external {}
}

contract ERC20LibTest is Test {
    ERC20LibHarness private harness;
    BalanceToken private token;

    function setUp() public {
        harness = new ERC20LibHarness();
        token = new BalanceToken();
    }

    function testReadsBalance() public {
        address account = makeAddr("account");
        token.mint(account, 25 ether);

        assertEq(harness.balanceOf(address(token), account), 25 ether);
    }

    function testRejectsMalformedReturnData() public {
        EmptyReturnToken malformed = new EmptyReturnToken();
        address account = makeAddr("account");

        vm.expectRevert(abi.encodeWithSelector(ERC20Lib.BalanceQueryFailed.selector, address(malformed), account));
        harness.balanceOf(address(malformed), account);
    }
}
