"""Reference Work Atomic Gate Oracle (prism.work-measurement/v1).

IMPORTANT (Fail-Closed Default):
PRISM executes this script from the HG1-frozen commit inside a read-only scratch sandbox,
mounting only the Builder's allowed write_scope (workspace/cells/<WorkID>/).
By default, all electrical, functional, DRC, and LVS checks return `Fail` so a starter
repository or Builder self-report in `design.json` can NEVER pass `ralplan-evidence` or
an Atomic Gate. Replace these stubs with your PDK's real ngspice / Yosys / Magic / KLayout
/ Netgen parsers before HG1 Freeze.
"""
from hashlib import sha256
import json
import os
from pathlib import Path


def _req_int(design: dict, key: str, work_id: str) -> int:
    val = design.get(key)
    if key not in design or isinstance(val, bool) or not isinstance(val, int):
        raise ValueError(f'{work_id}: missing or non-integer required field {key!r} (fail-closed)')
    return val


def main():
    work_id = os.environ['PRISM_WORK_ID']
    design_path = Path(f'workspace/cells/{work_id}/design.json')
    raw_bytes = design_path.read_bytes()
    design = json.loads(raw_bytes.decode('utf-8'))
    if not isinstance(design, dict):
        raise ValueError(f'{work_id}: design.json must be a JSON object')
    raw_sha = sha256(raw_bytes).hexdigest()

    # Fail-closed starter: never trust self-reported booleans in Builder-editable design.json.
    # Wire real EDA tool exit codes & parsed metrics here before requesting HG1 Freeze.
    if work_id == 'W_analog':
        headroom_uv = _req_int(design, 'headroom_uv', work_id)
        payload = {
            'schema': 'prism.work-measurement/v1',
            'work': work_id,
            'recipe': 'chip-analog-l3/v1',
            'corners': ['tt', 'ss', 'ff'],
            'checks': {
                'headroom': 'Fail',
                'drc': 'Fail',
                'lvs': 'Fail',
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
                'functional': 'Fail',
                'drc': 'Fail',
                'lvs': 'Fail',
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
