import math
import subprocess
import sys
import weakref
import zlib
from array import array
from importlib import import_module
from textwrap import dedent

import pytest

PAYLOADS = [
    pytest.param(b"", id="empty"),
    pytest.param(bytes(range(256)), id="binary"),
    pytest.param(b"A\x00" * 10_000, id="repetitive"),
]


def test_integration_uses_left_endpoints():
    from native_examples.integration import integrate_cos

    assert integrate_cos(0, math.pi, 2) == pytest.approx(math.pi / 2)
    assert integrate_cos(0, math.pi / 2, 100_000) == pytest.approx(1, abs=0.00001)
    assert integrate_cos(math.pi / 2, 0, 10_000) == pytest.approx(-1, abs=0.0001)


@pytest.mark.parametrize("count", [0, -1])
def test_integration_rejects_nonpositive_counts(count):
    from native_examples.integration import integrate_cos

    with pytest.raises(ValueError):
        integrate_cos(0, 1, count)


def test_long_integration_can_be_interrupted_by_another_thread():
    # A regression can hold the GIL indefinitely, so bound the run from another process.
    script = dedent("""
        import _thread
        import sys
        from threading import Timer
        from native_examples.integration import integrate_cos

        timer = Timer(0.1, _thread.interrupt_main)
        timer.start()
        try:
            integrate_cos(0, 1, sys.maxsize)
        except KeyboardInterrupt:
            pass
        else:
            raise AssertionError("integration finished before the interrupt")
        finally:
            timer.join()
    """)
    subprocess.run([sys.executable, "-c", script], check=True, timeout=10)


@pytest.mark.parametrize("data", PAYLOADS)
def test_buffer_codec_uses_zlib_format(data):
    from native_examples import buffer_codec

    packed = buffer_codec.compress(memoryview(bytearray(data)))
    assert isinstance(packed, bytes)
    assert zlib.decompress(packed) == data
    assert buffer_codec.decompress(zlib.compress(data), len(data)) == data


def test_buffer_codec_rejects_strided_input():
    from native_examples import buffer_codec

    with pytest.raises(BufferError):
        buffer_codec.compress(memoryview(b"abcd")[::2])


@pytest.mark.parametrize("data", PAYLOADS)
def test_vector_codec_uses_zlib_format(data):
    from native_examples import vector_codec

    vector = vector_codec.ByteVector(list(data))
    packed = vector_codec.compress(vector)
    restored = vector_codec.decompress(list(zlib.compress(data)), len(data))
    assert isinstance(packed, bytes)
    assert isinstance(restored, bytes)
    assert zlib.decompress(packed) == data
    assert restored == data


@pytest.mark.parametrize("operation", ["compress", "decompress"])
def test_vector_codec_reads_single_pass_input_once(operation):
    from native_examples import vector_codec

    class DrainingList(list):
        iterations = 0

        def __iter__(self):
            self.iterations += 1
            batch = self.copy()
            self.clear()
            return iter(batch)

    payload = b"\x01\x02\x03"
    if operation == "compress":
        source = DrainingList(payload)
        packed = vector_codec.compress(source)
        assert zlib.decompress(packed) == payload
    else:
        source = DrainingList(zlib.compress(payload))
        assert vector_codec.decompress(source, len(payload)) == payload
    assert source.iterations == 1


def test_vector_codec_borrows_existing_byte_vector():
    from native_examples import vector_codec

    class NativeInput(vector_codec.ByteVector):
        def __iter__(self):
            pytest.fail("codec iterated an existing native vector")

    data = b"abc"
    assert zlib.decompress(vector_codec.compress(NativeInput(data))) == data
    assert vector_codec.decompress(NativeInput(zlib.compress(data)), len(data)) == data


def test_byte_vector_constructs_from_iterator():
    from native_examples.vector_codec import ByteVector

    assert list(ByteVector(iter([1, 2, 3]))) == [1, 2, 3]
    with pytest.raises(TypeError):
        ByteVector(iter([1, 256]))


@pytest.mark.parametrize("invalid", [256, -1, 2.5])
def test_byte_vector_stops_iterator_at_first_invalid_element(invalid):
    from native_examples.vector_codec import ByteVector

    def values():
        yield invalid
        pytest.fail("constructor read past an invalid byte")

    with pytest.raises(TypeError):
        ByteVector(values())


def test_byte_vector_propagates_iterator_error_after_valid_elements():
    from native_examples.vector_codec import ByteVector

    def values():
        yield 42
        raise OverflowError("input stream failed")

    with pytest.raises(OverflowError, match="input stream failed"):
        ByteVector(values())


def test_byte_vector_constructs_from_single_pass_sequence():
    from native_examples.vector_codec import ByteVector

    class SinglePassList(list):
        def __init__(self, values):
            super().__init__(values)
            self.items = super().__iter__()

        def __iter__(self):
            return self.items

    assert list(ByteVector(SinglePassList([7, 9]))) == [7, 9]


def test_byte_vector_uses_checked_element_access():
    from native_examples.vector_codec import ByteVector

    vector = ByteVector()
    for unchecked_method in ("front", "back", "pop_back"):
        assert not hasattr(vector, unchecked_method)
    with pytest.raises(IndexError):
        _ = vector[0]
    with pytest.raises(IndexError):
        vector.pop()
    vector.append(42)
    assert vector[-1] == 42
    assert vector.pop() == 42


