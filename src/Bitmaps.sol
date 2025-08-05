// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

library Bitmaps {
    struct BitMap {
        mapping(uint256 => uint256) _data;
    }

    function get(
        BitMap storage bitmap,
        uint256 index
    ) internal view returns (bool) {
        uint256 bucket = index >> 8; // index / 2^8
        uint256 bucket_index = index & 0xff; // index % 256
        uint256 mask = 1 << bucket_index;
        // data 1 0
        // mask 1 1
        //   &: 1 0
        return bitmap._data[bucket] & mask != 0 ;
    }

    function setTo(BitMap storage bitmap, uint256 index, bool value) internal {
        if (value) {
            set(bitmap, index);
        } else {
            unset(bitmap, index);
        }
    }

    function set(BitMap storage bitmap, uint256 index) internal {
        uint256 bucket = index >> 8; // index / 2^8
        uint256 bucket_index = index & 0xff; // index % 256
        uint256 mask = 1 << bucket_index;
        bitmap._data[bucket] |= mask;
    }

    function unset(BitMap storage bitmap, uint256 index) internal {
        uint256 bucket = index >> 8; // index / 2^8
        uint256 bucket_index = index & 0xff; // index % 256
        uint256 mask = 1 << bucket_index;
        bitmap._data[bucket] &= ~mask;
    }
}
