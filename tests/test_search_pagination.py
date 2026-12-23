from unittest.mock import MagicMock, patch

import pytest

import slack_tools


@pytest.mark.parametrize(
    "metadata",
    [
        {"pagination": {"page": 2, "page_count": 3, "total_count": 45}},
        {"paging": {"page": 2, "pages": 3, "total": 45}},
        {"page": 2, "page_count": 3, "total": 45},
    ],
)
@patch("slack_tools._public_channels_only", return_value=False)
@patch("slack_tools._get_authenticated_client")
def test_search_reports_current_page_and_page_count(mock_auth, _public_only, metadata):
    client = MagicMock()
    mock_auth.return_value = (client, "U123", None)
    client.search_messages.return_value = {
        "ok": True,
        "messages": {"matches": [], **metadata},
    }

    result = slack_tools.search_messages("deploy", page=2)

    assert result["ok"] is True
    assert result["page"] == 2
    assert result["page_count"] == 3
    assert result["total"] == 45


@patch("slack_tools._public_channels_only", return_value=True)
@patch("slack_tools._get_authenticated_client")
def test_public_only_search_keeps_filtered_counts(mock_auth, _public_only):
    client = MagicMock()
    mock_auth.return_value = (client, "U123", None)
    client.search_messages.return_value = {
        "ok": True,
        "messages": {
            "matches": [{"channel": {"id": "C123", "name": "general"}, "text": "deploy"}],
            "pagination": {"page": 2, "page_count": 3, "total_count": 45},
            "total": 45,
        },
    }

    result = slack_tools.search_messages("deploy", page=2)

    assert result["ok"] is True
    assert result["page"] == result["page_count"] == result["total"] == 1
