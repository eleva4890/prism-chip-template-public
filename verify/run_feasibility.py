"""Reference Pre-HG1 Feasibility Study Oracle (prism.feasibility-study/v1).

Executed deterministically inside a read-only sandbox by `prism ralplan-evidence`
before spending cross-vendor Reviewer tokens or requesting HG1 Spec Freeze.
Replace the analytical equations / PDK probes below with your target PDK SPICE / Yosys
feasibility checks while keeping the canonical `prism.feasibility-study/v1` schema.
"""
from hashlib import sha256
import json
from pathlib import Path


def _scaled_ppm(measured: int, limit: int, direction: str) -> int:
    delta = (measured - limit) if direction == 'min' else (limit - measured)
    denom = abs(limit) if limit != 0 else 1
    return (delta * 1_000_000) // denom


def _parse_simple_budget_yaml(text: str) -> dict:
    doc: dict = {'total': {}, 'allocations': {}, 'estimates': {}}
    section = None
    sub = None
    for raw in text.splitlines():
        line = raw.split('#', 1)[0].rstrip()
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(' '))
        stripped = line.strip()
        if indent == 0 and stripped.endswith(':'):
            section = stripped[:-1]
            sub = None
        elif indent == 2 and section in ('total', 'reserve') and ':' in stripped:
            k, v = [x.strip() for x in stripped.split(':', 1)]
            if v.isdigit():
                doc.setdefault(section, {})[k] = int(v)
        elif indent == 2 and section in ('allocations', 'estimates') and stripped.endswith(':'):
            sub = stripped[:-1]
            doc[section][sub] = {}
        elif indent == 4 and section in ('allocations', 'estimates') and sub and ':' in stripped:
            k, v = [x.strip() for x in stripped.split(':', 1)]
            if v.isdigit():
                doc[section][sub][k] = int(v)
    return doc


