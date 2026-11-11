from pathlib import Path
import json,csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
COLORS={'random':'#276594','square':'#186e5e','triangular':'#b56c2f','vogel':'#775a96'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})

def main():
    d=json.loads((ROOT/'veri/deneyler.json').read_text(encoding='utf-8'));cases=d['cases'];p=d['protocol'];names=d['methods']
    folder=ROOT/'gorseller';folder.mkdir(exist_ok=True)
    random=[c for c in cases if c['method']=='random'];seed42=next(c for c in random if c['seed']==42)
    fig,axs=plt.subplots(1,2,figsize=(11,4.3),layout='constrained')
    for ax,field,label in zip(axs,['geometric_pct','effective_pct'],['Geometrik kapsama','Etkin kapsama']):
        values=[c['states']['28'][field] for c in random];s=d['summaries']['random']['28'][field]
        ax.hist(values,bins=12,color='#a8c9d9',edgecolor='white')
        ax.axvline(s['mean'],color='#1d5f85',lw=2,label=f"Ortalama %{s['mean']:.2f}")
        ax.axvline(seed42['states']['28'][field],color='#b7692b',ls='--',label='Seed 42: tek örnek')
        ax.set(title=label,xlabel='Kapsanan alan (%)',ylabel='Yerleşim sayısı');ax.legend(fontsize=8)
    fig.suptitle('Rastgele yerleşim | 100 seed (0–99) | rc=28 m | 0,5 m grid',fontsize=13)
    fig.savefig(folder/'rastgele_dagilim.png',dpi=180);plt.close(fig)

    fig,axs=plt.subplots(1,3,figsize=(12,4.3),layout='constrained',sharey=True)
    angles=p['orientation_angles_deg']
    for ax,m in zip(axs,['square','triangular','vogel']):
        rotation=[c for c in cases if c['method']==m and c['family']=='rotation_only']
        phase=[c for c in cases if c['method']==m and c['family']=='phase_orientation']
        pure=[next((c['states']['28']['geometric_pct'] for c in rotation if c['angle_deg']==a),np.nan) for a in angles]
        lows=[];highs=[];medians=[]
        for a in angles:
            v=[c['states']['28']['geometric_pct'] for c in phase if c['angle_deg']==a]
            lows.append(min(v) if v else np.nan);highs.append(max(v) if v else np.nan);medians.append(np.median(v) if v else np.nan)
        ax.fill_between(angles,lows,highs,color=COLORS[m],alpha=.18,label='Öteleme fazları: min–maks.')
        ax.plot(angles,medians,color=COLORS[m],lw=1.6,label='Öteleme fazları: medyan')
        ax.plot(angles,pure,'o--',color='#253f3a',ms=3,label='Yalnız yönelim')
        ax.set(title=names[m],xlabel='Merkez çevresinde yönelim (°)',xticks=[0,15,30,45,60,75,85]);ax.grid(alpha=.15)
    axs[0].set_ylabel('Geometrik kapsama (%)');axs[0].legend(fontsize=7,loc='lower left')
    fig.suptitle('Yönelim ve faz duyarlılığı | Boşluklar: alan dışı, istatistiğe alınmadı',fontsize=12)
    fig.savefig(folder/'yonelim_faz.png',dpi=180);plt.close(fig)

    fig,axs=plt.subplots(1,3,figsize=(12,4.3),layout='constrained',sharey=True)
    fractions=p['translation_phase_fractions']
    for ax,m in zip(axs,['square','triangular','vogel']):
        z=np.zeros((5,5))
        for c in cases:
            if c['method']==m and c['family']=='phase_orientation' and c['angle_deg']==0:
                ux,uy=c['phase_fraction'];z[fractions.index(uy),fractions.index(ux)]=c['states']['28']['geometric_pct']
        im=ax.imshow(z,origin='lower',vmin=55,vmax=100,cmap='YlGnBu',extent=(-.125,1.125,-.125,1.125),interpolation='nearest')
        for iy in range(5):
            for ix in range(5):ax.text(fractions[ix],fractions[iy],f'{z[iy,ix]:.1f}',ha='center',va='center',fontsize=9,color='white' if z[iy,ix]>80 else '#183c3e')
        ax.set(title=names[m],xlabel='İzinli x öteleme aralığında uₓ',xticks=fractions,yticks=fractions)
    axs[0].set_ylabel('İzinli y öteleme aralığında uᵧ');fig.colorbar(im,ax=axs,label='Geometrik kapsama (%)',shrink=.8)
    fig.suptitle('Faz haritası | θ=0° | Her hücre ayrı 50 sensörlü yerleşim | 0,5 m grid',fontsize=12)
    fig.savefig(folder/'faz_haritasi.png',dpi=180);plt.close(fig)

    fig,axs=plt.subplots(1,2,figsize=(11.5,4.7),layout='constrained')
    for m in names:
        s=d['seeded_summaries'][m];radii=p['communication_radii_m']
        label=names[m]+(' (100 seed)' if m=='random' else ' (100 faz/yönelim seedi)')
        axs[0].plot(radii,[s[str(r)]['reachable_pct']['mean'] for r in radii],'o-',ms=3,color=COLORS[m],label=label)
        axs[1].plot(radii,[s[str(r)]['fully_connected_pct'] for r in radii],'o-',ms=3,color=COLORS[m],label=label)
    for ax in axs:
        ax.axvline(28,color='#89968e',lw=.8,ls=':');ax.set(xlabel='İletişim yarıçapı rc (m)',ylim=(-3,103),xticks=p['communication_radii_m']);ax.grid(alpha=.15)
    axs[0].set(ylabel='Erişen sensör oranı: ortalama (%)',title='Bir yerleşimde ortalama erişim')
    axs[1].set(ylabel='50/50 erişen yerleşimlerin payı (%)',title='Tam erişim gösteren deneylerin payı')
    axs[0].legend(fontsize=7,loc='lower right')
    fig.suptitle('Menzil karşılaştırması | Aynı koordinatlar her rc değerinde yeniden analiz edildi',fontsize=12)
    fig.savefig(folder/'menzil_karsilastirma.png',dpi=180);plt.close(fig)

    fig,ax=plt.subplots(figsize=(10,4.5),layout='constrained')
    methods=list(names);labels=[names[m]+('\n100 rastgele seed' if m=='random' else '\n100 faz/yönelim seedi') for m in methods]
    arrays=[]
    for m in methods:
        seen=set();values=[]
        for c in cases:
            if c['method']==m and c['family'] in ['random','seeded_transform']:values.append(c['states']['28']['effective_pct'])
        arrays.append(values)
    boxes=ax.boxplot(arrays,tick_labels=labels,patch_artist=True,showmeans=True,meanprops=dict(marker='D',markerfacecolor='#b56c2f',markeredgecolor='white',markersize=5))
    for patch,m in zip(boxes['boxes'],methods):patch.set_facecolor(COLORS[m]);patch.set_alpha(.3)
    ax.set(ylabel='Etkin kapsama (%)',title='rc=28 m | Kutu: Q1–Q3, çizgi: medyan, elmas: ortalama');ax.grid(axis='y',alpha=.15)
    fig.savefig(folder/'kapsama_dagilimlari.png',dpi=180);plt.close(fig)
    example_dir=ROOT/'veri/seed_ornekleri';example_dir.mkdir(exist_ok=True)
    example_rows=[]
    for seed in [0,14,42,99]:
        for m in names:
            c=next(c for c in cases if c['method']==m and c['seed']==seed)
            row={k:c[k] for k in ['id','method','seed','angle_deg']};row.update(shift_x_m=c['shift_m'][0],shift_y_m=c['shift_m'][1],**{k:c['states']['28'][k] for k in ['geometric_pct','effective_pct','reachable']});example_rows.append(row)
            with (example_dir/f'{m}_seed_{seed}_koordinatlar.csv').open('w',newline='',encoding='utf-8-sig') as f:
                w=csv.writer(f);w.writerow(['id','type','x_m','y_m'])
                w.writerows([i+1,'sensor',format(x,'.17g'),format(y,'.17g')] for i,(x,y) in enumerate(c['points']))
                w.writerow([51,'sink',50,50])
    with (ROOT/'veri/seed_ornekleri.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(example_rows[0]));w.writeheader();w.writerows(example_rows)
    fig,axs=plt.subplots(2,2,figsize=(10,10),layout='constrained')
    for ax,m in zip(axs.flat,names):
        c=next(c for c in cases if c['method']==m and c['seed']==42);points=np.array(c['points'])
        ax.scatter(points[:,0],points[:,1],s=22,color=COLORS[m]);ax.scatter([50],[50],s=130,marker='*',color='#b14458')
        for i,(x,y) in enumerate(points):ax.annotate(i+1,(x,y),xytext=(3,3),textcoords='offset points',fontsize=5.5)
        ax.set(xlim=(0,100),ylim=(0,100),aspect='equal',xlabel='x (m)',ylabel='y (m)',title=names[m]+f" | seed 42 | θ={c['angle_deg']:.2f}°")
        ax.grid(alpha=.15)
    fig.suptitle('Aynı seed numarası, dört yöntem | Düzenli yöntemlerde seed faz/yönelim seçer',fontsize=12)
    fig.savefig(folder/'seed_42_yerlesimleri.png',dpi=180);plt.close(fig)
    print('İstatistik görselleri ve dört yöntemde seed örnekleri oluşturuldu.')

if __name__=='__main__':main()