def test_byte_vector_keeps_native_iterators_and_allocator_private():
    from native_examples.vector_codec import ByteVector

    native_methods = {
        "iterator",
        "begin",
        "end",
        "rbegin",
        "rend",
        "erase",
        "insert",
        "get_allocator",
    }
    assert native_methods.isdisjoint(dir(ByteVector))


@pytest.mark.parametrize(
    "key", [slice(3, None), slice(30, None), slice(-30, 2), slice(None, None, -1)]
)
def test_byte_vector_slice_matches_python(key):
    from native_examples.vector_codec import ByteVector

    data = [1, 2, 3]
    result = ByteVector(data)[key]
    assert isinstance(result, ByteVector)
    assert list(result) == data[key]


def test_byte_vector_iteration_uses_checked_indices():
    from native_examples.vector_codec import ByteVector

    indices = []

    class TracedVector(ByteVector):
        def __getitem__(self, key):
            indices.append(key)
            return super().__getitem__(key)

    vector = TracedVector([1, 2, 3])
    iterator = iter(vector)
    assert next(iterator) == 1
    assert indices == [0]
    vector.clear()
    assert list(iterator) == []


def test_byte_vector_slice_edits_follow_python():
    from native_examples.vector_codec import ByteVector

    vector = ByteVector([10, 20, 30])
    suffix = vector[1:]
    suffix[0] = 40
    assert list(vector) == [10, 20, 30]

    vector[100:] = [40]
    del vector[4:]
    assert list(vector) == [10, 20, 30, 40]
    vector[::-2] = [41, 21]
    assert list(vector) == [10, 21, 30, 41]
    del vector[::-2]
    assert list(vector) == [10, 30]
    with pytest.raises(ValueError):
        vector[::2] = [1, 2]
    with pytest.raises(ValueError):
        _ = vector[::0]
    assert list(vector) == [10, 30]


def test_byte_vector_slice_assigns_multibyte_buffer_elements():
    from native_examples.vector_codec import ByteVector

    vector = ByteVector([42])
    vector[:] = array("H", [1, 2])
    assert list(vector) == [1, 2]

    with pytest.raises(ValueError):
        vector[:] = array("H", [3, 256])
    assert list(vector) == [1, 2]


def test_byte_vector_slice_preserves_mutations_from_replacement_iterator():
    from native_examples.vector_codec import ByteVector

    vector = ByteVector([1, 2, 3])
    vector[:0] = (vector.pop() for _ in range(1))
    assert list(vector) == [3, 1, 2]


def test_byte_vector_rejects_impossible_capacity():
    from native_examples.vector_codec import ByteVector

    vector = ByteVector([42])
    with pytest.raises(OverflowError):
        vector.reserve(sys.maxsize + 1)
    assert list(vector) == [42]


@pytest.mark.parametrize("value", [-1, 256])
def test_vector_codec_rejects_out_of_range_bytes(value):
    from native_examples import vector_codec

    with pytest.raises(TypeError):
        vector_codec.compress([value])


@pytest.mark.parametrize("module_name", ["buffer_codec", "vector_codec"])
@pytest.mark.parametrize(
    ("packed", "size"),
    [
        pytest.param(b"bad header", 3, id="corrupt"),
        pytest.param(zlib.compress(b"abc"), 2, id="too-small"),
        pytest.param(zlib.compress(b"abc"), 4, id="too-large"),
        pytest.param(zlib.compress(b"x"), 0, id="expected-empty"),
    ],
)
def test_codecs_reject_bad_stream_or_size(module_name, packed, size):
    codec = import_module(f"native_examples.{module_name}")
    source = list(packed) if module_name == "vector_codec" else packed
    with pytest.raises(ValueError):
        codec.decompress(source, size)


def test_callback_dispatches_without_retaining_logger():
    from native_examples.callbacks import Logger, emit_message

    records = []

    class Recorder(Logger):
        def log(self, level, message):
            records.append((level, message))

    recorder = Recorder()
    ref = weakref.ref(recorder)
    emit_message(recorder, 30, "temperature Δ")
    assert records == [(30, "temperature Δ")]
    del recorder
    assert ref() is None


def test_callback_exception_returns_to_python():
    from native_examples.callbacks import Logger, emit_message

    class BrokenLogger(Logger):
        def log(self, level, message):
            raise LookupError(message)

    with pytest.raises(LookupError, match="offline"):
        emit_message(BrokenLogger(), 40, "offline")


@pytest.mark.parametrize(
    ("indices", "expected"), [([], []), ([4, 0, 4, 1], [8, 1, 8, 2]), ((2, 3), [3, 5])]
)
def test_rust_fibonacci_batch_preserves_order(indices, expected):
    from rust_fibonacci import fibonacci_batch

    assert fibonacci_batch(indices) == expected


@pytest.mark.parametrize(
    ("invalid", "error"), [(-1, ValueError), (45, ValueError), (1.5, TypeError)]
)
def test_rust_fibonacci_batch_rejects_invalid_elements(invalid, error):
    from rust_fibonacci import fibonacci_batch

    with pytest.raises(error):
        fibonacci_batch([0, invalid, 2])
