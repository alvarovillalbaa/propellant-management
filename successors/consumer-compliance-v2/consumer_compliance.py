"""Offline consumer-boundary audit of the unchanged water-proxy solver."""

from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path

import propellant_management
from propellant_management import model as legacy, observer, slosh, contracts
from propellant_management.observer import supply

VERSION = "ae08-consumer-compliance/2.0.0"
_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
_IMPLEMENTATION_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
_SOURCE_SHA256 = {
    "src/propellant_management/__init__.py": "ecf40cfa0d85a2f53b3559366fc6fc4ade1b2cfe78bbc11a5d3a46795482fb79",
    "src/propellant_management/model.py": "b5476c36498a9d7346661f0c04d4c7c3a7f30c65ab8dfa02c3b35161e37fe38d",
    "src/propellant_management/observer.py": "20172d4901e1cef9c85ae7b709b312bb2b86cf17c985a42691060d48133b3380",
    "src/propellant_management/slosh.py": "42721fdc5026c182075d80ff1e9570e7315e45fd2505256b1591c9af02fa1190",
    "src/propellant_management/contracts.py": "3fe93ffaa821be66aab5a181f569d6a80b44de8de0ed183719b44f43ef7bf6fb",
    "fluid_cards/water-proxy-v1.json": "6b2352670dc16f9eb1a4e851b6059ea52fd9feee61219ecd10e52c01d6f4baf9",
    "geometry_cards/rectangular-v1.json": "03a8d78d7dfeebe9608adcd889941aca171875be65e5095949f7d2f785c94039",
}


def digest(value):
    try:
        raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError("finite JSON input required") from exc
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _fields(record, names):
    _require(isinstance(record, dict) and set(record) == set(names.split()), "unsupported record fields")


def _number(value, low=-1e12, high=1e12):
    _require(type(value) in (int, float) and low <= value <= high and math.isfinite(value),
             "unsupported finite numeric domain")


def _text(value):
    _require(isinstance(value, str) and bool(value.strip()), "nonempty identity required")


def _source_binding():
    for module in (propellant_management, legacy, observer, slosh, contracts):
        filename = "__init__.py" if module is propellant_management else module.__name__.rsplit(".", 1)[1]+".py"
        _require(Path(module.__file__).resolve() == (_ROOT/"src/propellant_management"/filename).resolve(),
                 "imported module origin differs from the bound source")
    for relative, expected in _SOURCE_SHA256.items():
        _require(hashlib.sha256((_ROOT/relative).read_bytes()).hexdigest() == expected,
                 "bound water-proxy source changed; create a successor")
    return {**_SOURCE_SHA256, "consumer_compliance.py": _IMPLEMENTATION_SHA256}


