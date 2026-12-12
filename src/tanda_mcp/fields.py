"""Which staff fields may leave the server, and which never do."""

USER_FIELDS = frozenset(
    {
        "id",
        "name",
        "active",
        "department_ids",
        "report_department_id",
        "managed_department_ids",
        "employee_id",
        "employment_start_date",
        "employment_end_date",
        "time_zone",
        "platform_role_ids",
        # what roster and timesheet costing needs
        "employment_basis",
        "contracted_weekly_hours",
        "award_template_organisation_id",
        "award_tag_ids",
    }
)
WAGE_FIELDS = frozenset({"hourly_rate", "salary"})
QUALIFICATION_FIELDS = frozenset(
    {
        "id",
        "qualification_id",
        "enabled",
        "state_of_completion",
        "expires",
        "in_training",
        "attained",
    }
)
SENSITIVE = frozenset(
    {
        "passcode",
        "date_of_birth",
        "address",
        "emergency_contacts",
        "ssn",
        "kiwi_saver",
        "answered_questions",
        "custom_fields",
        "license_number",
        "platform",
        "platform_records",
    }
)
SENSITIVE_PREFIXES = ("bank_", "tax_", "super_fund", "visa", "onboarding")
