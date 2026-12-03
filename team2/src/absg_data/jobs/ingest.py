"""Bounded batch execution for research partitions and independent system event snapshots.

A run reads one declared resource, processes its in-scope records in bounded batches, writes
one Parquet part per batch and output role, and checkpoints each batch so an interrupted run
can resume. Checks that span the whole snapshot (identifier uniqueness, quality SQL,
reconciliation, cross-validation boundaries) run over all written parts before publication.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import math
import shutil
import tempfile
import uuid
from pathlib import Path
from typing import Any, Literal

from duckdb import DuckDBPyConnection

from absg_data.infrastructure.database import (
    DEFAULT_MEMORY,
    DEFAULT_THREADS,
    connect,
    fetch_required_row,
    ident,
    literal,
)
from absg_data.ingestion.mapping import (
    SQL_TYPES,
    compile_events,
    key_from_environment,
    manifest_resource,
)
from absg_data.ingestion.readers import load_inventory, load_resource
from absg_data.ingestion.specifications import SourceSpec, load_source_spec
from absg_data.ingestion.validation import contract_checks
from absg_data.ingestion.validation import schema_conditions as _schema_conditions
from absg_data.research import annotations as labels
from absg_data.research.specifications import SPLIT_RULES, ResearchSpec, load_research_spec
from absg_data.research.splitting import (
    config_hash,
    half_up,
    measure_split,
    scope_sql,
    side_sql,
    time_sql,
)
from absg_data.storage.files import atomic_json, compact, resource_reference, sha256, writer_lock
from absg_data.storage.layout import STORAGE_DOCUMENT_VERSION, Layout
from absg_data.storage.provenance import (
    archive_code,
    document_commit_status,
    package_root,
    runtime_fingerprint,
    utc_now,
)
from absg_data.storage.snapshots import (
    publish_pointer,
    publish_resource_pointer,
    validate_component,
)

# DLQ holds rare malformed records; a larger share means the mapping, not the data, is wrong.
MAX_REJECTED_FRACTION = 0.01
DEFAULT_BATCH_ROWS = 20_000_000
# Output size of the first batch is extrapolated from this many rows.
SIZE_SAMPLE_ROWS = 100_000
SIZE_SAFETY_FACTOR = 1.25
PARQUET_OPTIONS = "FORMAT parquet,COMPRESSION zstd,COMPRESSION_LEVEL 9,ROW_GROUP_SIZE 122880"
PARTITIONS = ("development", "holdout")
# Inventory identity is per artifact (fingerprint, ordinal), so it needs the mapping version
# that declares it; an older mapping must not silently change its event identity.
INVENTORY_MAPPING_SPEC = "0.4.0"


def log_event(event: str, **values: Any) -> None:
    print(json.dumps({"time": utc_now(), "event": event, **values}), flush=True)


def error_code(error: BaseException) -> str:
    """Only short codes raised by this package are safe to persist; engine text may hold data."""
    text = str(error)
    if isinstance(error, (ValueError, RuntimeError)) and len(text) < 120 and " " not in text:
        return text
    return "engine_or_io_failure"


def _source_fingerprint(
    layout: Layout, declaration: SourceSpec, csv_path: Path | None, cache: Path | None
) -> tuple[Path | list[Path], dict, dict | None, dict | None]:
    """Verify the declared artifact and, when used, the cache derived from it."""
    expected = manifest_resource(declaration.source_manifest, declaration.resource)
    if "artifacts" in expected:
        if declaration.mapping["mapping_spec_version"] != INVENTORY_MAPPING_SPEC:
            raise ValueError("inventory_requires_mapping_v040")
        if csv_path or cache or "path" in expected:
            raise ValueError("ambiguous_inventory_input")
        inventory = expected["artifacts"]
        if not isinstance(inventory, list) or not inventory:
            raise ValueError("input_inventory_invalid")
        paths, references = [], []
        for artifact in inventory:
            path = (layout.inputs / artifact["path"]).resolve()
            if not path.is_relative_to(layout.inputs):
                raise ValueError("input_outside_input_root")
            reference = resource_reference(layout.inputs, path)
            if (
                reference["sha256"] != artifact["sha256"]
                or reference["size_bytes"] != artifact["size_bytes"]
            ):
                raise ValueError("source_fingerprint_mismatch")
            paths.append(path)
            references.append(reference)
        if len(paths) != len(set(paths)) or len({r["sha256"] for r in references}) != len(paths):
            raise ValueError("duplicate_input_artifact")
        digest = hashlib.sha256(compact(references).encode("utf-8")).hexdigest()
        return (
            paths,
            {"resource": declaration.resource, "sha256": digest, "artifacts": references},
            None,
            None,
        )
    source = csv_path or layout.inputs / expected["path"]
    actual_sha = sha256(source)
    if actual_sha != expected["sha256"] or source.stat().st_size != expected["size_bytes"]:
        raise ValueError("source_fingerprint_mismatch")
    input_ref = {
        "resource": declaration.resource,
        "path": source.resolve().relative_to(layout.inputs).as_posix(),
        "sha256": actual_sha,
        "size_bytes": source.stat().st_size,
    }
    cache_meta = cache_ref = None
    if cache:
        cache_meta = json.loads(
            cache.with_name(cache.stem + ".meta.json").read_text(encoding="utf-8")
        )
        if (
            cache_meta["fingerprint"]["sha256"] != actual_sha
            or cache_meta["fingerprint"]["columns"] != declaration.mapping["source"]["columns"]
            or cache_meta.get("rejected_count")
        ):
            raise ValueError("cache_provenance_invalid")
        cache_ref = resource_reference(layout.inputs, cache)
    return source, input_ref, cache_ref, cache_meta


def _attach_cache(connection: DuckDBPyConnection, declaration: SourceSpec, cache: Path) -> None:
    """Expose a verified Parquet cache, which already carries `rn`, as `source_rows`."""
    columns = declaration.mapping["source"]["columns"]
    described = [
        row[0]
        for row in connection.execute(
            f"DESCRIBE SELECT * FROM read_parquet({literal(str(cache))})"
        ).fetchall()
    ]
    if described != ["rn", *columns]:
        raise ValueError("cache_schema_invalid")
    connection.execute(
        f"CREATE VIEW source_rows AS SELECT * FROM read_parquet({literal(str(cache))})"
    )


def _prepare_source(
    connection: DuckDBPyConnection,
    layout: Layout,
    declaration: SourceSpec,
    source: Path | list[Path],
    cache: Path | None,
    cache_meta: dict | None,
    limit: int | None,
    input_reference: dict,
) -> tuple[dict, list[dict], list[dict], int]:
    """Expose source rows, label resources and scoped rows; the split is measured on the whole
    source, never on a sample."""
    if isinstance(source, list):
        references = input_reference["artifacts"]
        rejected = load_inventory(
            connection,
            source,
            references,
            declaration.mapping["source"]["reader"],
            declaration.mapping["source"]["columns"],
        )
        if rejected:
            raise ValueError("malformed_source_record")
    elif cache is None:
        # Materialize once: the reader's reject table is only complete after a full read.
        mapping_source = declaration.mapping["source"]
        rejected = load_resource(
            connection,
            "source_rows",
            source,
            mapping_source["reader"],
            mapping_source["columns"],
            "reader_rejects",
        )
        if rejected:
            raise ValueError("malformed_source_record")
    else:
        _attach_cache(connection, declaration, cache)
        total = fetch_required_row(connection.execute("SELECT count(*) FROM source_rows"))[0]
        if cache_meta is not None and total != cache_meta["rows"]:
            raise ValueError("cache_count_invalid")
    if not isinstance(declaration, ResearchSpec):
        connection.execute(
            "CREATE VIEW scoped_rows AS SELECT * FROM source_rows"
            + (f" WHERE rn<={int(limit)}" if limit else "")
        )
        scoped = fetch_required_row(connection.execute("SELECT count(*) FROM scoped_rows"))[0]
        return {}, [], [], scoped
    label_refs = labels.register_label_resources(connection, layout, declaration)
    config = declaration.split_config
    label_relation = (
        labels.label_relation_name(config["label"]["resource"])
        if config["label"]["kind"] == "resource"
        else None
    )
    measured = measure_split(connection, "source_rows", config, label_relation)
    time = time_sql(ident(config["time_field"]), config["time_format"])
    connection.execute(
        "CREATE VIEW scoped_rows AS SELECT * FROM source_rows WHERE "
        + scope_sql(config, measured, time)
        + (f" AND rn<={int(limit)}" if limit else "")
    )
    imports = labels.match_external_labels(connection, declaration)
    for item in imports:
        item["targets_out_of_scope"] = fetch_required_row(
            connection.execute(
                f"SELECT count(*) FROM {labels.EXTERNAL_TARGETS} x WHERE x.label_id=? AND NOT "
                "EXISTS (SELECT 1 FROM scoped_rows s WHERE s.rn=x.event_rn)",
                [item["label_id"]],
            )
        )[0]
    scoped = fetch_required_row(connection.execute("SELECT count(*) FROM scoped_rows"))[0]
    log_event("split_measured", N=measured["N"], N_r=measured["N_r"], scoped=scoped)
    return measured, label_refs, imports, scoped


def _batch_ranges(connection: DuckDBPyConnection, batch_rows: int) -> list[tuple[int, int]]:
    low, high = fetch_required_row(connection.execute("SELECT min(rn),max(rn) FROM scoped_rows"))
    if low is None:
        return []
    return [
        (start, min(start + batch_rows - 1, high)) for start in range(low, high + 1, batch_rows)
    ]


def _transform_batch(
    connection: DuckDBPyConnection,
    declaration: SourceSpec,
    measured: dict,
    compiled: tuple[str, str],
    rows: tuple[int, int],
) -> None:
    """Build `transformed` for one batch and move schema-invalid records to DLQ."""
    fields, errors = compiled
    partition = "'events'"
    if isinstance(declaration, ResearchSpec):
        config = declaration.split_config
        time = time_sql(ident(config["time_field"]), config["time_format"])
        partition = side_sql(config, measured, time)
    connection.execute(
        f"CREATE OR REPLACE TABLE transformed AS SELECT {fields},rn AS _order,"
        f"{partition} AS _partition,{errors} AS _error "
        f"FROM scoped_rows WHERE rn BETWEEN {int(rows[0])} AND {int(rows[1])}"
    )
    properties = declaration.event_contract["schema"][0]["properties"]
    conditions = [condition for prop in properties for condition in _schema_conditions(prop)]
    if conditions:
        connection.execute(
            f"UPDATE transformed SET _error='schema_invalid_record' WHERE "
            f"_error IS NULL AND ({' OR '.join(conditions)})"
        )
    string_fields = [ident(p["name"]) for p in properties if p["logicalType"] == "string"]
    for pattern in declaration.policy["secret_detection"]["value_patterns"]:
        sql_pattern = literal("(?i)" + pattern)
        if fetch_required_row(
            connection.execute(
                "SELECT count(*) FROM transformed WHERE _error IS NULL AND ("
                + " OR ".join(f"regexp_matches({x},{sql_pattern})" for x in string_fields)
                + ")"
            )
        )[0]:
            raise ValueError("secret_value_in_output")


def _output_queries(declaration: SourceSpec, partition: str) -> dict[str, str]:
    event_names = ",".join(
        ident(p["name"]) for p in declaration.event_contract["schema"][0]["properties"]
    )
    result = {
        "standardized": (
            f"SELECT {event_names} FROM transformed "
            f"WHERE _error IS NULL AND _partition={literal(partition)} ORDER BY _order"
        ),
        "dlq": (
            "SELECT raw_ref AS reference,_error AS error_code FROM transformed "
            f"WHERE _error IS NOT NULL AND _partition={literal(partition)} ORDER BY _order"
        ),
    }
    if isinstance(declaration, ResearchSpec):
        label_names = ",".join(
            ident(p["name"]) for p in declaration.label_contract["schema"][0]["properties"]
        )
        result["annotations"] = (
            f"SELECT {label_names} FROM labels_stage WHERE _partition={literal(partition)} "
            "ORDER BY target_key,label_id"
        )
    return result


def _estimated_batch_bytes(
    connection: DuckDBPyConnection, declaration: SourceSpec, scratch: Path
) -> int:
    """Size of the current batch's outputs, extrapolated from a sample with production settings."""
    estimate = 0
    for partition in PARTITIONS if isinstance(declaration, ResearchSpec) else ("events",):
        for role, query in _output_queries(declaration, partition).items():
            total = fetch_required_row(connection.execute(f"SELECT count(*) FROM ({query})"))[0]
            if not total:
                continue
            sampled = min(total, SIZE_SAMPLE_ROWS)
            sample = scratch / f"size-{partition}-{role}.parquet"
            connection.execute(
                f"COPY ({query} LIMIT {sampled}) TO {literal(str(sample))} ({PARQUET_OPTIONS})"
            )
            estimate += math.ceil(sample.stat().st_size / sampled * total)
            sample.unlink()
    return estimate