def _validate(case):
    _fields(case, "schema_version case_id family evidence_class sample_period_s config boundary factors")
    _require(case["schema_version"] == "ae08-case-v1" and case["evidence_class"] == "synthetic_fixture",
             "only the authored AE-08 water-proxy case contract is supported")
    _text(case["case_id"])
    _text(case["family"])
    _require(isinstance(case["factors"], dict), "factor metadata must be a record")
    c = case["config"]
    _fields(c, "units frame gravity_convention geometry fluid fill_fraction initial_temperature_K damping_ratio plenum_pressure_Pa_abs resistance_Pa_s2_kg2 UA_W_K sensor_delay_s sensor_bias_m sensor_bias_bound_m sensor_dropout consumer thermal_boundary_label")
    g, f, consumer = c["geometry"], c["fluid"], c["consumer"]
    _fields(g, "version length_m width_m height_m pickup_height_m orientation")
    _require(g["version"] == "rectangular-v1" and g["orientation"] == "level", "unsupported geometry/orientation")
    for name in ("length_m", "width_m", "height_m", "pickup_height_m"):
        _number(g[name], 1e-9, 10)
    _require(g["width_m"] < g["length_m"], "rectangular-v1 requires width below length")
    _fields(f, "version phase density_kg_m3 heat_capacity_J_kgK temperature_range_K pressure_range_Pa_abs property_source")
    water = json.loads((_ROOT/"fluid_cards/water-proxy-v1.json").read_text())
    for name in ("version", "phase", "density_kg_m3", "heat_capacity_J_kgK", "temperature_range_K", "pressure_range_Pa_abs"):
        _require(f[name] == water[name], "unknown property parameterization under the fixed water-proxy card")
    _require(f["property_source"] == "fluid_cards/water-proxy-v1.json", "unsupported fluid source")
    for name in ("density_kg_m3", "heat_capacity_J_kgK"):
        _number(f[name], 1, 1e6)
    for name in ("temperature_range_K", "pressure_range_Pa_abs"):
        _require(isinstance(f[name], list), "property range must be a list")
        for value in f[name]:
            _number(value, 1, 1e6)
    for name, low, high in (
            ("fill_fraction", .15, .85), ("initial_temperature_K", 1, 1000),
            ("damping_ratio", .01, .15), ("plenum_pressure_Pa_abs", 1, 1e6),
            ("resistance_Pa_s2_kg2", 1, 1e12), ("UA_W_K", 0, 1e6),
            ("sensor_delay_s", 0, 1e6), ("sensor_bias_m", -1, 1),
            ("sensor_bias_bound_m", 0, 1)):
        _number(c[name], low, high)
    _require(type(c["sensor_dropout"]) is bool, "dropout must be boolean")
    _text(c["thermal_boundary_label"])
    _fields(consumer, "version minimum_pressure_Pa_abs temperature_range_K max_observation_age_s")
    _require(consumer["version"] == "generic-consumer-v1", "unsupported consumer version")
    _number(consumer["minimum_pressure_Pa_abs"], 1, 1e6)
    _number(consumer["max_observation_age_s"], 1e-9, 1e6)
    _require(isinstance(consumer["temperature_range_K"], list) and len(consumer["temperature_range_K"]) == 2,
             "complete consumer temperature bounds required")
    for temperature in consumer["temperature_range_K"]:
        _number(temperature, 1, 1000)
    _require(consumer["temperature_range_K"][0] <= consumer["temperature_range_K"][1], "reversed consumer bounds")
    _number(case["sample_period_s"], 1e-6, .1)
    _require(isinstance(case["boundary"], list) and 1 <= len(case["boundary"]) <= 10000,
             "bounded nonempty boundary schedule required")
    for row in case["boundary"]:
        _fields(row, "time_s acceleration_x_m_s2 angular_rate_rad_s heat_W demand_kg_s ambient_temperature_K")
        for name, low, high in (("time_s", 0, 1000), ("acceleration_x_m_s2", -.1, .1),
                                ("angular_rate_rad_s", 0, 0), ("heat_W", -100, 100),
                                ("demand_kg_s", 0, .02), ("ambient_temperature_K", 1, 1000)):
            _number(row[name], low, high)
    # Reuse the frozen units, frame/gravity, schedule and geometry-domain checks.
    legacy.validate_case(case)
    digest(case)


def _point(config, mass, temperature, eta, demand, initial_mass, time):
    g, f = config["geometry"], config["fluid"]
    assessed = supply(config, mass, temperature, eta, demand)
    depth = mass/(f["density_kg_m3"]*g["length_m"]*g["width_m"])
    domain = []
    if mass <= 0 or abs(mass-initial_mass)/initial_mass > .02:
        domain.append("inventory_or_frozen_frequency_domain")
    if abs(eta) > .15*min(depth, g["height_m"]-depth):
        domain.append("linear_slosh_domain")
    if assessed["status"] == "indeterminate":
        domain.extend(assessed["reasons"])
    failures = []
    if assessed["wet_depth_m"] <= 0:
        failures.append("pickup_not_wet")
    if assessed["pressure_margin_Pa"] < 0:
        failures.append("consumer_pressure_margin")
    low, high = config["consumer"]["temperature_range_K"]
    if not low <= temperature <= high:
        failures.append("consumer_temperature")
    status = "indeterminate" if domain else "infeasible" if failures else "feasible"
    return {"time_s": time, "status": status, "domain_reasons": sorted(set(domain)),
            "constraint_failures": failures, "temperature_K": temperature,
            "pressure_Pa_abs": assessed["pressure_Pa_abs"], "pressure_margin_Pa": assessed["pressure_margin_Pa"],
            "pickup_wet_depth_m": assessed["wet_depth_m"], "valid_interval_s": [time, time],
            "evidence": "offline synthetic reference-state audit; not a causal controller observation"}


