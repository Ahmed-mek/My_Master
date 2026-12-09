from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
p=Path(__file__).resolve().parent / 'figures'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'savefig.bbox':'tight','pdf.fonttype':42})
def save(f,n):
 f.tight_layout();f.savefig(p/(n+'.pdf'));f.savefig(p/(n+'.png'),dpi=220);plt.close(f)
f,a=plt.subplots(figsize=(6.3,4)); a.plot([0,2],[0,0],color='0.5',lw=2);a.scatter([0,2],[0,0],marker='s',s=65,label='Anchors'); a.scatter([1.067375,.2,1.8],[1.295959,2.8,2.8],c=['#777777','#167c80','#ffffff'],edgecolors='#167c80',s=65,zorder=4);a.plot([0,.2,2],[0,2.8,0],'--',color='#3f7c9f');
for x,y,t,dx,dy in [(0,0,'A1',0,.12),(2,0,'A2',0,.12),(1.067375,1.295959,'P01 (tape-derived)',.04,-.1),(.2,2.8,'P02 (surveyed)',-.18,.20),(1.8,2.8,'P03 (planned)',.48,.20)]:a.annotate(t,(x,y),xytext=(x+dx,y+dy),ha='right' if t.startswith('P03') else 'left',fontsize=9)
a.set(xlabel='X (m)',ylabel='Y (m)',xlim=(-.4,2.5),ylim=(-.25,3.15),title='Horizontal installation: reference geometry');a.set_aspect('equal');a.invert_yaxis();a.grid(alpha=.2);save(f,'p02_geometry')
f,a=plt.subplots(figsize=(6.4,3.2));x=np.arange(3);w=.34
for i,(name,vals,c) in enumerate([('A1',[8.851,24.63,38.614],'#28658d'),('A2',[33.729,24.375,38.667],'#d18b35')]):
 b=a.bar(x+(i-.5)*w,vals,w,label=name,color=c);a.bar_label(b,fmt='%.2f',padding=2,fontsize=8)
a.axhline(40,color='0.4',ls='--',lw=1,label='Nominal 40 Hz');a.set(xticks=x,xticklabels=['Vertical (900 s)','Horizontal P01','Horizontal P02'],ylabel='Reports per second (Hz)',ylim=(0,46));a.legend(ncol=3,loc='upper center',fontsize=8);a.grid(axis='y',alpha=.2);save(f,'p02_rates')
f,a=plt.subplots(figsize=(6.4,3.2));x=np.arange(2);w=.24
for i,(name,vals,c) in enumerate([('Survey-derived',[3.529815859,3.957221247],'#777777'),('Measured median',[3.88,4.24],'#28658d'),('Frozen P01 corrected',[3.67,3.96],'#167c80')]):
 b=a.bar(x+(i-1)*w,vals,w,label=name,color=c);a.bar_label(b,fmt='%.3f',padding=2,fontsize=8)
a.set(xticks=x,xticklabels=['A1','A2'],ylabel='Slant range (m)',ylim=(0,5));a.legend(ncol=3,fontsize=8,loc='upper center');a.grid(axis='y',alpha=.2);save(f,'p02_ranges')
f,a=plt.subplots(figsize=(6.5,3.7));names=['Raw bilateration','Robust bilateration','Robust + frozen range bias','UWB-only temporal filter','Joint WLS, frozen phase','Joint WLS, refitted (in-sample)'];vals=[92.77,47.08,31.55,25.36,216,15.14];b=a.barh(names,vals,color=['#777777','#28658d','#28658d','#167c80','#b04a46','#d18b35']);a.invert_yaxis();a.bar_label(b,fmt='%.2f',padding=3,fontsize=9);a.set(xlabel='Position RMSE (cm)',xlim=(0,245));a.grid(axis='x',alpha=.2);save(f,'p02_rmse')
f,a=plt.subplots(figsize=(6.2,3.1));x=np.arange(2);a.plot(x,[-62.8736,-81.8756],marker='o',label='Ideal model (unverified)');a.plot(x,[112.49,-68.57],marker='s',linestyle='none',label='Reported circular mean');a.set(xticks=x,xticklabels=['P01','P02'],ylabel='Phase (deg)',ylim=(-180,180),yticks=np.arange(-180,181,60));a.grid(alpha=.2);a.legend(loc='upper right',fontsize=9);save(f,'p02_a2_phase')