def _write_batch(
    connection: DuckDBPyConnection,
    layout: Layout,
    declaration: SourceSpec,
    run_id: str,
    index: int,
) -> list[dict]:
    artifacts = []
    for partition in PARTITIONS if isinstance(declaration, ResearchSpec) else ("events",):
        relative = (
            f"{partition}/{declaration.source_id}/snapshots/{run_id}"
            if isinstance(declaration, ResearchSpec)
            else f"events/{declaration.source_id}/{declaration.resource}/snapshots/{run_id}"
        )
        folder = layout.output_path(relative)
        for role, query in _output_queries(declaration, partition).items():
            destination = folder / role / f"part-{index:05d}.parquet"
            destination.parent.mkdir(parents=True, exist_ok=True)
            connection.execute(f"COPY ({query}) TO {literal(str(destination))} ({PARQUET_OPTIONS})")
            records = fetch_required_row(
                connection.execute(
                    f"SELECT count(*) FROM read_parquet({literal(str(destination))})"
                )
            )[0]
            artifacts.append(
                {
                    "role": role,
                    "partition": partition,
                    "batch": index,
                    "records": records,
                    **resource_reference(layout.outputs, destination),
                }
            )
    return artifacts


def _checkpoint_valid(layout: Layout, checkpoint: dict) -> bool:
    for artifact in checkpoint["artifacts"]:
        path = layout.output_path(artifact["path"])
        if not path.is_file() or sha256(path) != artifact["sha256"]:
            return False
    return True


