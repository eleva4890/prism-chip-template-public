"""Reference L1 Walking Skeleton Oracle (prism.l1-measurement/v1).

IMPORTANT (Fail-Closed Default):
This starter oracle ALWAYS reports an `unconnected_eda_oracle` blocker until you replace it
with your chip's real PDK / EDA L1 verification flow (e.g. ngspice, Yosys, Icarus Verilog).
Self-reported fields inside Builder-editable `workspace/cells/*/design.json` must NEVER be
trusted to pass an Atomic Gate or HG1 Walking Skeleton.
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
    blockers = [
        'unconnected_eda_oracle: replace verify/run_l1.py with your PDK/EDA L1 simulation flow before HG1 Freeze',
    ]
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
