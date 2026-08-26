// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "./Proxy.sol";

contract ProxyFactory {
    function deploy(address logicAddress, bytes memory initializer, bytes32 salt) external returns (SafeProxy1 proxy) {
        require(isContract(logicAddress), "logic address must be a contract");
        bytes memory deployBytes = abi.encodePacked(type(SafeProxy1).creationCode, uint256(uint160(logicAddress)));

        assembly {
            proxy := create2(0x00, add(0x20, deployBytes), mload(deployBytes), salt)
        }

        require(address(proxy) != address(0), "deploy failed");

        if (initializer.length > 0) {
            (bool success, bytes memory returnData) = address(proxy).call(initializer);
            if (!success) {
                assembly ("memory-safe") {
                    revert(add(returnData, 0x20), mload(returnData))
                }
            }
        }
    }

    function isContract(address _contractAddress) internal view returns (bool) {
        uint256 byteSize;
        assembly {
            byteSize := extcodesize(_contractAddress)
        }
        return byteSize > 0;
    }
}