def _run_batch(
    connection: DuckDBPyConnection,
    layout: Layout,
    declaration: SourceSpec,
    measured: dict,
    compiled: tuple[str, str],
    run_id: str,
    index: int,
    rows: tuple[int, int],
    work_dir: Path,
    remaining_rows: int,
    bytes_per_row: float | None,
    rejected_allowance: float,
) -> dict:
    """Transform, gate and write one batch; every gate is checked before anything is written."""
    _transform_batch(connection, declaration, measured, compiled, rows)
    batch_records, accepted, rejected = fetch_required_row(
        connection.execute(
            "SELECT count(*),count(*) FILTER (WHERE _error IS NULL),"
            "count(*) FILTER (WHERE _error IS NOT NULL) FROM transformed"
        )
    )
    if rejected > rejected_allowance:
        raise ValueError("rejected_fraction_exceeded")
    lost = []
    if isinstance(declaration, ResearchSpec):
        labels.stage_annotations(connection, declaration)
        lost = labels.lost_labels(connection, declaration)
    if any(item["evidence"] for item in lost):
        raise ValueError("evidence_label_lost_to_dlq")
    if bytes_per_row is None and batch_records:
        bytes_per_row = _estimated_batch_bytes(connection, declaration, work_dir) / batch_records
    required = math.ceil((bytes_per_row or 0) * remaining_rows * SIZE_SAFETY_FACTOR)
    if shutil.disk_usage(layout.outputs).free < required:
        raise ValueError("insufficient_output_space")
    artifacts = _write_batch(connection, layout, declaration, run_id, index)
    return {
        "batch": index,
        "rows": list(rows),
        "records": batch_records,
        "accepted_records": accepted,
        "rejected_records": rejected,
        "labels_lost_with_rejected_events": lost,
        "required_output_bytes": required,
        "artifacts": artifacts,
    }


