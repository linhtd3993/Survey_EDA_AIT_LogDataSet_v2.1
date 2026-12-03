"""Contract constraints shared by record rejection and snapshot validation."""

from __future__ import annotations

import math

from duckdb import DuckDBPyConnection

from absg_data.infrastructure.database import fetch_required_row, ident, literal


def schema_conditions(prop: dict) -> list[str]:
    """Compile the same property constraints for record rejection and final checks."""
    name = ident(prop["name"])
    conditions = []
    if prop.get("required"):
        conditions.append(f"{name} IS NULL")
    if prop.get("enum"):
        conditions.append(
            f"({name} IS NOT NULL AND {name} NOT IN "
            f"({','.join(literal(x['value']) for x in prop['enum'])}))"
        )
    for option, value in prop.get("logicalTypeOptions", {}).items():
        if option == "pattern":
            conditions.append(
                f"({name} IS NOT NULL AND NOT regexp_full_match({name},{literal(value)}))"
            )
        elif option == "minimum":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("invalid_contract_minimum")
            if not math.isfinite(value):
                raise ValueError("invalid_contract_minimum")
            conditions.append(f"{name}<{value!r}")
    return conditions


def contract_checks(
    connection: DuckDBPyConnection, contract: dict, object_name: str
) -> dict[str, int]:
    obj = next(x for x in contract["schema"] if x["name"] == object_name)
    results: dict[str, int] = {}
    for prop in obj["properties"]:
        conditions = schema_conditions(prop)
        if conditions:
            results[f"schema.{object_name}.{prop['name']}"] = fetch_required_row(
                connection.execute(
                    f"SELECT count(*) FROM {ident(object_name)} WHERE {' OR '.join(conditions)}"
                )
            )[0]
    for rule in obj.get("quality", []):
        if rule["type"] == "sql":
            query = rule["query"].replace("{object}", ident(object_name))
        else:
            keys = ",".join(ident(x) for x in rule["arguments"]["properties"])
            query = (
                f"SELECT coalesce(sum(n-1),0)::BIGINT FROM (SELECT count(*) AS n "
                f"FROM {ident(object_name)} GROUP BY {keys} HAVING count(*)>1)"
            )
        count = fetch_required_row(connection.execute(query))[0]
        results[rule["id"]] = count
        if count != rule["mustBe"]:
            raise ValueError(f"quality_rule_failed:{rule['id']}")
    if any(results.values()):
        raise ValueError("contract_schema_failed")
    return results