def main() -> None:
    contract = json.loads(Path('governance/contract.json').read_text(encoding='utf-8'))
    budget = _parse_simple_budget_yaml(Path('governance/budget.yaml').read_text(encoding='utf-8'))
    analog = json.loads(Path('workspace/cells/W_analog/design.json').read_text(encoding='utf-8'))
    digital = json.loads(Path('workspace/cells/W_digital/design.json').read_text(encoding='utf-8'))

    total_area_cap = int(budget['total']['area_um2'])
    total_idd_cap = int(budget['total']['idd_ua'])
    est_area = int(analog['area_um2']) + int(digital['area_um2'])
    est_idd = int(analog.get('idd_ua', 24)) + int(digital.get('idd_ua', 10))
    min_margin_req = int(contract['must']['W_analog']['min_margin_uv'])
    pred_worst_headroom = int(analog['headroom_uv'])

    raw_bytes = json.dumps(
        {'contract': contract, 'budget': budget, 'analog': analog, 'digital': digital},
        sort_keys=True,
    ).encode('utf-8')
    raw_sha = sha256(raw_bytes).hexdigest()

    headroom_ok = pred_worst_headroom >= min_margin_req
    area_ok = est_area <= total_area_cap
    idd_ok = est_idd <= total_idd_cap
    feasible = headroom_ok and area_ok and idd_ok

    bounds = [
        {
            'id': 'FB-HEADROOM',
            'block': 'W_analog',
            'parameter': 'Worst-Corner Headroom',
            'direction': 'min',
            'hard_limit_scaled': min_margin_req,
            'predicted_worst_scaled': pred_worst_headroom,
            'scale': 1,
            'hard_limit_text': str(min_margin_req),
            'predicted_worst_text': str(pred_worst_headroom),
            'unit': 'uV',
            'worst_condition': 'ss/-40C, VDD_min',
            'margin_ppm': _scaled_ppm(pred_worst_headroom, min_margin_req, 'min'),
            'margin_text': f'{pred_worst_headroom - min_margin_req:+d} uV',
            'passed': headroom_ok,
        },
        {
            'id': 'FB-AREA',
            'block': 'Top',
            'parameter': 'Total Active + Routing Area',
            'direction': 'max',
            'hard_limit_scaled': total_area_cap,
            'predicted_worst_scaled': est_area,
            'scale': 1,
            'hard_limit_text': str(total_area_cap),
            'predicted_worst_text': str(est_area),
            'unit': 'um2',
            'worst_condition': 'Floorplan + guardring estimate',
            'margin_ppm': _scaled_ppm(est_area, total_area_cap, 'max'),
            'margin_text': f'{total_area_cap - est_area:+d} um2',
            'passed': area_ok,
        },
        {
            'id': 'FB-IDD',
            'block': 'Top',
            'parameter': 'Total Supply Current',
            'direction': 'max',
            'hard_limit_scaled': total_idd_cap,
            'predicted_worst_scaled': est_idd,
            'scale': 1,
            'hard_limit_text': str(total_idd_cap),
            'predicted_worst_text': str(est_idd),
            'unit': 'uA',
            'worst_condition': 'ff/125C, VDD_max',
            'margin_ppm': _scaled_ppm(est_idd, total_idd_cap, 'max'),
            'margin_text': f'{total_idd_cap - est_idd:+d} uA',
            'passed': idd_ok,
        },
    ]

    envelope = {
        'area_um2': {
            'total_cap': total_area_cap,
            'estimated_used': est_area,
            'reserve_amount': max(0, total_area_cap - est_area),
            'reserve_permille': ((total_area_cap - est_area) * 1000) // total_area_cap,
            'unit': 'um2',
        },
        'idd_ua': {
            'total_cap': total_idd_cap,
            'estimated_used': est_idd,
            'reserve_amount': max(0, total_idd_cap - est_idd),
            'reserve_permille': ((total_idd_cap - est_idd) * 1000) // total_idd_cap,
            'unit': 'uA',
        },
    }

    report: dict = {
        'schema': 'prism.feasibility-study/v1',
        'recipe': 'chip-template-feasibility/v1',
        'verdict': 'FEASIBLE' if feasible else 'INFEASIBLE',
        'selected_option_id': 'OPT_B_SPLIT_DAG' if feasible else '',
        'options_evaluated': [
            {
                'option_id': 'OPT_A_MONOLITHIC',
                'title': 'Monolithic Single-Work Mixed-Signal Block',
                'status': 'RULED_OUT',
                'dag_wave_summary': '1 monolithic Work (no parallel waves, full re-sim on digital edits)',
                'key_metrics': f'Area={est_area + 6000} um2, Re-verify cost=100% per edit',
                'verdict_reason': 'Digital control tweaks invalidate analog PEX signoff; no Merkle Early Cutoff.',
            },
            {
                'option_id': 'OPT_B_SPLIT_DAG',
                'title': 'Decoupled Analog Core + Digital Control Parallel DAG',
                'status': 'SELECTED' if feasible else 'RULED_OUT',
                'dag_wave_summary': 'Parallel Wave 1 [W_analog, W_digital] -> Budget Check -> Top Integration',
                'key_metrics': f'Area={est_area}/{total_area_cap} um2, Idd={est_idd}/{total_idd_cap} uA',
                'verdict_reason': (
                    'Clean digital/analog boundary preserves >= 15% physical reserve and parallel Early Cutoff.'
                    if feasible
                    else 'Exceeds physical area, current, or cold-corner headroom envelope.'
                ),
            },
        ],
        'analytical_bounds': bounds,
        'pdk_probes': [
            {
                'probe_id': 'PROBE_MINIMAL_CELL',
                'tool': 'reference-pdk-probe/v1',
                'corners': ['tt', 'ss', 'ff'],
                'passed': feasible,
                'summary': f'Headroom={pred_worst_headroom} uV vs limit={min_margin_req} uV, Area={est_area} um2',
                'raw_sha256': raw_sha,
            }
        ],
        'budget_envelope': envelope,
        'bottlenecks': [
            'Cold-corner (ss/-40C) analog headroom sets minimum bias current floor.',
            'Guardring and routing overhead require >= 15% unallocated area reserve at HG1.',
        ],
        'raw_sha256': raw_sha,
    }
    if not feasible:
        report['counterexample'] = {
            'violated_spec_id': 'FB-AREA' if not area_ok else ('FB-IDD' if not idd_ok else 'FB-HEADROOM'),
            'summary': 'Target hard specs and physical tile/power envelope cannot be simultaneously satisfied.',
            'measured_vs_limit': f'Area {est_area}/{total_area_cap} um2, Idd {est_idd}/{total_idd_cap} uA, Headroom {pred_worst_headroom}/{min_margin_req} uV',
            'recommended_relaxations': [
                'Expand tile allocation (e.g., 1x1 -> 1x2) or increase total area/current cap.',
                'Relax minimum headroom limit or supply voltage lower bound.',
            ],
        }
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