def simulate(case, model="reference", policy="always", substeps=None, uncertainty_scale=3.):
    """Preserve solver/ledger results and correct the consumer-compliance verdict."""
    case = deepcopy(case)
    sources = _source_binding()
    _validate(case)
    _require(model in legacy.MODELS and policy in legacy.POLICIES, "unsupported model/policy")
    _require(substeps is None or type(substeps) is int and 1 <= substeps <= 128, "unsupported substeps")
    _number(uncertainty_scale, 0, 1000)
    options = dict(model=model, policy=policy, substeps=substeps, uncertainty_scale=uncertainty_scale)
    result = legacy.simulate(case, **options)
    c, rows = case["config"], []
    g, f = c["geometry"], c["fluid"]
    initial_mass = g["length_m"]*g["width_m"]*g["height_m"]*c["fill_fraction"]*f["density_kg_m3"]
    statuses = []
    for row in result["trace"]:
        start = _point(c, row["mass_before_kg"], row["temperature_before_K"], row["eta_before_m"],
                       row["demand_kg_s"], initial_mass, row["time_s"])
        end = _point(c, row["mass_kg"], row["temperature_K"], row["eta_m"],
                     row["demand_kg_s"], initial_mass, row["time_s"]+row["dt_s"])
        statuses.extend((start["status"], end["status"]))
        rows.append({"time_s": row["time_s"], "dt_s": row["dt_s"], "demand_kg_s": row["demand_kg_s"],
                     "flow_kg_s": row["flow_kg_s"], "start": start, "end": end})
    supported = result["status"] == "completed" and statuses and "indeterminate" not in statuses
    boundary = ("indeterminate" if not supported else "infeasible" if "infeasible" in statuses else "feasible")
    mass_status = result["supply_status"] if result["status"] == "completed" else "indeterminate"
    combined = ("indeterminate" if not supported else
                "infeasible" if "infeasible" in (boundary, mass_status) else "feasible")
    return {
        "schema_version": VERSION, "case_id": case["case_id"],
        "input_sha256": {"case": digest(case), "options": digest(options)}, "source_sha256": sources,
        "calculation_sha256": digest(dict(model=VERSION, case=case, options=options, sources=sources)),
        "simulation_status": result["status"], "legacy_supply_status": result["supply_status"],
        "delivered_mass_status": mass_status, "boundary_consumer_status": boundary, "supply_status": combined,
        "supply_status_scope": "delivered mass and consumer constraints at reported interval starts/ends only",
        "continuous_interval_readiness": "not_established", "operational_readiness": "not_established",
        "scheduled_intervals": len(case["boundary"]), "audited_intervals": len(rows),
        "checked_boundary_instances": len(statuses),
        "boundary_constraint_failure_instances": sum(bool(point["constraint_failures"]) for row in rows for point in (row["start"], row["end"])),
        "boundary_domain_failure_instances": sum(bool(point["domain_reasons"]) for row in rows for point in (row["start"], row["end"])),
        "rows": rows, "legacy_simulation": result,
        "physical_validation": False, "new_measurements": 0, "hardware_or_operating_authority": "none",
        "limits": [
            "Water-like constant-property proxy only; no fuel, cryogenic, two-phase or ignition applicability.",
            "Solver trajectory, control actions and all old first outcomes remain unchanged.",
            "Endpoint audit can reject compliance but cannot prove constraints between sample boundaries.",
            "Plant states are inspected after simulation; no additional information is supplied to the controller.",
            "Observer covariance, freshness and forward expiry do not establish continuous consumer readiness.",
        ],
    }