def _plan(
    declaration: SourceSpec,
    input_ref: dict,
    label_refs: list[dict],
    measured: dict,
    key_version: str,
    key: bytes,
    options: dict,
    project: Path,
) -> dict:
    """Everything that must be identical for checkpoints of an earlier attempt to be reused."""
    return {
        "source_id": declaration.source_id,
        "resource": declaration.resource,
        "mapping": compact(declaration.mapping),
        "specifications_sha256": hashlib.sha256(
            compact(
                [
                    declaration.event_contract,
                    declaration.label_contract if isinstance(declaration, ResearchSpec) else None,
                    declaration.policy,
                    declaration.registry if isinstance(declaration, ResearchSpec) else None,
                    declaration.source_manifest,
                ]
            ).encode("utf-8")
        ).hexdigest(),
        "code_sha256": {
            p.relative_to(package_root()).as_posix(): sha256(p)
            for p in sorted(package_root().rglob("*.py"))
        },
        "runtime": runtime_fingerprint(project),
        "versions": [
            declaration.event_contract["version"],
            declaration.label_contract["version"]
            if isinstance(declaration, ResearchSpec)
            else None,
            declaration.registry["registry_version"]
            if isinstance(declaration, ResearchSpec)
            else None,
            declaration.policy["policy_version"],
        ],
        "input_sha256": input_ref["sha256"],
        "label_sha256": sorted(x["sha256"] for x in label_refs),
        "rule_sha256": config_hash(declaration.split_config)
        if isinstance(declaration, ResearchSpec)
        else None,
        "T": measured.get("T"),
        "T_end": measured.get("T_end"),
        "key_version": key_version,
        # Domain-separated key check; no key material is written to the plan.
        "key_check": hmac.new(key, b"ABSG/resume-key-check/v1", hashlib.sha256).hexdigest(),
        **options,
    }


