from sqlalchemy.exc import IntegrityError


def _integrity_error_message(exc: IntegrityError) -> str:
    parts = [str(exc)]
    if exc.orig is not None:
        parts.append(str(exc.orig))
    return " | ".join(parts).lower()


def is_duplicate_email_error(exc: IntegrityError) -> bool:
    message = _integrity_error_message(exc)
    return (
        "unique constraint failed: users.email" in message
        or (
            "duplicate entry" in message
            and any(
                marker in message
                for marker in (
                    "users.email",
                    "for key 'email'",
                    'for key "email"',
                    "for key 'users.email'",
                    'for key "users.email"',
                )
            )
        )
    )


def is_duplicate_room_name_error(exc: IntegrityError) -> bool:
    message = _integrity_error_message(exc)
    return (
        "uq_rooms_owner_name" in message
        or "unique constraint failed: rooms.owner_id, rooms.name" in message
        or (
            "duplicate entry" in message
            and any(
                marker in message
                for marker in (
                    "uq_rooms_owner_name",
                    "rooms.owner_id",
                    "rooms.name",
                )
            )
        )
    )


def is_room_delete_conflict_error(exc: IntegrityError) -> bool:
    message = _integrity_error_message(exc)
    return (
        any(
            marker in message
            for marker in (
                "foreign key constraint failed",
                "a foreign key constraint failed",
                "cannot delete or update a parent row",
            )
        )
        or (
            "not null constraint failed:" in message
            and any(
                marker in message
                for marker in (
                    "contracts.room_id",
                    "invoices.room_id",
                    "meter_readings.room_id",
                )
            )
        )
    )


def is_active_contract_conflict_error(exc: IntegrityError) -> bool:
    message = _integrity_error_message(exc)
    return (
        "uq_contracts_active_room_id" in message
        or "unique constraint failed: contracts.active_room_id" in message
        or (
            "duplicate entry" in message
            and any(
                marker in message
                for marker in (
                    "uq_contracts_active_room_id",
                    "contracts.active_room_id",
                    "active_room_id",
                )
            )
        )
    )


def is_contract_delete_conflict_error(exc: IntegrityError) -> bool:
    message = _integrity_error_message(exc)
    return (
        any(
            marker in message
            for marker in (
                "foreign key constraint failed",
                "a foreign key constraint failed",
                "cannot delete or update a parent row",
            )
        )
        or (
            "not null constraint failed:" in message
            and any(
                marker in message
                for marker in (
                    "invoices.contract_id",
                    "meter_readings.contract_id",
                )
            )
        )
    )


def is_duplicate_meter_reading_error(exc: IntegrityError) -> bool:
    message = _integrity_error_message(exc)
    return (
        "uq_meter_readings_room_period" in message
        or (
            "unique constraint failed:"
            in message
            and "meter_readings.room_id" in message
            and "meter_readings.period_start" in message
            and "meter_readings.period_end" in message
        )
        or (
            "duplicate entry" in message
            and any(
                marker in message
                for marker in (
                    "uq_meter_readings_room_period",
                    "meter_readings.room_id",
                    "meter_readings.period_start",
                    "meter_readings.period_end",
                )
            )
        )
    )


def is_meter_reading_delete_conflict_error(exc: IntegrityError) -> bool:
    message = _integrity_error_message(exc)
    return (
        any(
            marker in message
            for marker in (
                "foreign key constraint failed",
                "a foreign key constraint failed",
                "cannot delete or update a parent row",
            )
        )
        or (
            "not null constraint failed:" in message
            and "invoices.meter_reading_id" in message
        )
    )


def is_duplicate_invoice_period_error(exc: IntegrityError) -> bool:
    message = _integrity_error_message(exc)
    return (
        "uq_invoices_room_period" in message
        or (
            "unique constraint failed:"
            in message
            and "invoices.room_id" in message
            and "invoices.period_start" in message
            and "invoices.period_end" in message
        )
        or (
            "duplicate entry" in message
            and any(
                marker in message
                for marker in (
                    "uq_invoices_room_period",
                    "invoices.room_id",
                    "invoices.period_start",
                    "invoices.period_end",
                )
            )
        )
    )
