"""Binomial logistic regression, fitted separately by event.

Usage: python fit_shooting_logistic.py Biathlon_2026_Shooting.xlsx
Requires numpy, scipy, pandas, openpyxl, matplotlib.
Model: logit(p) = b0 + b1*(time-30) + b2*standing + b3*(time-30)*standing.
Inference: athlete-cluster sandwich covariance, CR1 small-sample correction,
normal 95% pointwise confidence intervals. This is not a random-effects model.
"""
from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import norm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


def fit_binomial(X, hits, trials):
    def objective(beta):
        eta = X @ beta
        return np.sum(trials*np.logaddexp(0, eta) - hits*eta)
    def gradient(beta):
        return X.T @ (trials*expit(X @ beta) - hits)
    def hessian(beta):
        p = expit(X @ beta)
        return X.T @ ((trials*p*(1-p))[:, None]*X)
    result = minimize(objective, np.zeros(X.shape[1]), jac=gradient,
                      hess=hessian, method='trust-exact', options={'gtol': 1e-7})
    if np.max(np.abs(gradient(result.x))) > 1e-5:
        raise RuntimeError('Model did not converge: '+str(result.message))
    assert np.linalg.eigvalsh(hessian(result.x)).min() > 0
    return result.x, hessian(result.x)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook', nargs='?', type=Path, default=Path(__file__).with_name('Biathlon_2026_Shooting.xlsx'))
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('Biathlon_Logistic_Accuracy_Curves.png'))
    args=parser.parse_args()
    bouts=pd.read_excel(args.workbook, sheet_name='Bouts')
    assert bouts[['athlete_id','event','position','shooting_time_s','hits','misses']].notna().all().all()
    assert (bouts.hits+bouts.misses).eq(5).all()
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':'#263343','axes.labelcolor':'#263343'})
    fig, axes=plt.subplots(2,2,figsize=(11.5,8),sharex=True,sharey=True)
    all_results={}
    for col,event in enumerate(['Men','Women']):
        d=bouts.loc[bouts.event.eq(event)].copy()
        t=d.shooting_time_s.to_numpy(float)
        z=t-30
        s=d.position.eq('Standing').to_numpy(float)
        X=np.column_stack([np.ones(len(d)), z, s, z*s])
        hits=d.hits.to_numpy(float)
        trials=(d.hits+d.misses).to_numpy(float)
        beta, information=fit_binomial(X,hits,trials)
        p=expit(X@beta)
        # Sum score contributions within each athlete, keeping all four bouts together.
        score=X*(hits-trials*p)[:,None]
        clusters=d.athlete_id.to_numpy()
        ids=np.unique(clusters)
        cluster_scores=np.array([score[clusters==a].sum(axis=0) for a in ids])
        bread=np.linalg.inv(information)
        n,k=X.shape; g=len(ids)
        correction=(g/(g-1))*((n-1)/(n-k))
        covariance=correction*bread@(cluster_scores.T@cluster_scores)@bread
        assert np.linalg.eigvalsh(covariance).min()>0
        se=np.sqrt(np.diag(covariance))
        event_result={'n_bouts':n,'n_athletes':g,'coefficients':dict(zip(['b0','b1','b2','b3'],beta.tolist())),
                      'cluster_standard_errors':se.tolist(),
                      'interaction_95ci':(beta[3]+np.array([-1,1])*1.96*se[3]).tolist(),
                      'interaction_wald_p':float(2*norm.sf(abs(beta[3]/se[3]))),'positions':{}}
        for row,position in enumerate(['Prone','Standing']):
            mask=d.position.eq(position).to_numpy()
            sj=float(position=='Standing')
            # Independent two-parameter fits check the interaction-model estimates.
            check_beta,_=fit_binomial(np.column_stack([np.ones(mask.sum()),z[mask]]),hits[mask],trials[mask])
            intercept=beta[0]+sj*beta[2]; slope=beta[1]+sj*beta[3]
            np.testing.assert_allclose(check_beta,[intercept,slope],rtol=1e-6,atol=1e-7)
            grid=np.linspace(t[mask].min(),t[mask].max(),200)
            Xg=np.column_stack([np.ones(len(grid)),grid-30,np.full(len(grid),sj),(grid-30)*sj])
            eta=Xg@beta
            eta_se=np.sqrt(np.einsum('ij,jk,ik->i',Xg,covariance,Xg))
            fitted=expit(eta); lower=expit(eta-1.96*eta_se); upper=expit(eta+1.96*eta_se)
            a=np.array([0,1,0,sj]); slope_se=np.sqrt(a@covariance@a)
            event_result['positions'][position]={'intercept_at_30s':float(intercept),'slope':float(slope),
                'slope_95ci':(slope+np.array([-1,1])*1.96*slope_se).tolist(),
                'p25':float(expit(intercept-5*slope)), 'p30':float(expit(intercept)),
                'observed_time_range':[float(t[mask].min()),float(t[mask].max())]}
            ax=axes[row,col]; color='#23669D' if row==0 else '#BA6130'
            ax.set_axisbelow(True);ax.grid(color='#E2E7ED',linewidth=.7)
            ax.scatter(t[mask],100*hits[mask]/trials[mask],s=21,color=color,alpha=.2,linewidths=0)
            ax.fill_between(grid,100*lower,100*upper,color=color,alpha=.16,linewidth=0)
            ax.plot(grid,100*fitted,color=color,linewidth=2.6)
            ax.set_title(f'{event} · {position}',loc='left',fontsize=13,fontweight='bold',pad=10)
            ax.set_xlim(10,70);ax.set_ylim(-5,105);ax.set_xticks(np.arange(10,71,10));ax.set_yticks(np.arange(0,101,20))
            ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
            for side in ['top','right']:ax.spines[side].set_visible(False)
            for side in ['bottom','left']:ax.spines[side].set_color('#BAC4CF')
            ax.tick_params(length=0,pad=7,colors='#596577')
            if row==1:ax.set_xlabel('Shooting time per bout (seconds)',labelpad=10)
            if col==0:ax.set_ylabel('Accuracy / predicted hit probability',labelpad=10)
        all_results[event]=event_result
    fig.suptitle('Fitted time–accuracy relationships',x=.08,y=.97,ha='left',fontsize=20,fontweight='bold')
    fig.text(.08,.912,'Binomial logistic regression · Time × position interaction · Separate models for men and women',fontsize=10,color='#596577')
    fig.subplots_adjust(left=.09,right=.97,bottom=.17,top=.835,hspace=.35,wspace=.12)
    fig.text(.08,.075,'Lines: fitted hit probabilities. Shading: approximate 95% pointwise confidence intervals, clustered by athlete.',fontsize=9,color='#596577')
    fig.text(.08,.046,'Faint points: observed bout accuracy. Curves stop at each group’s observed time range. All 716 bouts included.',fontsize=9,color='#596577')
    fig.text(.08,.017,'Source: supplied Shooting tables. This initial model estimates associations; it does not isolate the effect of slowing down.',fontsize=9,color='#596577')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(args.output,dpi=220,facecolor='white');plt.close(fig)
    print(json.dumps(all_results,indent=2))
    print(f'Saved figure: {args.output}')


if __name__=='__main__':main()