def _open_run(layout: Layout, run_id: str, plan: dict, resume: bool) -> tuple[Path, list[dict]]:
    run_folder = layout.outputs / "runs" / run_id
    plan_path = run_folder / "plan.json"
    if run_folder.exists():
        if not resume or not plan_path.is_file():
            raise ValueError("run_already_exists")
        failure_path = run_folder / "failure.json"
        if failure_path.is_file():
            failure = json.loads(failure_path.read_text(encoding="utf-8"))
            if failure.get("error_code") == "input_changed_during_run":
                # Batches from a potentially mixed input are never eligible for reuse.
                raise ValueError("resume_input_integrity_failed")
        if json.loads(plan_path.read_text(encoding="utf-8")) != plan:
            raise ValueError("resume_plan_mismatch")
        if (run_folder / "manifest.json").exists():
            raise ValueError("run_already_complete")
        code_refs = json.loads((run_folder / "code.json").read_text(encoding="utf-8"))
        for ref in code_refs:
            if sha256(layout.output_path(ref["path"])) != ref["sha256"]:
                raise ValueError("resume_archived_code_changed")
        return run_folder, code_refs
    run_folder.mkdir(parents=True)
    code_refs = archive_code(layout.outputs, run_folder)
    atomic_json(run_folder / "code.json", code_refs)
    atomic_json(plan_path, plan)
    return run_folder, code_refs


def _part_relation(artifacts: list[dict], layout: Layout, role: str) -> str | None:
    paths = [
        str(layout.output_path(a["path"])) for a in artifacts if a["role"] == role and a["records"]
    ]
    if not paths:
        return None
    return "read_parquet([" + ",".join(literal(p) for p in paths) + "])"


def _empty_relation(properties: list[dict]) -> str:
    columns = ",".join(
        f"CAST(NULL AS {SQL_TYPES[p['logicalType']]}) AS {ident(p['name'])}" for p in properties
    )
    return f"(SELECT {columns} WHERE false)"


def _snapshot_checks(
    connection: DuckDBPyConnection,
    layout: Layout,
    declaration: SourceSpec,
    artifacts: list[dict],
) -> dict[str, int]:
    """Contract and quality checks over the whole snapshot, across every batch part."""
    events = _part_relation(artifacts, layout, "standardized")
    if events is None:
        raise ValueError("no_accepted_events")
    connection.execute(f"CREATE OR REPLACE VIEW account_events AS SELECT * FROM {events}")
    checks = contract_checks(connection, declaration.event_contract, "account_events")
    if not isinstance(declaration, ResearchSpec):
        return checks
    label_schema = declaration.label_contract["schema"]
    annotations = _part_relation(artifacts, layout, "annotations")
    connection.execute(
        "CREATE OR REPLACE VIEW dataset_labels AS SELECT * FROM "
        + (annotations or _empty_relation(label_schema[0]["properties"]))
    )
    connection.execute(
        "CREATE OR REPLACE VIEW dataset_label_links AS SELECT * FROM "
        + _empty_relation(label_schema[1]["properties"])
    )
    for obj in label_schema:
        checks.update(contract_checks(connection, declaration.label_contract, obj["name"]))
    return checks


def _iso(value: Any) -> Any:
    return value.isoformat() if hasattr(value, "isoformat") else value


def _development_cv_boundaries(
    connection: DuckDBPyConnection,
    layout: Layout,
    declaration: SourceSpec,
    artifacts: list[dict],
) -> list[Any]:
    """Block boundaries of holdout_rules 2.3 over accepted development events, in source order."""
    if not isinstance(declaration, ResearchSpec):
        raise ValueError("research_snapshot_required")
    development = [
        a for a in artifacts if a["partition"] == "development" and a["role"] == "standardized"
    ]
    relation = _part_relation(development, layout, "standardized")
    if relation is None:
        return [None] * 5
    total = sum(a["records"] for a in development)
    ranks = [max(1, half_up(total, j, 6)) for j in range(1, 6)]
    time = time_sql("source_event_time", declaration.split_config["time_format"])
    rows = dict(
        connection.execute(
            f"SELECT position, ts FROM (SELECT {time} AS ts, row_number() OVER (ORDER BY "
            f"{time}, CAST(split_part(raw_ref, ':', 2) AS BIGINT)) AS position FROM {relation}) "
            f"WHERE position IN ({','.join(str(r) for r in ranks)})"
        ).fetchall()
    )
    return [_iso(rows.get(rank)) for rank in ranks]


