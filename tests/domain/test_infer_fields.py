from job_helper.domain.infer_fields import infer_offer_fields
from job_helper.domain.offer_detail import extract_offer_detail
from job_helper.domain.pay import AnnualPay
from job_helper.domain.peek_policy import apply_detail
from job_helper.domain.seniority import Seniority
from job_helper.domain.work_mode import WorkMode
from tests.domain.conftest import sample_offer
from tests.domain.test_offer_detail import FIXTURES


def test_infer_remote_seniority_pay_and_contract_from_text() -> None:
    offer = infer_offer_fields(
        sample_offer(
            title="Senior Backend Python",
            location="Murcia",
            description="Remoto. Contrato indefinido. 45k brutos.",
        )
    )
    assert offer.work_mode is WorkMode.REMOTE
    assert offer.seniority is Seniority.SENIOR
    assert offer.pay == AnnualPay(minimum=45000, maximum=45000)
    assert offer.contract_type == "indefinido"


def test_infer_does_not_overwrite_known_fields() -> None:
    offer = infer_offer_fields(
        sample_offer(
            title="Senior Backend",
            work_mode=WorkMode.HYBRID,
            seniority=Seniority.MID,
            pay=AnnualPay(minimum=50000, maximum=60000),
            contract_type="indefinido",
            description="Remoto. Staff. 30k. freelance.",
        )
    )
    assert offer.work_mode is WorkMode.HYBRID
    assert offer.seniority is Seniority.MID
    assert offer.pay == AnnualPay(minimum=50000, maximum=60000)
    assert offer.contract_type == "indefinido"


def test_monthly_pay_is_annualized() -> None:
    single = infer_offer_fields(
        sample_offer(title="Backend", description="Salario de 3.000 €/mes brutos.")
    )
    ranged = infer_offer_fields(
        sample_offer(title="Backend", description="Remuneración de 3.000 - 4.000 € al mes.")
    )
    assert single.pay == AnnualPay(minimum=36000, maximum=36000)
    assert ranged.pay == AnnualPay(minimum=36000, maximum=48000)


def test_apply_detail_infers_from_visible_html() -> None:
    html = (FIXTURES / "offer_detail_fields.html").read_text(encoding="utf-8")
    offer = apply_detail(
        sample_offer(title="Staff Engineer", location="Madrid"),
        extract_offer_detail(html),
    )
    assert offer.work_mode is WorkMode.ONSITE
    assert offer.seniority is Seniority.STAFF
    assert offer.pay is not None
    assert offer.pay.maximum == 30000
    assert offer.contract_type == "freelance"
