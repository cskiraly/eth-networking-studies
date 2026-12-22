"""r844-sec210.py: the numbers of the proposed §2.10 (fullslot/notes/drafts/update-844-fold.md), from 844's logs in
run-844a/ and run-844b/. Run from pqspec/rarms with python3 -I.

For each payload condition (1.68 MB, 5.6 MB, 1.68 MB from a home builder) and each of gossipsub, paced disciplined
gossipsub, EIP-8529 and SEACAST, slot by slot over seeds 1024, 2048 and 3072, it prints:
- the 50/25 (home) and 100/50 (mid) tiers' nodes with the payload by 6 s, least-most over the seeds (n of 100);
- the 50/25 tier's payload p50 and p99 from release (ms), least-most over the seeds;
- for the home builder, the least share by 6 s over the other tiers (pools, vps, upper);
- the 50/25 tier's block by 3 s (n of 100) and the 100/50 tier's votes by 5 s (% of its pairs).
Every number is copied from a log line ("kind payload, tier home: ... from release p50 ... p99 ...; by the cutoff ...").
"""
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = ('1024', '2048', '3072')
ARMS = {'gossipsub': 'sm_gs_pq_*_rel3000_bgpqspec', 'paced disciplined gossipsub': 'sm_gx_',
        'EIP-8529': 'sm_gs_*_woofsk4_*', 'SEACAST': 'sm_sp2_*_kkcolumns21_*'}
CONDS = {'1.68 MB': '_pay1677293_{x}seed{s}.log', '5.6 MB': '_pay5584284_{x}seed{s}.log',
         '1.68 MB from a home builder': '_pay1677293_paypubhome_{x}seed{s}.log'}
LINE = re.compile(r'^\s+\S+:\d+:\s+(kind \w+, tier \w+|tier \w+ \(\d+\)): .*?(?:from release p50 (\S+) p90 \S+ '
                  r'p99 (\S+) .*?)?by the cutoff \([^)]*\) (\d+)/(\d+)')


def log(arm, cond, seed):
    fs = []
    for x in ('', 'exp*_'):
        fs += glob.glob(os.path.join(HERE, 'run-844?', 'logs', ARMS[arm] + '*' + CONDS[cond].format(x=x, s=seed)))
    fs = sorted(set(f for f in fs if '_vr' not in f))
    assert len(fs) == 1, (arm, cond, seed, fs)
    return fs[0]


def read(path):
    out, slot = {}, None
    for ln in open(path, errors='replace'):
        m = re.search(r'=== slot (\d)/4', ln)
        if m:
            slot = int(m.group(1))
            continue
        m = LINE.match(ln)
        if m and slot:
            lab = re.sub(r' \(\d+\)$', ' (votes)', m.group(1))
            out[(slot, lab)] = (m.group(2), m.group(3), int(m.group(4)), int(m.group(5)))
    return out


def ms(v):
    return None if v in (None, 'censored') else float(v[:-2]) / 1000 if v.endswith('ms') else float(v[:-1])


def rng(vals, fmt):
    vals = sorted(vals)
    return fmt(vals[0]) if vals[0] == vals[-1] else f'{fmt(vals[0])}-{fmt(vals[-1])}'


def main():
    for cond in CONDS:
        print(f'=== {cond}')
        for arm in ARMS:
            d = {s: read(log(arm, cond, s)) for s in SEEDS}
            print(f'  {arm}:')
            for slot in (1, 2, 3, 4):
                def n(lab):
                    return rng([d[s][(slot, lab)][2] for s in SEEDS], str) + \
                        f' of {d[SEEDS[0]][(slot, lab)][3]}'
                parts = [f'home payload by 6 s {n("kind payload, tier home")}',
                         f'mid {n("kind payload, tier mid")}']
                p50 = [ms(d[s][(slot, 'kind payload, tier home')][0]) for s in SEEDS]
                p99 = [ms(d[s][(slot, 'kind payload, tier home')][1]) for s in SEEDS]
                if None not in p50 + p99:
                    parts.append(f'home p50/p99 {rng(p50, "{:.2f}".format)} / {rng(p99, "{:.2f}".format)} s')
                if 'home builder' in cond:
                    least = min(d[s][(slot, f'kind payload, tier {t}')][2] / d[s][(slot, f'kind payload, tier {t}')][3]
                                for s in SEEDS for t in ('pools', 'vps', 'upper'))
                    parts.append(f'pools/vps/upper least {100 * least:.1f} %')
                parts.append(f'home block by 3 s {n("kind block, tier home")}')
                v = [d[s][(slot, 'tier mid (votes)')] for s in SEEDS]
                parts.append(f'mid votes by 5 s {rng([100 * x[2] / x[3] for x in v], "{:.1f}".format)} %')
                print(f'    slot {slot}: ' + '; '.join(parts))


if __name__ == '__main__':
    main()
