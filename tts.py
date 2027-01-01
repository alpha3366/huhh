import base64,json,os,time
from google import genai
keys=[os.environ[n] for n in ('GEMINI_KEY_1','GEMINI_KEY_2') if os.environ.get(n)]
MODELS=['gemini-3.8-flash-tts','gemini-3.8-flash-lite-tts']
os.makedirs('voice3',exist_ok=True);missing=[];turn=0
for l in json.load(open('lines.json')):
    f=f"voice3/{l['id']:02d}.audio"
    if os.path.exists(f):continue
    ok=False
    for attempt in range(6):
        m=MODELS[(attempt//2)%2];k=keys[turn%len(keys)];turn+=1
        try:
            c=genai.Client(api_key=k,http_options={'api_version':'v1beta','timeout':90000})
            r=c.interactions.create(model=m,input=[{'type':'user_input','content':[{'type':'text','text':l['text'],'annotations':[{'type':'speech_metadata','style':l['style']}]}]}],response_format={'type':'audio'},generation_config={'speech_config':[{'voice':l['voice']}]})
            a=[x for s in r.steps if s.type=='model_output' for x in s.content if x.type=='audio']
            open(f,'wb').write(base64.b64decode(a[-1].data));ok=True;print('ok',l['id'],m);break
        except Exception as e:
            msg=str(e)[:250]
            for kk in keys:msg=msg.replace(kk,'***')
            print('line',l['id'],m,type(e).__name__,msg);time.sleep(30)
    if not ok:
        missing.append(l['id'])
        if len(missing)>=3:break
    time.sleep(12)
print('missing',missing)
