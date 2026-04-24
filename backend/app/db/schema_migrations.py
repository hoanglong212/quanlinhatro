from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine


def _column_names(engine: Engine, table_name: str) -> set[str]:
    return {column["name"] for column in inspect(engine).get_columns(table_name)}


def _index_names(engine: Engine, table_name: str) -> set[str]:
    return {index["name"] for index in inspect(engine).get_indexes(table_name)}


def _foreign_key_names(engine: Engine, table_name: str) -> set[str]:
    return {foreign_key["name"] for foreign_key in inspect(engine).get_foreign_keys(table_name)}


def _execute_if_missing_column(
    engine: Engine,
    *,
    table_name: str,
    column_name: str,
    statement: str,
) -> None:
    if column_name in _column_names(engine, table_name):
        return

    with engine.begin() as connection:
        connection.execute(text(statement))


def _execute_if_missing_index(
    engine: Engine,
    *,
    table_name: str,
    index_name: str,
    statement: str,
) -> None:
    if index_name in _index_names(engine, table_name):
        return

    with engine.begin() as connection:
        connection.execute(text(statement))


def _execute_if_missing_foreign_key(
    engine: Engine,
    *,
    table_name: str,
    foreign_key_name: str,
    statement: str,
) -> None:
    if foreign_key_name in _foreign_key_names(engine, table_name):
        return

    with engine.begin() as connection:
        connection.execute(text(statement))


def run_startup_schema_migrations(engine: Engine) -> None:
    if engine.dialect.name != "mysql":
        return

    _execute_if_missing_column(
        engine,
        table_name="contracts",
        column_name="tenant_id",
        statement="ALTER TABLE contracts ADD COLUMN tenant_id INT NULL AFTER room_id",
    )
    _execute_if_missing_index(
        engine,
        table_name="contracts",
        index_name="ix_contracts_tenant_id",
        statement="CREATE INDEX ix_contracts_tenant_id ON contracts (tenant_id)",
    )
    _execute_if_missing_foreign_key(
        engine,
        table_name="contracts",
        foreign_key_name="fk_contracts_tenant_id_users",
        statement=(
            "ALTER TABLE contracts ADD CONSTRAINT fk_contracts_tenant_id_users "
            "FOREIGN KEY (tenant_id) REFERENCES users(id)"
        ),
    )

    with engine.begin() as connection:
        connection.execute(
            text(
                "UPDATE contracts c "
                "JOIN users u ON u.role = 'tenant' "
                "AND (u.email = c.tenant_email OR u.phone = c.tenant_phone OR u.full_name = c.tenant_name) "
                "SET c.tenant_id = u.id "
                "WHERE c.tenant_id IS NULL"
            )
        )
        connection.execute(text("ALTER TABLE contracts MODIFY tenant_phone VARCHAR(32) NULL"))

    _execute_if_missing_column(
        engine,
        table_name="invoices",
        column_name="tenant_id_snapshot",
        statement="ALTER TABLE invoices ADD COLUMN tenant_id_snapshot INT NULL AFTER paid_at",
    )
    _execute_if_missing_index(
        engine,
        table_name="invoices",
        index_name="ix_invoices_tenant_id_snapshot",
        statement="CREATE INDEX ix_invoices_tenant_id_snapshot ON invoices (tenant_id_snapshot)",
    )
    _execute_if_missing_foreign_key(
        engine,
        table_name="invoices",
        foreign_key_name="fk_invoices_tenant_id_snapshot_users",
        statement=(
            "ALTER TABLE invoices ADD CONSTRAINT fk_invoices_tenant_id_snapshot_users "
            "FOREIGN KEY (tenant_id_snapshot) REFERENCES users(id)"
        ),
    )

    with engine.begin() as connection:
        connection.execute(
            text(
                "UPDATE invoices i "
                "JOIN contracts c ON c.id = i.contract_id "
                "SET i.tenant_id_snapshot = c.tenant_id "
                "WHERE i.tenant_id_snapshot IS NULL AND c.tenant_id IS NOT NULL"
            )
        )
