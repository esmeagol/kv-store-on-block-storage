import pytest
from block_storage import BlockStorage


def test_write_read_full_block():
    s = BlockStorage(block_size=10, num_blocks=5)
    s.write("hello", 0)
    assert s.read(0) == "hello"
    assert s.read(0, offset=0) == "hello"


def test_write_pads_with_delimiter():
    s = BlockStorage(block_size=10, num_blocks=2)
    s.write("ab", 0)
    assert s.read(0) == "ab"
    # Content after "ab" is delimiter; read from offset 2 gives empty
    assert s.read(0, offset=2) == ""


def test_write_truncates_when_too_long():
    s = BlockStorage(block_size=5, num_blocks=2)
    s.write("abcdefgh", 0)
    assert s.read(0) == "abcde"


def test_write_string_equals_block_size():
    s = BlockStorage(block_size=5, num_blocks=2)
    s.write("hello", 0)
    assert s.read(0) == "hello"


def test_read_with_offset():
    s = BlockStorage(block_size=10, num_blocks=2)
    s.write("hello", 0)
    assert s.read(0, offset=2) == "llo"
    assert s.read(0, offset=5) == ""


def test_delete_clears_from_offset():
    s = BlockStorage(block_size=10, num_blocks=2)
    s.write("hello", 0)
    s.delete(0, offset=2)
    assert s.read(0) == "he"
    assert s.read(0, offset=2) == ""


def test_delete_full_block():
    s = BlockStorage(block_size=10, num_blocks=2)
    s.write("hello", 0)
    s.delete(0, offset=0)
    assert s.read(0) == ""


def test_blocks_isolated():
    s = BlockStorage(block_size=5, num_blocks=3)
    s.write("aa", 0)
    s.write("bb", 1)
    s.write("cc", 2)
    assert s.read(0) == "aa"
    assert s.read(1) == "bb"
    assert s.read(2) == "cc"


def test_write_overwrites_block():
    s = BlockStorage(block_size=10, num_blocks=1)
    s.write("first", 0)
    s.write("second", 0)
    assert s.read(0) == "second"


def test_invalid_block_index_raises():
    s = BlockStorage(block_size=5, num_blocks=2)
    with pytest.raises(IndexError, match="out of range"):
        s.write("x", -1)
    with pytest.raises(IndexError, match="out of range"):
        s.write("x", 2)
    with pytest.raises(IndexError, match="out of range"):
        s.read(3)
    with pytest.raises(IndexError, match="out of range"):
        s.delete(10)


def test_invalid_constructor_raises():
    with pytest.raises(ValueError, match="must be positive"):
        BlockStorage(block_size=0, num_blocks=5)
    with pytest.raises(ValueError, match="must be positive"):
        BlockStorage(block_size=5, num_blocks=0)


def test_read_offset_past_content_returns_empty():
    s = BlockStorage(block_size=10, num_blocks=1)
    s.write("hi", 0)
    assert s.read(0, offset=10) == ""
    assert s.read(0, offset=3) == ""


def test_read_negative_offset_returns_empty():
    s = BlockStorage(block_size=10, num_blocks=1)
    s.write("hello", 0)
    assert s.read(0, offset=-1) == ""


def test_delete_negative_offset_starts_at_zero():
    s = BlockStorage(block_size=5, num_blocks=1)
    s.write("hello", 0)
    s.delete(0, offset=-1)
    assert s.read(0) == ""


def test_empty_string_write():
    s = BlockStorage(block_size=5, num_blocks=1)
    s.write("", 0)
    assert s.read(0) == ""


def test_unicode_write_read():
    s = BlockStorage(block_size=20, num_blocks=1)
    s.write("café résumé", 0)
    assert s.read(0) == "café résumé"


def test_multiple_strings_same_block():
    s = BlockStorage(block_size=32, num_blocks=1)
    s.write("a", 0, offset=0)
    s.write("bb", 0, offset=2)
    s.write("ccc", 0, offset=5)
    s.write("dd", 0, offset=9)
    assert s.read(0, offset=0) == "a"
    assert s.read(0, offset=2) == "bb"
    assert s.read(0, offset=5) == "ccc"
    assert s.read(0, offset=9) == "dd"


def test_multiple_strings_delete_selective():
    s = BlockStorage(block_size=32, num_blocks=1)
    s.write("first", 0, offset=0)
    s.write("second", 0, offset=6)
    s.write("third", 0, offset=13)
    assert s.read(0, offset=0) == "first"
    assert s.read(0, offset=6) == "second"
    assert s.read(0, offset=13) == "third"
    s.delete(0, offset=6)
    assert s.read(0, offset=0) == "first"
    assert s.read(0, offset=6) == ""


def test_write_at_offset_truncates_when_no_space():
    s = BlockStorage(block_size=10, num_blocks=1)
    s.write("ab", 0, offset=0)
    s.write("xxxx", 0, offset=8)  # only 2 bytes left
    assert s.read(0, offset=2) == ""
    assert s.read(0, offset=8) == "xx"