def _totals(batches: list[dict], scoped: int, partitions: tuple[str, ...] = PARTITIONS) -> dict:
    totals: dict[str, Any] = {
        "in_scope_records": scoped,
        "accepted_records": sum(b["accepted_records"] for b in batches),
        "rejected_records": sum(b["rejected_records"] for b in batches),
        "partitions": dict.fromkeys(partitions, 0),
        "annotations": dict.fromkeys(partitions, 0),
        "labels_lost_with_rejected_events": [],
    }
    for batch in batches:
        totals["labels_lost_with_rejected_events"] = labels.merge_lost(
            totals["labels_lost_with_rejected_events"], batch["labels_lost_with_rejected_events"]
        )
        for artifact in batch["artifacts"]:
            if artifact["role"] == "standardized":
                totals["partitions"][artifact["partition"]] += artifact["records"]
            elif artifact["role"] == "annotations":
                totals["annotations"][artifact["partition"]] += artifact["records"]
    if (
        totals["in_scope_records"] != totals["accepted_records"] + totals["rejected_records"]
        or sum(totals["partitions"].values()) != totals["accepted_records"]
    ):
        raise ValueError("record_reconciliation_failed")
    return totals


def _declaration_record(layout: Layout, declaration: SourceSpec, mapping_path: Path) -> dict:
    """Versions and identities that define what this run means."""
    return {
        "identity_namespace": declaration.mapping["source"]["identity_namespace"],
        "mapping": resource_reference(layout.project, mapping_path),
        "versions": {
            "events": declaration.event_contract["version"],
            "labels": declaration.label_contract["version"]
            if isinstance(declaration, ResearchSpec)
            else None,
            "registry": declaration.registry["registry_version"]
            if isinstance(declaration, ResearchSpec)
            else None,
            "policy": declaration.policy["policy_version"],
            "mapping": declaration.mapping["mapping_version"],
        },
        "rule_sha256": config_hash(declaration.split_config)
        if isinstance(declaration, ResearchSpec)
        else None,
        "raw_ref_recipe": "<resource>:<logical record ordinal from 1>; artifact in input",
    }


def _process_batches(
    connection: DuckDBPyConnection,
    layout: Layout,
    declaration: SourceSpec,
    measured: dict,
    compiled: tuple[str, str],
    run_folder: Path,
    scoped: int,
    options: dict,
    work_dir: Path,
) -> list[dict]:
    """Run or reuse every batch, enforcing the rejection gate as soon as it is exceeded."""
    batches: list[dict] = []
    done_rows = rejected = 0
    bytes_per_row: float | None = None
    for index, rows in enumerate(_batch_ranges(connection, options["batch_rows"])):
        checkpoint_path = run_folder / "batches" / f"{index:05d}.json"
        checkpoint = None
        if checkpoint_path.is_file():
            stored = json.loads(checkpoint_path.read_text(encoding="utf-8"))
            if stored["rows"] == list(rows) and _checkpoint_valid(layout, stored):
                checkpoint = stored
                log_event("batch_reused", batch=index)
        if checkpoint is None:
            checkpoint = _run_batch(
                connection,
                layout,
                declaration,
                measured,
                compiled,
                run_folder.name,
                index,
                rows,
                work_dir,
                scoped - done_rows,
                bytes_per_row,
                options["max_rejected_fraction"] * scoped - rejected,
            )
            atomic_json(checkpoint_path, checkpoint)
            log_event("batch_written", batch=index, records=checkpoint["records"])
        batches.append(checkpoint)
        done_rows += checkpoint["records"]
        rejected += checkpoint["rejected_records"]
        written = sum(a["size_bytes"] for b in batches for a in b["artifacts"])
        bytes_per_row = written / done_rows if done_rows else bytes_per_row
        if options["fail_after_batch"] == index:
            raise RuntimeError("simulated_failure_after_batch")
    return batches


def _archive_specifications(
    layout: Layout, declaration: SourceSpec, mapping: Path, folder: Path
) -> list[dict]:
    paths = [
        mapping,
        layout.project / f"data/sources/{declaration.source_id}.yaml",
        layout.project / declaration.mapping["target"]["contract"],
        layout.project / "contracts/mapping.schema.json",
        layout.project / "contracts/privacy_policy.yaml",
    ]
    if isinstance(declaration, ResearchSpec):
        paths.extend(
            layout.project / name
            for name in (
                "contracts/dataset_labels.odcs.yaml",
                "contracts/label_registry.yaml",
                SPLIT_RULES,
            )
        )
    references = []
    for index, source in enumerate(paths):
        target = folder / "specifications" / f"{index:02d}-{source.name}"
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if sha256(target) != sha256(source):
                raise ValueError("resume_specification_changed")
        else:
            shutil.copy2(source, target)
        references.append(resource_reference(layout.outputs, target))
    return references


