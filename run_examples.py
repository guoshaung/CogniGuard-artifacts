"""Exercise the released engine on two saved simulation instances without any network access."""
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import json

from experiments.v41_core_engine.engine.instance import Instance
from experiments.v43_robust_prior.robust import CG, audit, plan, reweight
from experiments.v30_real_privacy.rp import mech
from cogniguard.governance.reconstruction import check_release
from cogniguard.governance.targets import ProtectedTarget, TargetRegistry


def decode(x):
    if isinstance(x, list):
        return tuple(map(decode, x))
    if isinstance(x, dict):
        if 'fraction' in x:
            return F(*x['fraction'])
        if 'pairs' in x:
            return {decode(k): decode(v) for k, v in x['pairs']}
        if 'set' in x:
            return frozenset(map(decode, x['set']))
        raise ValueError('Unexpected tagged field')
    return x


def controller(path):
    payload = json.loads(path.read_text(encoding='utf-8'))
    inst = Instance(**{k: decode(v) for k, v in payload.items()})
    ref = inst.prior
    # A second, positive prior for the example only. It is not the experiment grid.
    extra = (ref[0] - ref[0] / 10, ref[1] + ref[0] / 10) + ref[2:]
    if extra == ref or sum(extra) != 1:
        raise ValueError("Expected a second positive prior")
    for mode, others in [('default', []), ('robust', [extra])]:
        trees, _, stats = plan(inst, ref, others, CG)
        if not all(sum(layer.values()) == 1 for layer in trees):
            raise ValueError('Tree mass is not conserved')
        for p in [ref] + others:
            report = audit(replace(inst, prior=p), reweight(trees, ref, p))
            if report['joint_mass_gt_0.0'] != 0:
                raise ValueError(report)
            if p == ref:
                print(path.stem, mode, 'LPs', stats['n_lp'], 'utility', round(report['U_mean'], 6))


def components():
    first, second = ('asset', 'issue'), ('asset', 'evidence')
    registry = TargetRegistry([ProtectedTarget('pair', 'owner', 'org', (frozenset([first, second]),))])
    history = {'recipient-A': frozenset([first])}
    for k, expected in [(1, True), (2, False)]:
        verdict = check_release(registry, 'recipient-B', [second], history, k)
        if verdict.safe != expected:
            raise ValueError(verdict)
    world = mech.fit_world(mech.XS, [int(x[0] > 0) for x in mech.XS])
    policy = mech.build_lp_policy(world, 'cap', 0.75, mech.ALL_COAL)
    by_coalition, _ = mech.in_model_audit(world, policy)
    if max(v['max_post'] for v in by_coalition.values()) > 0.75 + mech.CHECK_TOL:
        raise ValueError('Attribute cap exceeded')
    print('Witness and attribute checks passed')


if __name__ == '__main__':
    components()
    for stem in ('v29_703000', 'v32_833000'):
        controller(Path(__file__).resolve().parent / 'examples' / (stem + '.json'))
