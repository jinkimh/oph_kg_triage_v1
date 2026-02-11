from src.models import ObservationModel
from src.patient_summary import summarize_patient_statement


def test_summarize_patient_statement_initial_findings():
    text = "눈부심이 있고 시야가 흐려요."
    observations = [
        ObservationModel(entity="Glare", label_ko="눈부심", status="present", source_text="눈부심"),
        ObservationModel(entity="Blur", label_ko="시야 흐림", status="present", source_text="흐려"),
    ]
    summary = summarize_patient_statement(text, observations)
    assert summary is not None
    assert "초기 호소" in summary
    assert "눈부심" in summary
    assert "시야 흐림" in summary


def test_summarize_patient_statement_includes_aq_confirmations():
    observations = [
        ObservationModel(entity="Glare", label_ko="눈부심", status="present", source_text="눈부심"),
        ObservationModel(entity="Halo", label_ko="빛 번짐(무지개)", status="present", source_text="[AQ] 질문"),
        ObservationModel(entity="NauseaVom", label_ko="오심/구토", status="absent", source_text="[AQ] 질문"),
    ]
    summary = summarize_patient_statement("눈부심이 있어요", observations)
    assert summary is not None
    assert "후속 확인(있음)" in summary
    assert "후속 확인(없음)" in summary
