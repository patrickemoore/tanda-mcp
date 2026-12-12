# Changelog

What changed for users in each release. Release notes come from this file.

## Unreleased

- Container images now install dependencies from the lock file with hashes and pin their base
  images by digest.
- Docs: a disclaimer ([docs/disclaimer.md](docs/disclaimer.md)) and a cost breakdown for remote
  mode ([docs/cost.md](docs/cost.md)).

## 0.2.0 (2026-12-09)

- Staff records pass a field allowlist, and every response loses passcodes, dates of birth,
  addresses, emergency contacts and bank, tax, super, visa and onboarding details.
  `TANDA_USER_FIELDS` lets operators widen the staff fields; remote mode refuses the `financial`
  and `personal` scopes.
- New tools: `list_staff_names`, `get_user_qualifications`, `list_custom_events`,
  `get_sales_targets`, `get_schedule`, `get_shift`, `get_timesheet` and `get_leave_request`.
- Location and department filters, and names on rosters, shifts and timesheets.

## 0.1.1 (2026-12-09)

- Tool calls match Tanda's published API spec (availability, leave balances, clock-ins, empty
  rosters).
- The budget uses the billing account's currency.

## 0.1.0 (2026-12-09)

- First release: read-only Tanda tools over stdio, remote mode with OAuth sign-in through Tanda,
  a Claude Desktop extension, a container image and a Cloud Run deployment with a hard spending
  cap.
