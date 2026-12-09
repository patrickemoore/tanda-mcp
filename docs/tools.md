# Tools

Every tool sends one or more `GET` requests to the Tanda API v2 and returns Tanda's JSON unchanged,
so the model sees exactly what Tanda sent. Dates are `YYYY-MM-DD`. Lists of user ids are optional;
leave them out to get everyone the token can see.

| Tool | Tanda endpoint | Likely scope |
| --- | --- | --- |
| `who_am_i` | `GET /users/me` | `me` |
| `list_users` (`page`, `page_size`, `show_wages`) | `GET /users` | `user` (`cost` for wages) |
| `get_user` (`user_id`) | `GET /users/{id}` | `user` |
| `list_departments` | `GET /departments` | `department` |
| `list_locations` | `GET /locations` | `department` |
| `list_qualifications` | `GET /qualifications` | `qualifications` |
| `get_roster` (`day`) | `GET /rosters/on/{date}` | `roster` |
| `list_schedules` (`from_date`, `to_date`, `user_ids`) | `GET /schedules` | `roster` |
| `list_unavailability` (`from_date`, `to_date`, `user_ids`) | `GET /unavailability` | `unavailability` |
| `list_shifts` (`from_date`, `to_date`, `user_ids`) | `GET /shifts` | `timesheet` |
| `get_timesheets` (`day`) | `GET /timesheets/on/{date}` | `timesheet` |
| `list_clockins` (`from_date`, `to_date`, `user_id`) | `GET /clockins` | `device` |
| `list_leave` (`from_date`, `to_date`, `user_ids`) | `GET /leave` | `leave` |
| `list_leave_balances` (`user_ids`) | `GET /leave_balances` | `leave` |
| `search` (`query`) | users, departments, locations | as above |
| `fetch` (`id`) | one user, department or location | as above |
| `get_endpoint` (`path`, `params`) | any `GET /api/v2/{path}` | depends |

## Scopes

The scope column is our best reading of the
[Tanda API documentation](https://my.tanda.co/api/v2/documentation); it has not yet been checked
against every endpoint on a live account. If a tool returns `403 (the token is missing a scope this
call needs)`, add the scope Tanda's docs list for that endpoint. Tanda tokens can't be edited, so
make a new token with the extra scope and delete the old one.

A sensible read-only starting set: `me user department roster timesheet leave unavailability
qualifications device`. Add `cost` only if you want pay rates and costs.

## search and fetch

ChatGPT connectors and deep-research style clients look for a `search` tool that returns
`{"results": [{"id", "title", "url"}]}` and a `fetch` tool that returns one document. Here `search`
matches names of staff, departments and locations (three API calls), and ids look like `user:123`.
The `url` is the API URL of the record, because Tanda's web app URLs are not part of its public API.

## get_endpoint

For anything else in the v2 API (awards, leave types, platform objects, and so on). The path must be
plain: lowercase segments of letters, digits, `_`, `-` and `:`. No `..`, query strings or absolute
URLs, so it can only reach the configured Tanda API root. It is still `GET` only.
