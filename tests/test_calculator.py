import pytest

from frontend.calc import calculate


@pytest.mark.parametrize("text, answer", [
    ("120+45*2", 210), ("(10+5)×3", 45), ("100÷8", 12.5), ("-5+10", 5), ("0.1+0.2", 0.3),
])
def test_sums(text, answer):
    assert calculate(text) == answer


@pytest.mark.parametrize("text", ["", "5/0", "2**100", "__import__('os')", "1+", "abc", "1" * 61])
def test_bad_input_is_rejected(text):
    with pytest.raises(ValueError):
        calculate(text)
