"""Short authored water-proxy endpoint counterexamples; no measured fluid data."""

from copy import deepcopy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def example():
    case = json.loads((ROOT/"examples/case.json").read_text())
    case["case_id"] = "T2-consumer-boundary-nominal"
    case["family"] = "exploratory-consumer-compliance"
    case["boundary"] = case["boundary"][:1]
    case["boundary"][0].update(acceleration_x_m_s2=0., heat_W=0.)
    return case


def cases():
    nominal = example()
    warm = deepcopy(nominal)
    warm["config"]["initial_temperature_K"] = 301.
    crossing = deepcopy(nominal)
    crossing["config"]["initial_temperature_K"] = 299.9999
    crossing["config"]["thermal_boundary_label"] = "perturbed"
    crossing["boundary"][0]["heat_W"] = 100.
    crossing["factors"]["heat_W"] = 100.
    low_pressure = deepcopy(nominal)
    low_pressure["config"]["plenum_pressure_Pa_abs"] = 100000.
    outside_fluid = deepcopy(nominal)
    outside_fluid["config"]["initial_temperature_K"] = 330.
    inventory = deepcopy(nominal)
    inventory["config"]["geometry"].update(length_m=.2, width_m=.1, height_m=.2, pickup_height_m=.02)
    inventory["config"].update(fill_fraction=.15, resistance_Pa_s2_kg2=1000., UA_W_K=0.)
    inventory["factors"]["nominal_fill"] = .15
    inventory["factors"]["joint_vertex"] = 0
    inventory["boundary"] = [dict(nominal["boundary"][0], time_s=i*.1, demand_kg_s=.02) for i in range(6)]
    result = dict(nominal=nominal, consumer_temperature=warm, last_temperature_crossing=crossing,
                  insufficient_pressure=low_pressure, outside_fluid_domain=outside_fluid,
                  last_inventory_domain_exit=inventory)
    for name, case in result.items():
        case["case_id"] = "ae08-T2-"+name
    return result
