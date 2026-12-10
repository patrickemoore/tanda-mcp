# Tools

Every tool sends one or more `GET` requests to the Tanda API v2 and returns Tanda's JSON, with one
change: staff HR details are filtered out (see [Privacy](#privacy)). Dates are `YYYY-MM-DD`. Lists of
user ids are optional (except for leave balances, where Tanda needs at least one); leave them out to
get everyone the token can see. `get_roster` returns `null` when no roster covers that day (Tanda
answers `204`). Tanda caps `list_schedules` at 7 days and `list_availability` without `user_ids` at
31 days.

`location_id` on shifts and timesheets means staff whose home location is that site (Tanda's
`report_location_id`); on users, schedules and departments it is Tanda's own `location_id`.
`department_id` is filtered by the server, because Tanda has no such parameter. `include_names`
(on by default) adds user, team and location names to each row. `show_costs` and `show_wages` only
return data when the token has the `cost` scope.

| Tool | Tanda endpoint | Likely scope |
| --- | --- | --- |
| `who_am_i` | `GET /users/me` | `me` |
| `list_users` (`location_id`, `department_id`, `show_inactive`, `page`, `page_size`, `show_wages`) | `GET /users` | `user` (`cost` for wages) |
| `get_user` (`user_id`) | `GET /users/{id}` | `user` |
| `list_staff_names` (`user_ids`, `location_id`, `department_id`) | `GET /users?show_inactive=true` | `user` |
| `get_user_qualifications` (`user_id`) | `GET /users/{id}` | `user`, `qualifications` |
| `list_departments` (`location_id`) | `GET /departments` | `department` |
| `list_locations` | `GET /locations` | `department` |
| `list_qualifications` | `GET /qualifications` | `qualifications` |
| `list_custom_events` (`from_date`, `to_date`) | `GET /custom_events` | `roster` |
| `get_sales_targets` (`day`, `period`, `location_id`, `department_id`) | `GET /rosters/sales_targets/{period}/{date}` | `roster` |
| `get_roster` (`day`, `show_costs`) | `GET /rosters/on/{date}` | `roster` |
| `list_schedules` (`from_date`, `to_date`, `user_ids`, `location_id`, `department_id`, `include_names`, `show_costs`) | `GET /schedules` | `roster` |
| `get_schedule` (`schedule_id`, `include_names`) | `GET /schedules/{id}` | `roster` |
| `list_availability` (`from_date`, `to_date`, `user_ids`) | `GET /availability/effective` | `unavailability` |
| `list_shifts` (`from_date`, `to_date`, `user_ids`, `location_id`, `department_id`, `include_names`, `show_costs`) | `GET /shifts` | `timesheet` |
| `get_shift` (`shift_id`, `show_costs`) | `GET /shifts/{id}` | `timesheet` |
| `list_clockins` (`from_date`, `to_date`, `user_id` or `device_id`) | `GET /clockins` | `device` |
| `get_timesheets` (`day`, `user_id`, `location_id`, `approved_only`, `show_costs`) | `GET /timesheets/on/{date}` or `/timesheets/for/{user_id}/on/{date}` | `timesheet` |
| `get_timesheet` (`timesheet_id`, `show_costs`) | `GET /timesheets/{id}` | `timesheet` |
| `list_leave` (`from_date`, `to_date`, `user_ids`, `status`) | `GET /leave` | `leave` |
| `get_leave_request` (`leave_id`) | `GET /leave/{id}` | `leave` |
| `list_leave_balances` (`user_ids`, required) | `GET /leave_balances` | `leave` |
| `search` (`query`) | users, departments, locations | as above |
| `fetch` (`id`) | one user, department or location | as above |
| `get_endpoint` (`path`, `params`) | any `GET /api/v2/{path}` | depends |

## Privacy

Staff records carry only `id`, `name`, `active`, department ids, `employee_id`, employment dates,
`time_zone`, `platform_role_ids`, and what roster costing needs: `employment_basis` (full time, part
time or casual), `contracted_weekly_hours` and award ids (`hourly_rate` and `salary` with `show_wages`). Passcodes, dates of birth, addresses, contact details, emergency
contacts, bank, tax, super, visa and onboarding details, and qualification licence numbers never
leave the server. Operators can add fields such as `email` or `phone` with `TANDA_USER_FIELDS`; the
model cannot. Full list in [security.md](security.md).

## Scopes

The scope column comes from the `security` entry of each endpoint in Tanda's published OpenAPI spec
([docs](https://my.tanda.co/api/v2/documentation), checked 2026-12-09). It has not yet been confirmed on
a live account; see [verification.md](verification.md). If a tool returns `403 (the token is missing a scope this
call needs)`, add the scope Tanda's docs list for that endpoint. Tanda tokens can't be edited, so
make a new token with the extra scope and delete the old one.

A sensible read-only starting set: `me user department roster timesheet leave unavailability
qualifications device`. Add `cost` only if you want pay rates and costs. Never add `financial`
(bank, tax and super details) or `personal`; remote mode refuses to start with them.

## search and fetch

ChatGPT connectors and deep-research style clients look for a `search` tool that returns
`{"results": [{"id", "title", "url"}]}` and a `fetch` tool that returns one document. Here `search`
matches names of staff, departments and locations (three API calls), and ids look like `user:123`.
The `url` is the API URL of the record, because Tanda's web app URLs are not part of its public API.

## get_endpoint

For anything else in the v2 API (awards, leave types, and so on). Paths under `users` get the
staff filter; endpoints that exist for personal or payroll details are refused. The path must be
plain: lowercase segments of letters, digits, `_`, `-` and `:`. No `..`, query strings or absolute
URLs, so it can only reach the configured Tanda API root. It is still `GET` only.
