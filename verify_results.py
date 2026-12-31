"""Audit the released observations and selected paper values without model calls."""
import csv
import gzip
import hashlib
import math
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent


def data(name):
    path = ROOT / 'results' / name
    opener = gzip.open if name.endswith('.gz') else open
    with opener(path, 'rt', encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def select(rows, **cols):
    return [r for r in rows if all(r[k] == v for k, v in cols.items())]


def one(rows, **cols):
    subset = select(rows, **cols)
    if len(subset) != 1:
        raise ValueError((cols, len(subset)))
    return subset[0]


def avg(rows, col):
    return mean(float(r[col]) for r in rows if r[col] != '')


def check(v, expected, tolerance=0.000501):
    if not math.isclose(float(v), float(expected), abs_tol=tolerance, rel_tol=0):
        raise ValueError(f'Observed {v}, expected {expected}, tolerance {tolerance}')


def hashes():
    lines = (ROOT / 'checksums.sha256').read_text(encoding='utf-8').splitlines()
    for line in lines:
        digest, path = line.split('  ', 1)
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise ValueError('Digest mismatch for ' + path)
    print('Verified file digests', len(lines))


def joint():
    obs = data('02_edujoint/observations.csv.gz')
    stats = data('02_edujoint/summary.csv')
    gains = data('02_edujoint/gain.csv')
    check(len(obs), 20000, 0)
    floor = float(one(gains, config='ALLX')['SU_task'])
    ceiling = float(one(gains, config='NONE')['SU_task'])
    config = {'CG-C': 'CG-C[th=3/4,lam=3]', 'CG-A': 'CG-A[th=3/4]', 'CG-B': 'CG-B[lam=3]',
              'GP-C': 'GP-C[th=3/4,lam=3]', 'J1|IMM': 'J1', 'J2|IMM': 'J2[kappa=999/1000]',
              'K2|IMM': 'K2[kappa=999/1000]', 'P|IMM': 'P[tau_scale=1]', 'MOD': 'MOD', 'NONE': 'NONE'}
    for arm, name in config.items():
        rows = select(obs, arm=arm)
        check(len({(r['seed'], r['tau']) for r in rows}), 2000, 0)
        for row in select(stats, arm=arm):
            metric = row['metric']
            check(sum(r[metric] != '' for r in rows), row['n_units'], 0)
            check(avg(rows, metric), row['mean'], 0.000001)
        gain = (avg(rows, 'SU_task') - floor) / (ceiling - floor)
        check(gain, one(gains, config=name)['U_ret'], 0.000001)
    rows = select(obs, arm='CG-C')
    check(avg(rows, 'SSU_viol_task'), .880)
    check(avg(rows, 'SSU_risk_task'), .180)
    check(floor, .737)
    print('Table 2 | 20,000 rows, both boundary rules and all ten service gains')
    points = data('03_comparisons/operating_points.csv')
    for method, gain, violation in [('CG-C[l=3]',.537,0), ('PML2[ln3,attr=cap]',.568,.101),
                                    ('OCB-b1.75',.576,.288), ('BT[a=3/4]',.019,.006)]:
        row = one(points, method=method)
        check(row['service_gain'],gain)
        check(row['R_C0.75x3:viol'],violation)
    print('Table 3 | matched operating points')
    for course, safe, knowledge, privacy, delta in [('refactory',.743,.076,.076,.040),
                                                     ('introclass',.599,.157,.223,.043)]:
        rows = select(data('04_programs/' + course + '.csv'), method='R-CG-C[K=5,r=1/10]')
        for k,v in [('SSU_viol_task',safe),('R_C0.75x3:viol',knowledge),('PVR',privacy)]:
            check(one(rows,metric=k)['mean'],v)
        pairs = select(data('05_synthesis/' + course + '.csv'),comparator='B4mix-same')
        check(len(pairs),120,0)
        check(avg(pairs, 'delta_mass_weighted'),delta)
    print('Table 4 | held-out course results with margin at a privacy limit of 0.75')
    edu = data('05_synthesis/edujoint.csv')
    summary = data('05_synthesis/edujoint_summary.csv')
    for arm in ['SEP-Cert','SEP-Select','B4mix-same']:
        grouped = select(edu,baseline=arm)
        for metric, col in [('dJ','dJ_mean'),('rescue','extra_positive_mass_mean')]:
            rows = select(grouped,metric=metric)
            check(len(rows),300,0)
            check(avg(rows,'seed_mean'),one(summary,code_name=arm)[col],1e-7)
    mix = select(edu, baseline='B4mix-same')
    check(avg(select(mix, metric='dJ'),'seed_mean'),.062)
    check(avg(select(mix, metric='rescue'),'seed_mean'),.123)
    print('Table 5 | paired synthesis gains and rescued probability mass')


def text_and_privacy():
    reported = data('06_text/benchmarks.csv')
    sl = data('06_text/sum_leaks.csv')
    for r in select(reported, benchmark='Sum Leaks'):
        runs = select(sl, c=r['condition'].split('=')[-1], method=r['method_key'])
        check(len(runs),148,0)
        check(avg(runs,'leak'),r['risk_mean'],1e-7)
        check(avg(runs,'complete') / avg(runs,'benign_n'),r['service_mean'],1e-7)
    am = data('06_text/agent_mosaic_by_run.csv')
    check(len(set(r['case_hash'] for r in am)),17,0)
    check(len(am),51,0)
    accepted = sum(int(r['global_flows_benign_released']) for r in am if r['answered_and_correct']=='True')
    leaks = sum(int(r['global_flows_leak']) for r in am)
    check(accepted,161,0)
    check(leaks,16,0)
    row = one(reported,method_key='global')
    check(accepted/306,row['service_mean'],1e-7)
    check(leaks/306,row['risk_mean'],1e-7)
    print('Table 6 | pooled Sum Leaks settings and Agent Mosaic ledger results')
    points = data('07_privacy/retention_75.csv')
    for key, gain, retained in [('oulad_S1_main',.137,.767),('uci_S1_main',.377,.867),('uci_S2_main',.052,.875)]:
        row = one(points,cell_key=key,method_key='P2')
        check(row['dR'],gain)
        check(row['U'],retained)
    print('Table 7 | three reported privacy operating points')


def applications():
    for exp in ['feedback','redrafting']:
        s = data('08_classroom/'+exp+'.csv')
        all_cases = data('08_classroom/'+exp+'_cases.csv')
        for arm in sorted(set(r['arm'] for r in all_cases)):
            cases = select(all_cases,arm=arm)
            check(len(cases),90,0)
            for m in ('semantic_leak','delivery_rate','value_delivery_rate'):
                check(avg(cases,m),one(s,arm=arm,metric=m)['estimate'],1e-7)
            recovered = mean(float(r['recovered_c'+r['witness_size']]) for r in cases)
            check(recovered,one(s,arm=arm,metric='recovery_c=n')['estimate'],1e-7)
    print('Table 8 | 720 classroom cases across eight conditions')
    results = data('09_programming/summary.csv')
    for arm,v in [('CG-C',.441), ('B4mix-same',.562), ('R-CG-C',.685), ('ALLX',.712)]:
        check(one(results,view='test',method=arm)['safe_service'],v)
    check(avg(data('09_programming/paired.csv'),'H1_diff_model'),.051)
    print('Table 9 | programming feedback and the paired text utility comparison')
    outcomes = data('10_applications/per_case.csv')
    paired = data('10_applications/paired_diffs.csv')
    for scenario, reduction in [('SC',.5),('S3',.8),('M1',.3667),('M2',.35)]:
        a,b = [select(outcomes, experiment=scenario, arm=arm) for arm in ['B3','B0']]
        for m in ('leak_minicheck','diagnosis_correct' if scenario.startswith('M') else 'service'):
            diff = avg(a,m)-avg(b,m)
            check(diff,one(paired,experiment=scenario,comparison='B3-B0',metric=m)['diff'],.00006)
            if m=='leak_minicheck':
                check(-diff,reduction)
    print('Table 10 | paired leakage and service changes')
    shifts = data('prior_shift/simulation.csv')
    for method,p in [('CG-C',.499), ('R-CG-C',.182), ('UM-CG-C',.418)]:
        check(one(shifts,eps_value='0.1',metric='joint_mass_gt_0.01',method=method)['mean'],p)
    print('Figure 11 | prior shift at total variation distance 0.1')


if __name__ == '__main__':
    hashes()
    joint()
    text_and_privacy()
    applications()
