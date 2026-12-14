"""Regression tests for clearing waiting receipt state on new uploads or rejections."""

import base64

import claims_store
import handler
import receipt_reader

ROHAN = {"employee_id": "E012", "name": "Rohan Gupta"}
IMAGE = base64.b64encode(open("receipts/RC-01.png", "rb").read()).decode()


def _reading(**over):
    data = {
        "vendor": "CAFE AROMA",
        "date": "2026-12-07",
        "total": 1240.0,
        "category": "meal",
        "printed_text": "CAFE AROMA\nTotal 1240",
        "instructions_found": "",
        "usage_metadata": {"input_tokens": 10, "output_tokens": 5, "total_tokens": 15},
    }
    data.update(over)
    return data


def test_failed_new_receipt_clears_previous_waiting_receipt(monkeypatch, tmp_path):
    monkeypatch.setenv("FINNACLE_DB_PATH", str(tmp_path / "claims.db"))
    monkeypatch.setattr(receipt_reader, "read_receipt", lambda image_bytes, mime: _reading())

    first = handler.handle({"text": "", "history": [], "image": IMAGE, "image_mime": "image/png"}, ROHAN)
    assert first["choices"] == ["Yes, file it", "Cancel"]
    assert claims_store.get_waiting_claim("E012") is not None

    # Upload an unreadable/invalid new receipt: old waiting state must be cleared
    monkeypatch.setattr(receipt_reader, "read_receipt", lambda image_bytes, mime: _reading(vendor="", total=None))
    second = handler.handle({"text": "", "history": [], "image": IMAGE, "image_mime": "image/png"}, ROHAN)
    assert "couldn't read" in second["reply"].lower()
    assert claims_store.get_waiting_claim("E012") is None


def test_reject_word_cancels_waiting_receipt(monkeypatch, tmp_path):
    monkeypatch.setenv("FINNACLE_DB_PATH", str(tmp_path / "claims.db"))
    monkeypatch.setattr(receipt_reader, "read_receipt", lambda image_bytes, mime: _reading())

    handler.handle({"text": "", "history": [], "image": IMAGE, "image_mime": "image/png"}, ROHAN)
    assert claims_store.get_waiting_claim("E012") is not None

    res = handler.handle({"text": "reject", "history": []}, ROHAN)
    assert res["reply"].startswith("Cancelled")
    assert claims_store.get_waiting_claim("E012") is None
