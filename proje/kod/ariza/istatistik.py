from itertools import combinations
import numpy as np
from scipy.stats import ttest_rel,t
from scipy.special import gammaln

FIELDS=['C_area_pct','R_sink_pct','R_alive_pct','C_eff_pct','component_count','articulation_count','articulation_sensor_count','sink_critical_sensor_count','edge_count','mean_hops','failed_count','fully_connected_alive']

def bootstrap_weights(n,resamples,seed):
    return np.random.default_rng(seed).multinomial(n,np.full(n,1/n),size=resamples).astype(np.float64)/n

def holm(pvalues):
    p=np.asarray(pvalues,float);order=np.argsort(p);adjusted=np.empty(len(p));last=0.
    for rank,index in enumerate(order):last=max(last,(len(p)-rank)*p[index]);adjusted[index]=min(1.,last)
    return adjusted.tolist()

def summary_from_clusters(array,weights):
    """array: layout seed x repeated trials; resample whole layout means."""
    a=np.asarray(array,dtype=float)
    if a.ndim!=2:raise ValueError('Yerlesim x tekrar matrisi gerekli')
    valid=np.isfinite(a);n=int(valid.sum());flat=a[valid]
    if not n:return dict(n=0,clusters=0,mean=None,std=None,min=None,max=None,ci95=None)
    totals=np.where(valid,a,0).sum(axis=1);sizes=valid.sum(axis=1)
    cluster_means=np.divide(totals,sizes,out=np.full(a.shape[0],np.nan),where=sizes>0)
    valid_clusters=np.isfinite(cluster_means)
    # Trial-weighted ratio handles null mean_hops/R_alive without replacing them by zero.
    denom=weights@sizes;numer=weights@totals
    boot=np.divide(numer,denom,out=np.full(len(weights),np.nan),where=denom>0)
    boot=boot[np.isfinite(boot)]
    ci=np.quantile(boot,[.025,.975]).tolist() if len(boot) else None
    return dict(n=n,clusters=int(valid_clusters.sum()),mean=float(flat.mean()),std=float(flat.std(ddof=1)) if n>1 else 0.,
      min=float(flat.min()),max=float(flat.max()),ci95=ci,cluster_mean_std=float(cluster_means[valid_clusters].std(ddof=1)) if valid_clusters.sum()>1 else 0.,
      bootstrap_valid_resamples=len(boot))

def summarize_records(records,weights):
    seeds=sorted({r['layout_seed'] for r in records});groups={s:[] for s in seeds}
    for r in records:groups[r['layout_seed']].append(r)
    width=max(map(len,groups.values()));out={};cube=np.full((len(seeds),width,len(FIELDS)),np.nan)
    for i,seed in enumerate(seeds):
        for j,r in enumerate(groups[seed]):cube[i,j,:]=[r[f] if r[f] is not None else np.nan for f in FIELDS]
    valid=np.isfinite(cube);totals=np.where(valid,cube,0).sum(axis=1);sizes=valid.sum(axis=1)
    numer=weights@totals;denom=weights@sizes
    boot=np.divide(numer,denom,out=np.full_like(numer,np.nan),where=denom>0)
    for k,field in enumerate(FIELDS):
        flat=cube[:,:,k][valid[:,:,k]];b=boot[:,k];b=b[np.isfinite(b)]
        cm=np.divide(totals[:,k],sizes[:,k],out=np.full(len(seeds),np.nan),where=sizes[:,k]>0);cm=cm[np.isfinite(cm)]
        out[field]=dict(n=len(flat),clusters=len(cm),mean=float(flat.mean()) if len(flat) else None,
          std=float(flat.std(ddof=1)) if len(flat)>1 else 0. if len(flat) else None,
          min=float(flat.min()) if len(flat) else None,max=float(flat.max()) if len(flat) else None,
          ci95=np.quantile(b,[.025,.975]).tolist() if len(b) else None,
          cluster_mean_std=float(cm.std(ddof=1)) if len(cm)>1 else 0. if len(cm) else None,
          bootstrap_valid_resamples=len(b))
    return out

def baseline_comparisons(baseline,methods,weights):
    rows=[];n=100;df=n-1;J=float(np.exp(gammaln(df/2)-.5*np.log(df/2)-gammaln((df-1)/2)))
    for field in ['C_area_pct','C_eff_pct']:
        for a,b in combinations(methods,2):
            aa=np.array([r[field] for r in sorted(baseline[a],key=lambda r:r['layout_seed'])]);bb=np.array([r[field] for r in sorted(baseline[b],key=lambda r:r['layout_seed'])]);diff=aa-bb
            mean=float(diff.mean());sd=float(diff.std(ddof=1));test=ttest_rel(aa,bb)
            if not np.isfinite(test.pvalue):
                pvalue=1. if np.all(diff==0) else 0.;stat=None
            else:pvalue=float(test.pvalue);stat=float(test.statistic)
            boot=weights@diff;second=weights@(diff*diff);boot_sd=np.sqrt(np.maximum(0,(second-boot**2)*n/(n-1)))
            effects=np.divide(boot,boot_sd,out=np.full(len(weights),np.nan),where=boot_sd>0)
            effects=effects[np.isfinite(effects)]
            half=float(t.ppf(1-.05/(2*12),df)*sd/np.sqrt(n))
            rows.append(dict(metric=field,method_a=a,method_b=b,n_pairs=n,mean_difference_pp=mean,
              ci95_bootstrap=np.quantile(boot,[.025,.975]).tolist(),ci95_familywise_t=[mean-half,mean+half],
              cohen_dz=mean/sd if sd else None,hedges_gz=J*mean/sd if sd else None,
              cohen_dz_ci95=np.quantile(effects,[.025,.975]).tolist() if len(effects) else None,
              hedges_gz_ci95=(J*np.quantile(effects,[.025,.975])).tolist() if len(effects) else None,
              t_statistic=stat,df=df,p_raw=pvalue,paired_probability_a_greater=float(np.mean(diff>0)+.5*np.mean(diff==0))))
    for row,adjusted in zip(rows,holm([r['p_raw'] for r in rows])):row['p_holm']=adjusted;row['reject_holm_005']=adjusted<.05
    return rows
