"""Block storage with fixed-size blocks."""

DELIMITER = b"\x00"


class BlockStorage:
    """Storage of fixed-size blocks. Blocks are 0-indexed."""

    def __init__(self, block_size: int, num_blocks: int) -> None:
        if block_size <= 0 or num_blocks <= 0:
            raise ValueError("block_size and num_blocks must be positive")
        self._block_size = block_size
        self._blocks: list[bytearray] = [
            bytearray(block_size) for _ in range(num_blocks)
        ]

    def write(self, data: str, block_index: int, offset: int = 0) -> None:
        """Write string to block at offset. Adds delimiter after data if space remains; truncates if too long."""
        self._check_block_index(block_index)
        if offset < 0 or offset >= self._block_size:
            return
        raw = data.encode("utf-8")
        available = self._block_size - offset
        to_write = raw[:available]
        block = self._blocks[block_index]
        block[offset : offset + len(to_write)] = to_write
        if offset + len(to_write) < self._block_size:
            block[offset + len(to_write)] = DELIMITER[0]

    def read(self, block_index: int, offset: int = 0) -> str:
        """Return string from block starting at offset (until delimiter or end of block)."""
        self._check_block_index(block_index)
        if offset < 0 or offset >= self._block_size:
            return ""
        block = self._blocks[block_index]
        end = block.find(DELIMITER[0], offset)
        if end == -1:
            end = self._block_size
        return block[offset:end].decode("utf-8")

    def delete(self, block_index: int, offset: int = 0) -> None:
        """Delete (zero out) content from offset to end of block."""
        self._check_block_index(block_index)
        if offset < 0:
            offset = 0
        start = min(offset, self._block_size)
        block = self._blocks[block_index]
        block[start:] = bytes(self._block_size - start)

    def _check_block_index(self, block_index: int) -> None:
        if block_index < 0 or block_index >= len(self._blocks):
            raise IndexError(f"block_index {block_index} out of range [0, {len(self._blocks)})")
