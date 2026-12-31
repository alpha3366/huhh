import json,os,time,base64,wave,urllib.request,urllib.error
keys=[k for k in (os.environ.get('GEMINI_KEY_1'),os.environ.get('GEMINI_KEY_2')) if k]
B='https://generativelanguage.googleapis.com/v1beta/'
def call(path,key,body=None):
    r=urllib.request.Request(B+path,data=json.dumps(body).encode() if body else None,headers={'x-goog-api-key':key,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=120))
names=[m['name'] for m in call('models?pageSize=1000',keys[0])['models'] if 'tts' in m['name']]
names.sort(key=lambda n:('flash' in n,n),reverse=True);print('tts models',names)
VOICE={'meher':('Leda','a frightened young girl, soft and close, telling a secret'),'ammi':('Kore','a calm, warm but tense village mother'),'khala':('Gacrux','an old sinister witch, slow, hungry, menacing')}
os.makedirs('voice',exist_ok=True);missing=[];n=0
for l in json.load(open('lines.json')):
    f=f"voice/{l['id']:02d}.wav"
    if os.path.exists(f):continue
    v,style=VOICE[l['who']]
    body={'contents':[{'parts':[{'text':f"Read this Urdu line as {style}. Say only the line:\n{l['text']}"}]}],'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':v}}}}}
    ok=False
    for attempt in range(8):
        m=names[(attempt//4)%len(names)];k=keys[n%len(keys)];n+=1
        try:
            d=call(f'{m}:generateContent',k,body);pcm=base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data'])
            w=wave.open(f,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(24000);w.writeframes(pcm);w.close();ok=True;print('ok',l['id'],m);break
        except urllib.error.HTTPError as e: print('line',l['id'],m,'HTTP',e.code,e.read()[:200].decode(errors='ignore').replace('\n',' '));time.sleep(25)
        except Exception as e: print('line',l['id'],type(e).__name__);time.sleep(10)
    if not ok:
        missing.append(l['id'])
        if len(missing)>=3:break
    time.sleep(12)
print('missing',missing)
