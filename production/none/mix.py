import re,sys
src=open('mix.py').read();a=src.index("if len(sys.argv)<2");exec(src[:a].replace('D=12.9','D=26.4').replace("f'fx/{n}.mp3'","(f'fx/{n}.mp3' if os.path.exists(f'fx/{n}.mp3') else f'vo/{n}.mp3')"))
import json
AT=dict(l1=.25,m1=4.15,l2=6.95,z1=8.45,l3=11.35,z2=14.72,m2=17.55,l4=21.95,z3=22.95)
add(0,'kitchen',.10,9.9,.2,1,on=False);add(8.9,'kitchen',.10,9.9,1,1,on=False);add(17.8,'kitchen',.10,8.6,1,.6,on=False)
add(.55,'torch',.13,1.4);add(4.95,'torch',.6,.85,.01,.12);add(5.35,'char',.3,1.1);add(6.9,'char',.16,1.0)
add(4.5,'cloth',.18);add(7.0,'cloth',.16);add(8.62,'flyby',.42,.7,pan=-.4);add(8.9,'cloth',.22,.5,pan=-.3);add(11.5,'cloth',.25,.6);add(13.6,'beep',.32)
add(17.8,'float',.3,1.1,pan=.3);add(19.6,'cloth',.2,.5);add(20.1,'poof',.7);add(20.62,'flyby',.3,.35)
add(20.97,'thud',1.0);add(21.0,'splat',.5);add(21.25,'bowl',.42,1.75);add(23.2,'cloth',.25,.6);add(23.35,'splat',.12,.4)
o*=.9;duck=np.ones(N)
v=np.zeros((N,2))
for n,t in AT.items():
    x=load(n);r=np.sqrt((x[abs(x).max(1)>.03]**2).mean());x=x*(.17/r)*(.92 if n[0]=='z' else 1);i=int(t*R);x=x[:N-i];v[i:i+len(x)]+=x
e=np.convolve(abs(v).max(1),np.ones(7200)/7200,'same');duck=1-.5*np.clip(e/.08,0,1);o=o*duck[:,None]+v
o=np.tanh(o*1.15);wavfile.write('kmix.wav',R,(o/abs(o).max()*.9*32767).astype('int16'))
