"""Reproduce the 2022 Olympic Individual shooting analysis and comparison.

Run: python analyze_biathlon_2022.py [--reference-2026 path/to/2026.xlsx]
Requirements: numpy, pandas, scipy, matplotlib; openpyxl only to read a reference XLSX.
Inputs: source_files/men_2022_shooting.txt and women_2022_shooting.txt.
Outputs: CSV/JSON data and PNG/PDF plots. Excel authoring is a separate JS builder.
The website-verified repair to Zhang's final time is recorded, never imputed.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import norm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
URLS = {sex: 'https://www.realbiathlon.com/races.html?raceId=BT2122SWRLOG__S'
        + ('M' if sex == 'Men' else 'W')
        + 'IN&year=2022&level=1&discipline=Total&category=shooting&relative=total'
          '&overview=false&min=120&chart=false&stat=&rank=false&movingavg=none&localtime=false&compare=total'
        for sex in ['Men', 'Women']}
DATES = {'Men': '2022-02-08', 'Women': '2022-02-07'}


def seconds(text):
    if not text:
        return None
    parts = text.split(':')
    return float(parts[0]) if len(parts) == 1 else 60 * float(parts[0]) + float(parts[1])


def parse_source(path, event):
    raw = path.read_text(encoding='utf-8-sig')
    lines = [(i+1, line.strip()) for i, line in enumerate(raw.splitlines()) if line.strip()]
    header = re.compile(r'^\d+\t\d+\t[^\t]+\t[^\t]+\t[A-Z]{3}$')
    starts = [i for i, (_, line) in enumerate(lines) if header.fullmatch(line)]
    assert starts and all(line.startswith('Rank\t') for _, line in lines[:starts[0]])
    rows, shots, issues = [], [], []
    for begin, end in zip(starts, starts[1:] + [len(lines)]):
        block = lines[begin:end]
        rank, bib, family, given, nation = block[0][1].split('\t')
        assert len(block) in (13, 14), (family, len(block))
        athlete = f'{event[0]}{int(bib):03d}'
        for j in range(4):
            int_line, interval_text = block[2+3*j]
            code = block[3+3*j][1]
            assert re.fullmatch('[0-5]{5}', code), (athlete, code)
            nonzero = [int(x) for x in code if x != '0']
            assert len(nonzero) == len(set(nonzero)), (athlete, code)
            vals = [float(x) for x in re.findall(r'(\d+(?:\.\d+)?)s', interval_text)]
            assert len(vals) in (4, 5) and min(vals) > 0
            time_line = block[4+3*j][1] if 4+3*j < len(block) else ''
            source_time = seconds(time_line.split('\t')[0])
            used_time = source_time
            time_status = 'source_text'
            note = ''
            if source_time is None:
                assert event == 'Men' and int(bib) == 64 and j == 3 and family == 'Zhang'
                used_time = 32.5
                time_status = 'verified_website_repair'
                note = 'Final Time absent at end of uploaded text; 32.5 s verified in RealBiathlon Shooting row.'
                issues.append(dict(event=event, athlete_id=athlete, athlete=f'{given} {family}',
                    bout=j+1, issue='Missing total time in text', action=note, source_line=int_line,
                    source_url=URLS[event]))
            lane = int(block[1][1]) if j == 0 else int(block[1+3*j][1].split('\t')[1])
            assert used_time > 0 and 1 <= lane <= 30
            complete = len(vals) == 5
            if not complete:
                issues.append(dict(event=event, athlete_id=athlete, athlete=f'{given} {family}',
                    bout=j+1, issue='Only four displayed intervals',
                    action='Retain raw sequence; chronological interval fields and interval sums blank. Retain bout in total-time model.',
                    source_line=int_line, source_url=URLS[event]))
            row = dict(athlete_id=athlete, event=event, bout=j+1,
                position='Prone' if j % 2 == 0 else 'Standing', shooting_time_s=used_time,
                hits=len(nonzero), misses=5-len(nonzero), accuracy=len(nonzero)/5,
                standing=j % 2, late_bout=int(j >= 2), family_name=family, given_name=given,
                nation=nation, bib=int(bib), lane=lane, target_code=code,
                **{f'shot_{k+1}_interval_s': vals[k] if complete else None for k in range(5)},
                source_rank=int(rank), interval_count=len(vals),
                interval_status='complete' if complete else 'incomplete_ambiguous',
                source_interval_text=interval_text, year=2022, race_date=DATES[event],
                source_total_time_s=source_time, time_status=time_status,
                first_to_fifth_s=round(sum(vals[1:]), 1) if complete else None,
                sum_intervals_s=round(sum(vals), 1) if complete else None,
                source_file=path.name, source_line=int_line, data_note=note)
            rows.append(row)
            for k in range(1, 6):
                shots.append(dict(athlete_id=athlete, event=event, bout=j+1,
                    position=row['position'], shot_number=k, hit=int(k in nonzero),
                    target_index_hit=code.index(str(k))+1 if k in nonzero else None,
                    interval_s=vals[k-1] if complete else None,
                    interval_status=row['interval_status'], target_code=code,
                    family_name=family, given_name=given, nation=nation, bib=int(bib),
                    year=2022, race_date=DATES[event], source_line=int_line))
    return rows, shots, issues, hashlib.sha256(path.read_bytes()).hexdigest()


def fit_binomial(X, hits):
    def obj(b):
        z = X @ b
        return np.sum(5*np.logaddexp(0, z) - hits*z)
    def grad(b):
        return X.T @ (5*expit(X @ b) - hits)
    def hess(b):
        p = expit(X @ b)
        return X.T @ ((5*p*(1-p))[:, None]*X)
    result = minimize(obj, np.zeros(X.shape[1]), jac=grad, hess=hess,
                      method='trust-exact', options={'gtol': 1e-7})
    error = float(np.max(np.abs(grad(result.x))))
    assert error < 1e-5, (result.message, error)
    information = hess(result.x)
    assert np.linalg.eigvalsh(information).min() > 0
    return result.x, information, error


def models(df, year):
    fitted, summaries, coefficients, curves = {}, [], [], []
    for event in ['Men', 'Women']:
        d = df[df.event.eq(event)].copy()
        t = d.shooting_time_s.to_numpy(float)
        s = d.position.eq('Standing').to_numpy(float)
        X = np.column_stack([np.ones(len(d)), t-30, s, (t-30)*s])
        h = d.hits.to_numpy(float)
        b, I, error = fit_binomial(X, h)
        p = expit(X @ b)
        scores = X * (h-5*p)[:, None]
        ids = d.athlete_id.to_numpy()
        unique = np.unique(ids)
        Ug = np.array([scores[ids == a].sum(axis=0) for a in unique])
        n, k = X.shape
        g = len(unique)
        bread = np.linalg.inv(I)
        V = g/(g-1)*(n-1)/(n-k)*bread @ (Ug.T @ Ug) @ bread
        assert np.linalg.eigvalsh(V).min() > 0
        se = np.sqrt(np.diag(V))
        fitted[event] = dict(year=year, n_bouts=n, n_athletes=g, beta=b.tolist(),
            covariance=V.tolist(), cluster_standard_errors=se.tolist(),
            interaction_p=float(2*norm.sf(abs(b[3]/se[3]))), max_abs_gradient=error)
        for i in range(4):
            coefficients.append(dict(year=year, event=event, coefficient=f'beta_{i}',
                estimate=b[i], cluster_se=se[i], ci_low=b[i]-1.96*se[i],
                ci_high=b[i]+1.96*se[i], wald_p=2*norm.sf(abs(b[i]/se[i]))))
        for position in ['Prone', 'Standing']:
            sj = int(position == 'Standing')
            mask = d.position.eq(position).to_numpy()
            c = np.array([0, 1, 0, sj])
            A, B = b[0]+sj*b[2], b[1]+sj*b[3]
            Bse = np.sqrt(c @ V @ c)
            independent, _, _ = fit_binomial(np.column_stack([np.ones(mask.sum()), t[mask]-30]), h[mask])
            np.testing.assert_allclose(independent, [A, B], atol=1e-7, rtol=1e-6)
            P25, P30 = expit(A-5*B), expit(A)
            summaries.append(dict(year=year, event=event, position=position,
                n_athletes=d.loc[mask, 'athlete_id'].nunique(), n_bouts=int(mask.sum()),
                n_shots=int(5*mask.sum()), hits=int(h[mask].sum()),
                observed_accuracy=float(h[mask].mean()/5), mean_time_s=float(t[mask].mean()),
                min_time_s=float(t[mask].min()), max_time_s=float(t[mask].max()),
                intercept_at_30s=float(A), slope_per_s=float(B),
                intercept_at_0s=float(A-30*B), cluster_slope_se=float(Bse),
                slope_ci_low=float(B-1.96*Bse), slope_ci_high=float(B+1.96*Bse),
                slope_wald_p=float(2*norm.sf(abs(B/Bse))),
                p25=float(P25), p30=float(P30), change_25_to_30_pp=float(100*(P30-P25)),
                cost25_s=float(25+300*(1-P25)), cost30_s=float(30+300*(1-P30)),
                cost_change_25_to_30_s=float(5+300*(P25-P30))))
            for tt in np.linspace(t[mask].min(), t[mask].max(), 250):
                curves.append(dict(year=year, event=event, position=position,
                    shooting_time_s=float(tt), predicted_hit_probability=float(expit(A+B*(tt-30)))))
    return fitted, pd.DataFrame(summaries), pd.DataFrame(coefficients), pd.DataFrame(curves)


def setup_figure(title, subtitle, xlim):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,
                        'text.color':'#263343','axes.labelcolor':'#263343'})
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8), sharex=True, sharey=True)
    fig.suptitle(title, x=.08, y=.975, ha='left', fontsize=21, fontweight='bold')
    fig.text(.08, .915, subtitle, fontsize=11, color='#596577')
    fig.subplots_adjust(left=.09, right=.97, bottom=.15, top=.835, hspace=.33, wspace=.12)
    for c, event in enumerate(['Men', 'Women']):
        for r, pos in enumerate(['Prone', 'Standing']):
            ax = axes[r, c]
            ax.set_title(f'{event} · {pos}', loc='left', fontsize=13, fontweight='bold', pad=10)
            ax.set_xlim(xlim); ax.set_ylim(-5,105)
            ax.set_yticks(np.arange(0,101,20)); ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
            ax.grid(color='#E2E7ED',linewidth=.7); ax.set_axisbelow(True)
            for side in ['top','right']: ax.spines[side].set_visible(False)
            for side in ['bottom','left']: ax.spines[side].set_color('#BAC4CF')
            ax.tick_params(length=0, pad=6, colors='#596577')
            if r == 1: ax.set_xlabel('Reported shooting time per bout (seconds)', labelpad=10)
            if c == 0: ax.set_ylabel('Accuracy / hit probability', labelpad=10)
    return fig, axes


def save_figure(fig, stem):
    fig.savefig(ROOT/f'{stem}.png', dpi=220, facecolor='white')
    fig.savefig(ROOT/f'{stem}.pdf', facecolor='white')
    plt.close(fig)


def plots(bouts, summaries, curves):
    maximum = 10*np.ceil(bouts.shooting_time_s.max()/10)
    for fitted in [False, True]:
        title = '2022 shooting time and accuracy' if not fitted else '2022 fitted time–accuracy relationships'
        subtitle = 'Beijing Olympic Individual events · One point represents one five-shot bout'
        fig, axes = setup_figure(title, subtitle, (10,maximum))
        for c,event in enumerate(['Men','Women']):
            for r,pos in enumerate(['Prone','Standing']):
                d=bouts[bouts.event.eq(event) & bouts.position.eq(pos)]
                ax=axes[r,c]; color=['#23669D','#BA6130'][r]
                # Exact coordinates: alpha exposes overlapping discrete outcomes without jitter.
                ax.scatter(d.shooting_time_s, 100*d.accuracy, s=27, color=color,
                           alpha=.23 if fitted else .48, linewidths=0)
                if fitted:
                    cv=curves[curves.year.eq(2022)&curves.event.eq(event)&curves.position.eq(pos)]
                    ax.plot(cv.shooting_time_s, 100*cv.predicted_hit_probability, color=color,lw=2.8)
                ax.text(.97,.07,f'{len(d)} bouts',transform=ax.transAxes,ha='right',fontsize=10,color='#596577')
        fig.text(.08,.065, 'All 712 bouts included. Time uses the separate source Time column; incomplete interval sequences are flagged.', fontsize=9,color='#596577')
        fig.text(.08,.032, 'Lines describe associations, not the causal effect of slowing down.' if fitted else
                 'Points are plotted at their exact values; overlapping observations appear darker.',fontsize=9,color='#596577')
        save_figure(fig, 'Biathlon_2022_Logistic_Curves' if fitted else 'Biathlon_2022_Scatter')
    if summaries.year.nunique()>1:
        fig,axes=setup_figure('Comparing Olympic shooting relationships',
             'Same binomial logistic model in 2022 and 2026 · Separate models for men and women',(10,70))
        for c,event in enumerate(['Men','Women']):
            for r,pos in enumerate(['Prone','Standing']):
                ax=axes[r,c]
                if c == 0: ax.set_ylabel('Predicted hit probability', labelpad=10)
                for year,color,style in [(2022,'#23669D','-'),(2026,'#BA6130','--')]:
                    cv=curves[curves.year.eq(year)&curves.event.eq(event)&curves.position.eq(pos)]
                    ax.plot(cv.shooting_time_s,100*cv.predicted_hit_probability,color=color,ls=style,lw=2.7,label=str(year))
                ax.legend(frameon=False,loc='lower left',ncol=2,fontsize=10)
        fig.text(.08,.065,'Curves stop at each group’s observed time range. Differences between years are descriptive comparisons.',fontsize=9,color='#596577')
        fig.text(.08,.032,'A fitted downward trend does not establish that deliberately shooting faster improves accuracy.',fontsize=9,color='#596577')
        save_figure(fig,'Biathlon_2022_vs_2026')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference-2026',type=Path)
    args=parser.parse_args()
    DATA.mkdir(exist_ok=True)
    rows,shots,issues,manifest=[],[],[],{}
    for event in ['Men','Women']:
        path=ROOT/'source_files'/f'{event.lower()}_2022_shooting.txt'
        a,b,c,sha=parse_source(path,event); rows+=a;shots+=b;issues+=c
        manifest[event]={'source_file':path.name,'sha256':sha,'url':URLS[event], 'race_date':DATES[event],
                         'original_uploaded_filename':f'Olympic Winter Games - 2022-02-08 0930 - {event} Shooting.txt'}
    bouts=pd.DataFrame(rows); shots=pd.DataFrame(shots); issues=pd.DataFrame(issues)
    assert bouts.groupby('athlete_id').size().eq(4).all()
    assert not bouts.duplicated(['event','bib','bout']).any()
    assert bouts.groupby('event').size().to_dict()=={'Men':368,'Women':344}
    assert (bouts.hits+bouts.misses).eq(5).all()
    assert shots.groupby(['athlete_id','bout']).hit.sum().tolist()==bouts.sort_values(['athlete_id','bout']).hits.tolist()
    assert bouts.shooting_time_s.notna().all()
    assert bouts.interval_count.value_counts().to_dict()=={5:710,4:2}
    bouts.to_csv(DATA/'bouts_2022.csv',index=False)
    shots.to_csv(DATA/'shots_2022.csv',index=False)
    issues.to_csv(DATA/'data_issues_2022.csv',index=False)
    results,summary,coefficients,curves=models(bouts,2022)
    all_results={'2022':results}; all_s=[summary];all_c=[coefficients];all_curves=[curves]
    # Both sensitivity checks keep the specified time definition and model.
    sensitivity={}
    for label,subset in [('omit_repaired_time',bouts[bouts.time_status.eq('source_text')]),
                         ('complete_intervals_only',bouts[bouts.interval_count.eq(5)])]:
        _,ss,_,_=models(subset,2022)
        sensitivity[label]=ss[['event','position','n_bouts','slope_per_s','p25','p30']].to_dict('records')
    if args.reference_2026:
        ref=(pd.read_excel(args.reference_2026,sheet_name='Bouts',dtype={'target_code':str})
             if args.reference_2026.suffix.lower()=='.xlsx' else pd.read_csv(args.reference_2026,dtype={'target_code':str}))
        assert ref[['athlete_id','event','position','shooting_time_s','hits']].notna().all().all()
        assert len(ref)==716
        ref.to_csv(DATA/'bouts_2026_reference.csv',index=False)
        rr,ss,cc,cv=models(ref,2026);all_results['2026']=rr;all_s.append(ss);all_c.append(cc);all_curves.append(cv)
    summary=pd.concat(all_s,ignore_index=True);coefficients=pd.concat(all_c,ignore_index=True);curves=pd.concat(all_curves,ignore_index=True)
    summary.to_csv(DATA/'model_summary.csv',index=False)
    coefficients.to_csv(DATA/'model_coefficients.csv',index=False)
    curves.to_csv(DATA/'fitted_curves.csv',index=False)
    (DATA/'model_results.json').write_text(json.dumps({'models':all_results,'sensitivity':sensitivity,'sources':manifest},indent=2))
    clean=lambda d: json.loads(d.to_json(orient='records'))
    (DATA/'workbook_data.json').write_text(json.dumps({'bouts':clean(bouts),'shots':clean(shots),
        'issues':clean(issues),'summary':clean(summary),'coefficients':clean(coefficients),'models':all_results,'sources':manifest},indent=2))
    plots(bouts,summary,curves)
    print(summary[['year','event','position','n_bouts','observed_accuracy','mean_time_s','slope_per_s','slope_wald_p','p25','p30','cost_change_25_to_30_s']].to_string(index=False))
    print('Interaction p-values:', {y:{e:r['interaction_p'] for e,r in d.items()} for y,d in all_results.items()})
    print('Sensitivity:',json.dumps(sensitivity,indent=2))


if __name__=='__main__':
    main()
