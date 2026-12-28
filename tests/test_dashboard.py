import pandas as pd
import pytest

from src.app import dashboard


@pytest.fixture
def prices():
    dates = pd.to_datetime(["2026-01-02", "2026-03-30", "2026-04-30"])
    return pd.DataFrame(
        {
            "PLTR": [80.0, 100.0, 120.0],
            "DDOG": [60.0, 50.0, 45.0],
            "^NDX": [180.0, 200.0, 210.0],
        },
        index=dates,
    )


def test_change_period_rebases_all_series(prices):
    month = dashboard.build_content(prices, 1)
    year = dashboard.build_content(prices, 12)
    assert "2026-03-30" in month[0].children
    assert "2026-01-02" in year[0].children
    curves = month[2].figure.data
    assert [line.name for line in curves] == ["PLTR", "DDOG", "^NDX"]
    assert [line.y[0] for line in curves] == pytest.approx([100] * 3)
    assert [line.y[-1] for line in curves] == pytest.approx([120, 90, 105])
    assert year[2].figure.data[0].y[-1] == pytest.approx(150)
    assert [line.y[-1] for line in month[3].figure.data] == pytest.approx([15, -15])


def test_short_window(prices):
    result = dashboard.build_content(prices.iloc[[0, 2]], 1)
    assert "not enough observations" in result.children


def test_dashboard_loads_without_network(monkeypatch, prices):
    monkeypatch.setattr(dashboard, "get_prices", lambda: prices)
    app = dashboard.create_app()
    client = app.server.test_client()
    assert client.get("/").status_code == 200
    assert "period" in client.get("/_dash-layout").get_data(as_text=True)
    assert "content.children" in app.callback_map


def test_unavailable_source(monkeypatch):
    def offline():
        raise ValueError("No data returned for DDOG")

    monkeypatch.setattr(dashboard, "get_prices", offline)
    client = dashboard.create_app().server.test_client()
    assert "No data returned for DDOG" in client.get("/_dash-layout").get_data(
        as_text=True
    )


def test_empty_window(prices):
    assert (
        "no common observations" in dashboard.build_content(prices.iloc[:0], 1).children
    )


def test_incomplete_history_is_visible(prices):
    from src.data.provider import align_prices

    prices.loc["2026-03-30", "PLTR"] = float("nan")
    notice = dashboard.build_content(align_prices(prices), 12)[0].children
    assert "Incomplete dates removed from full download: 1" in notice
    assert "Shorter history" in notice


@pytest.mark.parametrize("months", [1, 3, 6, 12])
def test_period_callback(monkeypatch, prices, months):
    monkeypatch.setattr(dashboard, "get_prices", lambda: prices)
    client = dashboard.create_app().server.test_client()
    response = client.post(
        "/_dash-update-component",
        json={
            "output": "content.children",
            "outputs": {"id": "content", "property": "children"},
            "inputs": [{"id": "period", "property": "value", "value": months}],
            "changedPropIds": ["period.value"],
            "state": [],
        },
    )
    assert response.status_code == 200
    content = response.get_json()["response"]["content"]["children"]
    assert [len(chart["props"]["figure"]["data"]) for chart in content[2:]] == [3, 2, 3]
    rows = content[1]["props"]["children"][1]["props"]["children"]
    pltr = [cell["props"]["children"] for cell in rows[0]["props"]["children"]]
    expected = (
        ["+20.00%", "+15.00 pp"] if months in (1, 3) else ["+50.00%", "+33.33 pp"]
    )
    assert pltr == ["PLTR", *expected]
