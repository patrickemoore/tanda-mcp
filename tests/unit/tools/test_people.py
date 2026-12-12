"""People tools against the fake: no HR details ever come back."""

import pytest
from mcp import Client

from tests.conftest import call

pytestmark = pytest.mark.anyio
HR_KEYS = {
    "email",
    "passcode",
    "date_of_birth",
    "address",
    "bank_details",
    "tax_declaration",
    "super_fund",
}


async def test_who_am_i_drops_the_passcode(mcp_client: Client) -> None:
    me = await call(mcp_client, "who_am_i")
    assert me["organisation"] == "Example Cafe Pty Ltd"
    assert "passcode" not in me


async def test_list_users_returns_only_safe_fields(mcp_client: Client) -> None:
    users = await call(mcp_client, "list_users", {"page_size": 10})
    assert [u["id"] for u in users] == [1, 2, 3]
    assert not HR_KEYS & {k for u in users for k in u}
    assert "hourly_rate" not in users[0]


async def test_list_users_wages_on_request(mcp_client: Client) -> None:
    users = await call(mcp_client, "list_users", {"show_wages": True})
    assert users[0]["hourly_rate"] == 31.5


async def test_list_users_keeps_employment_basis_but_not_tax_details(mcp_client: Client) -> None:
    users = await call(mcp_client, "list_users", {"show_inactive": True})
    assert users[2]["employment_basis"] == "part_time"
    assert "tax_declaration" not in users[2]


@pytest.mark.parametrize(
    ("args", "expected"), [({"location_id": 101}, [3]), ({"department_id": 11}, [2])]
)
async def test_list_users_filters(
    mcp_client: Client, args: dict[str, int], expected: list[int]
) -> None:
    assert [u["id"] for u in await call(mcp_client, "list_users", args)] == expected


async def test_get_user(mcp_client: Client) -> None:
    assert await call(mcp_client, "get_user", {"user_id": 1}) == {
        "id": 1,
        "name": "Alex Sample",
        "department_ids": [10],
    }


async def test_operator_fields_come_back(
    mcp_client: Client, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TANDA_USER_FIELDS", "email")
    assert (await call(mcp_client, "get_user", {"user_id": 2}))["email"] == "j@example.com"


async def test_missing_user_is_a_readable_error(mcp_client: Client) -> None:
    result = await mcp_client.call_tool("get_user", {"user_id": 99})
    assert result.is_error
    assert "404" in result.content[0].text  # type: ignore[union-attr]


async def test_staff_names(mcp_client: Client) -> None:
    assert await call(mcp_client, "list_staff_names") == {
        "1": "Alex Sample",
        "2": "Jordan Test",
        "3": "Sam Placeholder",
    }
    assert await call(mcp_client, "list_staff_names", {"user_ids": [3]}) == {"3": "Sam Placeholder"}
    assert await call(mcp_client, "list_staff_names", {"department_id": 10}) == {
        "1": "Alex Sample",
        "2": "Jordan Test",
    }


async def test_user_qualifications_without_licence_numbers(mcp_client: Client) -> None:
    quals = await call(mcp_client, "get_user_qualifications", {"user_id": 2})
    assert quals == [{"id": 8, "qualification_id": 5, "expires": "2027-01-01"}]
    assert await call(mcp_client, "get_user_qualifications", {"user_id": 1}) == []


async def test_no_hr_values_in_raw_text(mcp_client: Client) -> None:
    text = (await mcp_client.call_tool("list_users", {})).content[0].text  # type: ignore[union-attr]
    assert not [v for v in ("1234", "1990-01-01", "000-000", "Example St") if v in text]
