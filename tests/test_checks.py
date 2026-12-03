from labmon.checks import CheckResult, now_iso


def test_check_result_fields():
    r = CheckResult(host="lab-server-01", check="disk", ok=True, value="42%", timestamp=now_iso())
    assert r.ok is True
    assert r.host == "lab-server-01"
