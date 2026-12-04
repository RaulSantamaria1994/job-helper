from job_helper.shared.errors import Kind, domain_error


def test_weights_sum_code_is_stable() -> None:
    error = domain_error("scoring", "weights_sum")
    assert error.kind is Kind.VALIDATION
    assert error.code == "scoring.weights_sum"
    assert error.entity == "scoring"
