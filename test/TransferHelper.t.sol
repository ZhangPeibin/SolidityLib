// SPDX-License-Identifier: GPL-2.0-or-later
pragma solidity ^0.8.20;

import {Test} from "forge-std/Test.sol";
import {TransferHelper} from "../src/libraries/TransferHelper.sol";

contract TransferHarness {
    function safeTransfer(address token, address to, uint256 amount) external {
        TransferHelper.safeTransfer(token, to, amount);
    }

    function safeTransferFrom(address token, address from, address to, uint256 amount) external {
        TransferHelper.safeTransferFrom(token, from, to, amount);
    }

    function safeApprove(address token, address spender, uint256 amount) external {
        TransferHelper.safeApprove(token, spender, amount);
    }

    function safeTransferETH(address to, uint256 amount) external {
        TransferHelper.safeTransferETH(to, amount);
    }

    receive() external payable {}
}

contract TransferToken {
    mapping(address account => uint256 balance) public balanceOf;
    mapping(address owner => mapping(address spender => uint256 amount)) public allowance;

    function mint(address account, uint256 amount) external {
        balanceOf[account] += amount;
    }

    function approve(address spender, uint256 amount) external returns (bool) {
        allowance[msg.sender][spender] = amount;
        return true;
    }

    function transfer(address to, uint256 amount) external returns (bool) {
        _transfer(msg.sender, to, amount);
        return true;
    }

    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        allowance[from][msg.sender] -= amount;
        _transfer(from, to, amount);
        return true;
    }

    function _transfer(address from, address to, uint256 amount) private {
        balanceOf[from] -= amount;
        balanceOf[to] += amount;
    }
}

contract TransferHelperTest is Test {
    TransferHarness private harness;
    TransferToken private token;

    function setUp() public {
        harness = new TransferHarness();
        token = new TransferToken();
    }

    function testSafeTransfer() public {
        address recipient = makeAddr("recipient");
        token.mint(address(harness), 100);

        harness.safeTransfer(address(token), recipient, 40);

        assertEq(token.balanceOf(address(harness)), 60);
        assertEq(token.balanceOf(recipient), 40);
    }

    function testSafeTransferFrom() public {
        address owner = makeAddr("owner");
        address recipient = makeAddr("recipient");
        token.mint(owner, 100);
        vm.prank(owner);
        token.approve(address(harness), 50);

        harness.safeTransferFrom(address(token), owner, recipient, 40);

        assertEq(token.balanceOf(owner), 60);
        assertEq(token.balanceOf(recipient), 40);
    }

    function testSafeApprove() public {
        address spender = makeAddr("spender");

        harness.safeApprove(address(token), spender, 25);

        assertEq(token.allowance(address(harness), spender), 25);
    }

    function testSafeTransferETH() public {
        address recipient = makeAddr("recipient");
        vm.deal(address(harness), 1 ether);

        harness.safeTransferETH(recipient, 0.4 ether);

        assertEq(recipient.balance, 0.4 ether);
        assertEq(address(harness).balance, 0.6 ether);
    }
}
