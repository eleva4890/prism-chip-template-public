"""Reference L1 Walking Skeleton Oracle (prism.l1-measurement/v1).

Replace the placeholder calculation below with your target PDK / EDA toolchain
(e.g. ngspice, Yosys, Icarus Verilog) while keeping the JSON output contract unchanged.
"""
from hashlib import sha256
import json
from pathlib import Path


def main():
    contract = json.loads(Path('governance/contract.json').read_text(encoding='utf-8'))
    analog = json.loads(Path('workspace/cells/W_analog/design.json').read_text(encoding='utf-8'))
    digital = json.loads(Path('workspace/cells/W_digital/design.json').read_text(encoding='utf-8'))

    min_margin = int(contract['must']['W_analog']['min_margin_uv'])
    margin_uv = int(analog['headroom_uv']) - min_margin
    blockers = []
    if margin_uv < 0:
        blockers.append('analog_headroom_below_must')
    if int(analog['area_um2']) > int(contract['must']['W_analog']['area_um2_max']):
        blockers.append('analog_area_exceeds_limit')
    if int(digital['area_um2']) > int(contract['must']['W_digital']['area_um2_max']):
        blockers.append('digital_area_exceeds_limit')

    raw_digest = sha256(
        json.dumps({'analog': analog, 'digital': digital}, sort_keys=True).encode('utf-8')
    ).hexdigest()
    result = {
        'schema': 'prism.l1-measurement/v1',
        'recipe': 'chip-template-l1/v1',
        'corners': ['tt'],
        'metrics': {
            'analog_margin_uv': margin_uv,
            'analog_area_um2': int(analog['area_um2']),
            'digital_area_um2': int(digital['area_um2']),
        },
        'blockers': blockers,
        'raw_sha256': raw_digest,
        'visuals': [],
    }
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