def _verify_inputs_unchanged(
    layout: Layout, source: dict, cache: dict | None, label_references: list[dict]
) -> None:
    references = [*source.get("artifacts", [source]), *label_references]
    if cache is not None:
        references.append(cache)
    for reference in references:
        path = (layout.inputs / reference["path"]).resolve()
        if (
            not path.is_relative_to(layout.inputs)
            or not path.is_file()
            or path.stat().st_size != reference["size_bytes"]
            or sha256(path) != reference["sha256"]
        ):
            raise ValueError("input_changed_during_run")


def _record_inventory_positions(connection: DuckDBPyConnection, reference: dict) -> None:
    """Keep raw_ref's existing resource:ordinal contract, locating artifacts in the manifest."""
    inventory = reference.get("artifacts", [])
    if not inventory:
        return
    measured = {
        row[0]: row[1:]
        for row in connection.execute(
            "SELECT _artifact_sha,min(rn),max(rn),count(*) FROM source_rows GROUP BY _artifact_sha"
        ).fetchall()
    }
    for artifact in inventory:
        low, high, records = measured.get(artifact["sha256"], (None, None, 0))
        artifact["first_record_ordinal"] = low
        artifact["last_record_ordinal"] = high
        artifact["records"] = records


def _coverage(connection: DuckDBPyConnection) -> dict:
    result = {}
    for field in ("event_time", "observed_at", "available_at"):
        low, high, n = fetch_required_row(
            connection.execute(
                f"SELECT min({field}),max({field}),count({field}) FROM account_events"
            )
        )
        result[field] = {"minimum": _iso(low), "maximum": _iso(high), "observed_records": n}
    return result


