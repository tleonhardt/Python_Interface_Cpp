"""The original workshop's Fibonacci convention starts at 1, 2, 3, 5."""


def compute_fibonacci(n: int) -> int:
    """Return the workshop's term n, which is F(n + 2) in standard notation."""
    if not 0 <= n <= 44:
        raise ValueError("n must be between 0 and 44")
    previous, current = 1, 1
    for _ in range(n):
        previous, current = current, previous + current
    return current
