// SPDX-License-Identifier: GPL-2.0-or-later
pragma solidity ^0.8.20;

import {IERC20Minimal} from "../interfaces/IERC20Minimal.sol";

library ERC20Lib {
    error BalanceQueryFailed(address token, address account);

    /// @notice Reads an ERC-20 balance while rejecting missing or malformed return data.
    function balanceOf(address token, address account) internal view returns (uint256) {
        (bool success, bytes memory data) = token.staticcall(abi.encodeCall(IERC20Minimal.balanceOf, (account)));

        if (!success || data.length < 32) {
            revert BalanceQueryFailed(token, account);
        }

        return abi.decode(data, (uint256));
    }
}
