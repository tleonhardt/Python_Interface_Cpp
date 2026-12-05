from importlib.metadata import distribution

import pytest


@pytest.mark.parametrize(
    ("package", "attributions"),
    [
        (
            "native-examples",
            [
                "pybind11",
                "nanobind",
                "Thibaut Goetghebuer-Planchon",
                "LLVM Exceptions to the Apache 2.0 License",
                "Jean-loup Gailly and Mark Adler",
            ],
        ),
        (
            "rust-fibonacci",
            ["PyO3 Project and Contributors", "The Rust Project Developers", "UNICODE LICENSE V3"],
        ),
    ],
)
def test_wheel_includes_third_party_notices(package, attributions):
    installed = distribution(package)
    notice_file = "THIRD_PARTY_NOTICES.txt"
    assert notice_file in installed.metadata.get_all("License-File", [])
    contents = installed.read_text(f"licenses/{notice_file}")
    assert contents is not None
    for attribution in attributions:
        assert attribution in contents
