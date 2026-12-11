from app.ai.assistant import _sanitize_answer


def test_assistant_removes_unknown_citations_and_never_invents_procedure_id():
    catalog = [{"id": "procedure-one", "requirements": [{"id": "req-valid"}]}]
    answer = _sanitize_answer(
        {
            "answer": "Réponse.",
            "answer_language": "fr",
            "procedure_id": "made-up-procedure",
            "cited_requirement_ids": ["req-valid", "req-invented"],
            "out_of_scope": False,
        },
        catalog,
        "fr",
    )
    assert answer["cited_requirement_ids"] == ["req-valid"]
    assert answer["procedure_id"] is None
    assert answer["demo"] is False


def test_empty_catalog_forces_out_of_scope_and_removes_citations():
    answer = _sanitize_answer(
        {
            "answer": "invented legal advice",
            "answer_language": "fr",
            "procedure_id": "some-procedure",
            "cited_requirement_ids": ["invented-id"],
            "out_of_scope": False,
        },
        [],
        "fr",
    )
    assert answer["out_of_scope"] is True
    assert answer["cited_requirement_ids"] == []
    assert answer["procedure_id"] is None
    assert "informations fiables" in answer["answer"]
