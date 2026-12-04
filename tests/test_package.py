from job_helper import __doc__ as package_doc


def test_package_declares_its_purpose() -> None:
    assert package_doc is not None
    assert "LinkedIn" in package_doc
