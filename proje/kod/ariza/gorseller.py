from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'gorseller/ariza_v3'
COLORS={'random':'#276594','square':'#186e5e','triangular':'#b56c2f','vogel':'#775a96'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})

def main():
    OUT.mkdir(exist_ok=True,parents=True)
    d=json.loads((ROOT/'veri/ariza_v3/ozet.json').read_text(encoding='utf-8'));p=d['protocol'];names=d['methods']
    fig,axs=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for ax,metric,title in zip(axs,['C_area_pct','C_eff_pct'],['Geometrik kapsama: A−B','Etkin kapsama: A−B']):
        rows=[r for r in d['comparisons'] if r['metric']==metric]
        for i,r in enumerate(rows):
            lo,hi=r['ci95_bootstrap'];v=r['mean_difference_pp'];ax.errorbar(v,i,xerr=[[v-lo],[hi-v]],fmt='o',color='#186e5e',capsize=3)
        ax.axvline(0,color='#9baba3',ls='--',lw=1);ax.set(yticks=range(6),yticklabels=[names[r['method_a']]+' − '+names[r['method_b']] for r in rows],xlabel='Ortalama fark (yüzde puan)',title=title);ax.invert_yaxis();ax.grid(axis='x',alpha=.15)
    fig.suptitle('rc=28 m | 100 eşlenmiş seed | Noktasal %95 paired-bootstrap aralıkları',fontsize=12)
    fig.savefig(OUT/'yontem_farklari.png',dpi=180);plt.close(fig)
    for kind in ['random','regional']:
        if kind=='random':x=[0,*p['random_failure_probabilities']];xlabel='Sensör başına bağımsız arıza olasılığı p';filename='rastgele_ariza_egri.png'
        else:x=[0,*p['regional_radii_m']];xlabel='Hasar yarıçapı Rf (m), 25 sabit merkezin ortalaması';filename='bolgesel_ariza_egri.png'
        fig,axs=plt.subplots(2,2,figsize=(11,8),layout='constrained')
        for ax,metric,title in zip(axs.flat,['C_area_pct','R_sink_pct','R_alive_pct','C_eff_pct'],['Geometrik kapsama','Sink erişimi / başlangıçtaki 50','Sink erişimi / çalışan sensörler','Etkin kapsama']):
            for m in names:
                values=[d['baseline_summary'][m][metric],*[d['failure_summary'][kind][m][str(i)][metric] for i in range(len(x)-1)]]
                y=[v['mean'] for v in values];lo=[v['ci95'][0] for v in values];hi=[v['ci95'][1] for v in values]
                ax.plot(x,y,'o-',ms=4,color=COLORS[m],label=names[m]);ax.fill_between(x,lo,hi,color=COLORS[m],alpha=.15)
            ax.set(title=title,xlabel=xlabel,ylabel='Yüzde (%)',xticks=x);ax.grid(alpha=.18)
        axs[0,0].legend(fontsize=8)
        fig.suptitle('rc=28 m | Bantlar: 100 yerleşim kümesiyle %95 bootstrap GA',fontsize=12)
        fig.savefig(OUT/filename,dpi=180);plt.close(fig)
    for radius_index,radius in enumerate(p['regional_radii_m']):
        fig,axs=plt.subplots(2,2,figsize=(10,9),layout='constrained');images=[]
        for ax,m in zip(axs.flat,names):
            z=np.zeros((5,5))
            for ci,(x,y) in enumerate(d['centers']):
                ix=p['regional_center_axis_m'].index(x);iy=p['regional_center_axis_m'].index(y)
                z[iy,ix]=d['scenario_summaries'][m][f'{radius_index}:{ci}']['C_eff_pct']['mean']
            im=ax.imshow(z,origin='lower',vmin=30,vmax=95,cmap='YlGnBu',extent=(18.75,81.25,18.75,81.25));images.append(im)
            for iy in range(5):
                for ix in range(5):ax.text(p['regional_center_axis_m'][ix],p['regional_center_axis_m'][iy],f'{z[iy,ix]:.1f}',ha='center',va='center',fontsize=9,color='white' if z[iy,ix]>68 else '#203c40')
            ax.set(title=names[m],xlabel='Hasar merkezi x (m)',ylabel='Hasar merkezi y (m)',xticks=p['regional_center_axis_m'],yticks=p['regional_center_axis_m'])
        fig.colorbar(images[0],ax=axs,label='Etkin kapsama ortalaması (%)',shrink=.8)
        fig.suptitle(f'Bölgesel arıza | Rf={radius} m | Her hücre 100 temel yerleşimin ortalaması',fontsize=12)
        fig.savefig(OUT/f'bolgesel_harita_{radius}.png',dpi=180);plt.close(fig)
    fig,axs=plt.subplots(1,3,figsize=(12,4),layout='constrained')
    for ax,pi in zip(axs,range(3)):
        for m in names:
            distribution=next(r for r in d['binomial_check'] if r['method']==m and r['p']==p['random_failure_probabilities'][pi])
            counts=np.array(distribution['counts'])
            ids=np.flatnonzero(counts);ax.plot(ids,counts[ids]/1000,'o-',lw=1,ms=2,color=COLORS[m],label=names[m])
        from scipy.stats import binom
        prob=p['random_failure_probabilities'][pi];xx=np.arange(0,25);ax.plot(xx,binom.pmf(xx,50,prob),'--',lw=1,color='#263d35',label='Binom(50,p)')
        ax.set(title=f'p={prob:.2f}',xlabel='Arızalı sensör sayısı',ylabel='Gözlenen pay');ax.grid(alpha=.15)
    axs[0].legend(fontsize=6)
    fig.suptitle('Her grup 1000 deney | Arızalı sensör sayısı sabit değildir',fontsize=12)
    fig.savefig(OUT/'binom_dogrulama.png',dpi=180);plt.close(fig)
    print('Ariza ve karsilastirma grafikleri olusturuldu.')

if __name__=='__main__':main()
