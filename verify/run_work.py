"""Reference Work Atomic Gate Oracle (prism.work-measurement/v1).

PRISM executes this script from the HG1-frozen commit inside a read-only scratch sandbox,
mounting only the Builder's allowed write_scope (workspace/cells/<WorkID>/).
Replace the placeholder checks with your PDK's ngspice / Yosys / Magic / KLayout / Netgen flow.
"""
from hashlib import sha256
import json
import os
from pathlib import Path


def _req_bool(design: dict, key: str, work_id: str) -> bool:
    if key not in design or not isinstance(design[key], bool):
        raise ValueError(f'{work_id}: missing or non-boolean required check field {key!r} (fail-closed)')
    return design[key]


def _req_int(design: dict, key: str, work_id: str) -> int:
    val = design.get(key)
    if key not in design or isinstance(val, bool) or not isinstance(val, int):
        raise ValueError(f'{work_id}: missing or non-integer required field {key!r} (fail-closed)')
    return val


def main():
    work_id = os.environ['PRISM_WORK_ID']
    contract = json.loads(Path('governance/contract.json').read_text(encoding='utf-8'))
    design_path = Path(f'workspace/cells/{work_id}/design.json')
    raw_bytes = design_path.read_bytes()
    design = json.loads(raw_bytes.decode('utf-8'))
    if not isinstance(design, dict):
        raise ValueError(f'{work_id}: design.json must be a JSON object')
    raw_sha = sha256(raw_bytes).hexdigest()

    if work_id == 'W_analog':
        min_margin = int(contract['must']['W_analog']['min_margin_uv'])
        headroom_uv = _req_int(design, 'headroom_uv', work_id)
        headroom_ok = headroom_uv >= min_margin
        payload = {
            'schema': 'prism.work-measurement/v1',
            'work': work_id,
            'recipe': 'chip-analog-l3/v1',
            'corners': ['tt', 'ss', 'ff'],
            'checks': {
                'headroom': 'Pass' if headroom_ok else 'Fail',
                'drc': 'Pass' if _req_bool(design, 'drc_clean', work_id) else 'Fail',
                'lvs': 'Pass' if _req_bool(design, 'lvs_clean', work_id) else 'Fail',
            },
            'metrics': {'headroom_uv': headroom_uv},
            'budget_usage': {
                'area_um2': _req_int(design, 'area_um2', work_id),
                'idd_ua': _req_int(design, 'idd_ua', work_id),
            },
            'artifacts': {'design_sha256': raw_sha},
        }
    elif work_id == 'W_digital':
        payload = {
            'schema': 'prism.work-measurement/v1',
            'work': work_id,
            'recipe': 'chip-digital-l3/v1',
            'corners': ['tt', 'ss', 'ff'],
            'checks': {
                'functional': 'Pass' if _req_bool(design, 'functional_pass', work_id) else 'Fail',
                'drc': 'Pass' if _req_bool(design, 'drc_clean', work_id) else 'Fail',
                'lvs': 'Pass' if _req_bool(design, 'lvs_clean', work_id) else 'Fail',
            },
            'metrics': {'cell_count': _req_int(design, 'cell_count', work_id)},
            'budget_usage': {
                'area_um2': _req_int(design, 'area_um2', work_id),
                'idd_ua': _req_int(design, 'idd_ua', work_id),
            },
            'artifacts': {'design_sha256': raw_sha},
        }
    else:
        raise ValueError(f'unsupported work_id: {work_id}')

    print(json.dumps(payload, sort_keys=True))


if __name__ == '__main__':
    main()
