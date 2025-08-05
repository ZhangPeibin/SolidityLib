// SPDX-License-Identifier:MIT

pragma solidity ^0.8.20;
import {Errors} from "./Errors.sol";

library Create2 {
    error Create2EmptyBytecode();

    /**
     */
    function depoly(
        uint256 amount,
        bytes32 salt,
        bytes memory bytecode
    ) internal returns (address addr) {
        if (address(this).balance < amount) {
            revert Errors.InsufficientBalance(address(this).balance, amount);
        }

        if (bytecode.length == 0) {
            revert Create2EmptyBytecode();
        }

        assembly ("memory-safe") {
            // amount eth value
            // memory start ,skip 32 bytes, so it's point to the bytes content
            // memory length, mload(bytecode) ,
            // 0x0000000000000000000000000000000000000000000020
            // 0x1111111111000000000000000000000000000000000000
            addr := create2(amount, add(bytecode, 0x20), mload(bytecode), salt)

            // if addr = address(0) and returndatasize is not 0
            // iszero(addr)
            // 0x0000000000000000000000000000000000000000000001
            // not(iszero(returndatasize()))
            // 0xffffffffffffffffffffffffffffffffffffffffffffff
            // and
            // 0x0000000000000000000000000000000000000000000001
            if and(iszero(addr), not(iszero(returndatasize()))) {
                let p := mload(0x40) //read free pointer

                //copy previous call out data
                //destOffset: byte offset in the memory where the result will be copied.
                //offset: byte offset in the return data from the last executed sub context to copy.
                //size: byte size to copy.
                returndatacopy(p, 0, returndatasize())

                //
                revert(p, returndatasize())
            }
        }

        if (addr == address(0)) {
            revert Errors.FailedDeployment();
        }
    }

    function computeAddress(
        bytes32 salt,
        bytes32 byteCodeHash
    ) internal view returns (address) {
        return computeAddress(salt, byteCodeHash,address(this));
    }

    //keccak256( 0xff ++ address ++ salt ++ keccak256(init_code))[12:]
    function computeAddress(
        bytes32 salt, 
        bytes32 bytecodeHash,
        address depolyer
    ) internal pure returns(address addr){
        assembly ("memory-safe"){
            let ptr := mload(0x40)

            //ptr at 0x00   
            //0x00 
            //0x20
            //0x40 --------------------------bytecodeHash--------------------------
            mstore(add(ptr,0x40),bytecodeHash)

            //ptr at 0x00   
            //0x00 
            //0x20 --------------------------salt----------------------------------
            //0x40 --------------------------bytecodeHash--------------------------
            mstore(add(ptr,0x20),salt)
            
            //ptr at 0x00   
            //0x00 000000000000000000000000AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
            //0x20 --------------------------salt----------------------------------
            //0x40 --------------------------bytecodeHash--------------------------
            mstore(ptr,depolyer)

            //ptr at 0x0b                __(here)
            //0x00 000000000000000000000000AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
            //0x20 --------------------------salt----------------------------------
            //0x40 --------------------------bytecodeHash--------------------------
            let start := add(ptr,0x0b)

            //ptr at 0x0b                __(here)
            //0x00 0000000000000000000000ffAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
            //0x20 --------------------------salt----------------------------------
            //0x40 --------------------------bytecodeHash--------------------------
            mstore8(start,0xff)

            //keccak256
            //bbbbbbbbbbbbbbbbbbbbbbffAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
            //000000000000000000000000ffffffffffffffffffffffffffffffffffffffff
            //and 
            //000000000000000000000000AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
            addr := and(keccak256(start,85),0xffffffffffffffffffffffffffffffffffffffff) 
        }
    }

}
