"""Real recordings (freesound.org clips as cut for ESC-50, only the CC0 and CC-BY ones). python sfx_list.py downloads them to WORK/esc and writes CREDITS_SOUNDS.md"""
C=dict(rain=['4-161127-A','3-142005-A'],rainroof=['2-73260-A','2-82367-A'],moto=['3-119455-A','2-78651-A'],moto2=['2-106015-A','2-106015-B'],truck=['3-128160-A'],
 horn=['1-17124-A','2-125520-A','2-54086-A','4-175846-A','3-153057-A'],traffic=['3-155130-A','2-100648-A','3-146697-A','3-155234-A'],cough=['3-125418-A','3-146873-A','3-149042-A','4-154443-A'],
 laugh=['1-30039-A','1-30043-A','1-36164-A','2-109759-A','4-164243-A'],steps=['3-249913-A','3-94343-A'],stepwood=['4-198962-A'],siren=['2-70936-A','4-90014-A'],knock=['1-81001-A','2-140841-A'],alarm=['2-96063-A','3-148297-A'],
 thunder=['3-144891-A','1-101296-A'],wind=['2-109374-A','1-51035-A'],birds=['4-187769-A','2-108761-A'],crickets=['3-134802-A','3-129678-A','4-181362-A'],creak=['1-51805-A'],breath=['3-166125-A','3-112557-A'],sleep=['4-207116-A'])
if __name__=='__main__':
    import os,csv,re,urllib.request,urllib.parse
    W=os.environ['WORK']+'/esc/';fn={r['filename'].rsplit('-',1)[0]:r['filename'] for r in csv.DictReader(open(W+'esc50.csv'))};lic={}
    for l in open(W+'LICENSE'):
        m=re.match(r'- \[(.*?)\.ogg\]: clip derived from (.*) \((http.*?)\) by (.*?) \[(.*?)\]',l)
        if m:lic[m[1]]=m.groups()[1:]
    out=['# Sound credits','','Recordings from freesound.org, cut as in the ESC-50 set (K. J. Piczak). Only CC0 and CC-BY clips are used.','']
    for k,v in C.items():
        for i in v:
            assert lic[i][3].strip() in('CC0','CC-BY'),i
            if not os.path.exists(W+i+'.wav'):urllib.request.urlretrieve('https://raw.githubusercontent.com/karolpiczak/ESC-50/master/audio/'+fn[i],W+i+'.wav')
            out.append(f'- {k}: "{lic[i][0]}" by {lic[i][2]} ({lic[i][3]}) {lic[i][1]}')
    out+=['','Instruments: FluidR3 GM soundfont by Frank Wen (MIT). Music is original.']
    open(os.path.dirname(os.path.abspath(__file__))+'/CREDITS_SOUNDS.md','w').write('\n'.join(out)+'\n')