def ingest(
    root: Path,
    mapping_path: Path,
    *,
    cache: Path | None,
    temp_dir: Path,
    run_id: str | None = None,
    csv_path: Path | None = None,
    memory: str = DEFAULT_MEMORY,
    threads: int = DEFAULT_THREADS,
    publish: bool = True,
    limit: int | None = None,
    batch_rows: int = DEFAULT_BATCH_ROWS,
    resume: bool = False,
    max_rejected_fraction: float = MAX_REJECTED_FRACTION,
    require_committed_rule: bool = True,
    fail_at: str | None = None,
    fail_after_batch: int | None = None,
    purpose: Literal["research", "events"] = "research",
) -> dict:
    root = root.resolve()
    layout = Layout.resolve(root)
    cache = cache.resolve() if cache else None
    csv_path = csv_path.resolve() if csv_path else None
    mapping_path = mapping_path.resolve()
    if not 0 <= max_rejected_fraction < 1 or batch_rows < 1 or (limit is not None and limit < 1):
        raise ValueError("invalid_run_parameter")
    if purpose not in ("research", "events"):
        raise ValueError("invalid_ingest_purpose")
    declaration = (
        load_research_spec(root, mapping_path)
        if purpose == "research"
        else load_source_spec(root, mapping_path)
    )
    source, input_ref, cache_ref, cache_meta = _source_fingerprint(
        layout, declaration, csv_path, cache
    )
    validate_component(declaration.source_id)
    validate_component(declaration.resource)
    key_version, key = key_from_environment(declaration.policy)
    publishes = publish and limit is None
    rule_status = document_commit_status(root, SPLIT_RULES) if purpose == "research" else None
    if (
        publishes
        and require_committed_rule
        and rule_status is not None
        and not rule_status["committed"]
    ):
        raise ValueError("split_rule_not_committed")
    run_id = run_id or f"{declaration.source_id}-ingest-{uuid.uuid4().hex[:12]}"
    validate_component(run_id)
    scope = (
        f"research:{declaration.source_id}"
        if purpose == "research"
        else f"events:{declaration.source_id}:{declaration.resource}"
    )
    with (
        writer_lock(layout.outputs / "runs/locks", "run:" + run_id),
        writer_lock(layout.outputs / "runs/locks", scope),
    ):
        if (layout.outputs / "runs" / run_id).exists() and not resume:
            raise ValueError("run_already_exists")
        log_event("preflight_complete", source_id=declaration.source_id, run_id=run_id)
        temp_dir.mkdir(parents=True, exist_ok=True)
        layout.outputs.mkdir(parents=True, exist_ok=True)
        work_dir = Path(tempfile.mkdtemp(prefix="absg-", dir=temp_dir))
        connection = connect(work_dir / "spill", memory, threads, str(work_dir / "work.duckdb"))
        run_folder: Path | None = None
        started = utc_now()
        try:
            measured, label_refs, imports, scoped = _prepare_source(
                connection, layout, declaration, source, cache, cache_meta, limit, input_ref
            )
            _record_inventory_positions(connection, input_ref)
            plan = _plan(
                declaration,
                input_ref,
                label_refs,
                measured,
                key_version,
                key,
                {
                    "batch_rows": batch_rows,
                    "limit": limit,
                    "max_rejected_fraction": max_rejected_fraction,
                    "purpose": purpose,
                },
                root,
            )
            run_folder, code_refs = _open_run(layout, run_id, plan, resume)
            specifications = _archive_specifications(layout, declaration, mapping_path, run_folder)
            compiled = compile_events(
                connection,
                declaration.mapping,
                declaration.source_manifest,
                declaration.event_contract,
                key,
                input_ref["sha256"],
                validate_labels=purpose == "research",
                artifact_context=isinstance(source, list),
            )
            batches = _process_batches(
                connection,
                layout,
                declaration,
                measured,
                compiled,
                run_folder,
                scoped,
                {
                    "batch_rows": batch_rows,
                    "max_rejected_fraction": max_rejected_fraction,
                    "fail_after_batch": fail_after_batch,
                },
                work_dir,
            )
            artifacts = [a for batch in batches for a in batch["artifacts"]]
            checks = _snapshot_checks(connection, layout, declaration, artifacts)
            counts = _totals(batches, scoped, PARTITIONS if purpose == "research" else ("events",))
            counts["input_records"] = fetch_required_row(
                connection.execute("SELECT count(*) FROM source_rows")
            )[0]
            if purpose == "research":
                measured["development_cv_boundaries"] = _development_cv_boundaries(
                    connection, layout, declaration, artifacts
                )
                split_output = (
                    layout.outputs
                    / f"holdout/{declaration.source_id}/snapshots/{run_id}/split.json"
                )
                atomic_json(split_output, measured)
                artifacts.append(
                    {
                        "role": "split",
                        "partition": "holdout",
                        **resource_reference(layout.outputs, split_output),
                    }
                )
            _verify_inputs_unchanged(layout, input_ref, cache_ref, label_refs)
            if fail_at == "before_manifest":
                raise RuntimeError("simulated_failure_before_manifest")
            result = {
                "schema_version": STORAGE_DOCUMENT_VERSION,
                "job": "ingest" if purpose == "research" else "normalize",
                "resource": declaration.resource,
                "purpose": purpose,
                "runtime": plan["runtime"],
                "run_id": run_id,
                "source_id": declaration.source_id,
                "source_release": declaration.mapping["source"].get("release"),
                "execution_status": "completed",
                "started_at": started,
                "finished_at": utc_now(),
                "key_version": key_version,
                "identity_key_check": plan["key_check"],
                **_declaration_record(layout, declaration, mapping_path),
                "code": code_refs,
                "specifications": specifications,
                "input": {"source": input_ref, "cache": cache_ref, "labels": label_refs},
                "split_rule": rule_status,
                "split": measured,
                "label_imports": imports,
                "counts": counts,
                "checks": checks,
                "gates": {
                    "max_rejected_fraction": max_rejected_fraction,
                    "require_committed_rule": require_committed_rule,
                    "batch_rows": batch_rows,
                    "batches": len(batches),
                },
                "artifacts": artifacts,
                "mode": "sample" if limit else "full",
            }
            result["coverage"] = _coverage(connection)
            manifest_path = run_folder / "manifest.json"
            atomic_json(manifest_path, result)
            if fail_at == "before_pointer":
                raise RuntimeError("simulated_failure_before_pointer")
            if publishes:
                if purpose == "research":
                    publish_pointer(root, manifest_path, result)
                else:
                    publish_resource_pointer(root, manifest_path, result)
            log_event("snapshot_complete", run_id=run_id, counts=counts, published=publishes)
            return result
        except Exception as error:
            if run_folder is not None:
                atomic_json(
                    run_folder / "failure.json",
                    {
                        "run_id": run_id,
                        "execution_status": "failed",
                        "error_class": type(error).__name__,
                        "error_code": error_code(error),
                        "finished_at": utc_now(),
                    },
                )
            raise
        finally:
            connection.close()
            # Only this task-owned directory, created with mkdtemp, is removed.
            if work_dir.resolve().is_relative_to(temp_dir.resolve()) and work_dir.name.startswith(
                "absg-"
            ):
                shutil.rmtree(work_dir)
