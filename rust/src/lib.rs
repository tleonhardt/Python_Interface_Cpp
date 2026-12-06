fn fibonacci(n: u8) -> u32 {
    let (mut previous, mut current) = (1, 1);
    for _ in 0..n {
        (previous, current) = (current, previous + current);
    }
    current
}

/// Fibonacci example implemented in Rust.
#[pyo3::pymodule]
mod rust_fibonacci {
    use pyo3::exceptions::PyValueError;
    use pyo3::prelude::*;
    use pyo3::types::PyInt;

    /// Return the term at index n (0 through 44) in the sequence 1, 2, 3, 5, ...
    #[pyfunction]
    fn compute_fibonacci(n: &Bound<'_, PyInt>) -> PyResult<u32> {
        match n.extract::<u8>() {
            Ok(index @ 0..=44) => Ok(super::fibonacci(index)),
            _ => Err(PyValueError::new_err("n must be between 0 and 44")),
        }
    }

    /// Return the Fibonacci terms for a sequence of indices, in input order.
    #[pyfunction]
    fn fibonacci_batch(indices: Vec<Bound<'_, PyInt>>) -> PyResult<Vec<u32>> {
        indices.iter().map(compute_fibonacci).collect()
    }
}
