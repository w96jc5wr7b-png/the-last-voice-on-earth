import re,sys,subprocess,html
from concurrent.futures import ThreadPoolExecutor as P
def get(u):return subprocess.run(['curl','-sSL','-m','25','-A','Mozilla/5.0',u],capture_output=True,text=True).stdout
def items(u):
    h=get(u);o={}
    for b in h.split('data-audio-player-preview-url-value="')[1:]:
        m=re.match(r'https://assets\.mixkit\.co/(?:music|active_storage/sfx)/(\d+)/',b);t=re.search(r'<h2[^>]*>\s*(.*?)\s*</h2>',b,re.S);d=re.search(r'data-test-id="duration">\s*(\S+)',b);g=re.findall(r'href="/free-stock-music/(?:tag|mood|instrument)?/?([a-z-]+)/"',b)
        if m and t:o[m[1]]=(html.unescape(t[1]),d and d[1],','.join(g[:7]))
    return u,o
if __name__=='__main__':
    for u,o in P(4).map(items,['https://mixkit.co/'+a+'/' for a in sys.argv[1:]]):
        print('##',u[18:],len(o));print('\n'.join(f'  {k} {v[0]} {v[1]} {v[2]}' for k,v in o.items()))
