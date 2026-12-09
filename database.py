
"""
POSync database access layer.

All database operations use the authenticated Supabase
client belonging to the currently logged-in user.
"""

from auth import get_supabase_client, current_user


def get_database_client():
    """Return the authenticated Supabase client."""
    user = current_user()

    if user is None:
        raise RuntimeError("Please log in before accessing the database.")

    return get_supabase_client()


def get_business_id():
    """Return the business ID of the logged-in user."""
    user = current_user()

    if user is None:
        raise RuntimeError("No authenticated POSync user found.")

    business_id = user.get("business_id")

    if not business_id:
        raise RuntimeError("Your account has no linked business.")

    return business_id


def check_database_connection():
    """Test database access using a read-only operation."""
    try:
        supabase = get_database_client()
        business_id = get_business_id()

        supabase.table("daily_reconciliations") \
            .select("id") \
            .eq("business_id", business_id) \
            .limit(1) \
            .execute()

        return True, "Database connection successful."

    except Exception as error:
        return False, str(error)


def get_daily_reconciliation(business_date):
    """Retrieve one non-archived daily reconciliation."""
    supabase = get_database_client()
    business_id = get_business_id()

    response = (
        supabase.table("daily_reconciliations")
        .select("*")
        .eq("business_id", business_id)
        .eq("business_date", str(business_date))
        .eq("is_archived", False)
        .limit(1)
        .execute()
    )

    records = response.data or []

    return records[0] if records else None


def get_daily_reconciliations():
    """Retrieve all non-archived daily records."""
    supabase = get_database_client()
    business_id = get_business_id()

    response = (
        supabase.table("daily_reconciliations")
        .select("*")
        .eq("business_id", business_id)
        .eq("is_archived", False)
        .order("business_date", desc=True)
        .execute()
    )

    return response.data or []


def create_daily_reconciliation(business_date):
    """Create a daily record or return the existing record."""
    supabase = get_database_client()
    user = current_user()
    business_id = get_business_id()

    business_date = str(business_date)

    existing = (
        supabase.table("daily_reconciliations")
        .select("*")
        .eq("business_id", business_id)
        .eq("business_date", business_date)
        .limit(1)
        .execute()
    )

    if existing.data:
        record = existing.data[0]

        if record.get("is_archived"):
            raise ValueError(
                "A record for this date has already been archived."
            )

        return record

    record_data = {
        "business_id": business_id,
        "business_date": business_date,
        "opening_cash": 0,
        "closing_cash": 0,
        "opening_pos_balances": {},
        "closing_pos_balances": {},
        "opening_capital_balances": {},
        "closing_capital_balances": {},
        "capital_inputs": {},
        "reconciliation_results": {},
        "status": "open",
        "is_archived": False,
        "created_by": user["id"],
        "updated_by": user["id"],
    }

    response = (
        supabase.table("daily_reconciliations")
        .insert(record_data)
        .execute()
    )

    if not response.data:
        raise RuntimeError(
            "The daily reconciliation was not returned after creation."
        )

    return response.data[0]


def get_or_create_daily_reconciliation(business_date):
    """Retrieve an existing record or create a new one."""
    return create_daily_reconciliation(business_date)
