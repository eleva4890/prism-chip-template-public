"""Reference Work Atomic Gate Oracle (prism.work-measurement/v1).

PRISM executes this script from the HG1-frozen commit inside a read-only scratch sandbox,
mounting only the Builder's allowed write_scope (workspace/cells/<WorkID>/).
Replace the placeholder checks with your PDK's ngspice / Yosys / Magic / KLayout / Netgen flow.
"""
from hashlib import sha256
import json
import os
from pathlib import Path


def main():
    work_id = os.environ['PRISM_WORK_ID']
    contract = json.loads(Path('governance/contract.json').read_text(encoding='utf-8'))
    design_path = Path(f'workspace/cells/{work_id}/design.json')
    raw_bytes = design_path.read_bytes()
    design = json.loads(raw_bytes.decode('utf-8'))
    raw_sha = sha256(raw_bytes).hexdigest()

    if work_id == 'W_analog':
        min_margin = int(contract['must']['W_analog']['min_margin_uv'])
        headroom_ok = int(design['headroom_uv']) >= min_margin
        payload = {
            'schema': 'prism.work-measurement/v1',
            'work': work_id,
            'recipe': 'chip-analog-l3/v1',
            'corners': ['tt', 'ss', 'ff'],
            'checks': {
                'headroom': 'Pass' if headroom_ok else 'Fail',
                'drc': 'Pass' if design.get('drc_clean', True) else 'Fail',
                'lvs': 'Pass' if design.get('lvs_clean', True) else 'Fail',
            },
            'metrics': {'headroom_uv': int(design['headroom_uv'])},
            'budget_usage': {
                'area_um2': int(design['area_um2']),
                'idd_ua': int(design['idd_ua']),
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
                'functional': 'Pass' if design.get('functional_pass', True) else 'Fail',
                'drc': 'Pass' if design.get('drc_clean', True) else 'Fail',
                'lvs': 'Pass' if design.get('lvs_clean', True) else 'Fail',
            },
            'metrics': {'cell_count': int(design.get('cell_count', 320))},
            'budget_usage': {
                'area_um2': int(design['area_um2']),
                'idd_ua': int(design['idd_ua']),
            },
            'artifacts': {'design_sha256': raw_sha},
        }
    else:
        raise ValueError(f'unsupported work_id: {work_id}')

    print(json.dumps(payload, sort_keys=True))


if __name__ == '__main__':
    main()
