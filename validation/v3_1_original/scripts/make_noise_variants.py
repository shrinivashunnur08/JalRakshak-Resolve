"""Reproducible field-noise evaluation assets from YOUR OWN clean 16-bit mono WAV.
Usage: python scripts/make_noise_variants.py input_16khz_mono.wav
Outputs to data/noise_tests; no automatic claims about AI accuracy.
"""
import wave,sys,json,random,math,struct
from pathlib import Path

def main():
 if len(sys.argv)<2:print(__doc__);return 2
 src=Path(sys.argv[1]);out=Path(__file__).resolve().parents[1]/'data'/'noise_tests';out.mkdir(exist_ok=True,parents=True)
 with wave.open(str(src),'rb') as wf:
  rate=wf.getframerate();ch=wf.getnchannels();width=wf.getsampwidth();n=wf.getnframes();data=wf.readframes(n)
 if ch!=1 or width!=2 or rate!=16000:
  print('Input must be mono 16-bit PCM at 16 kHz; convert in Audacity first.');return 2
 samples=list(struct.unpack('<'+'h'*(len(data)//2),data))
 rms=(sum(x*x for x in samples)/max(1,len(samples)))**.5
 manifest={'source':str(src),'rate':rate,'samples':len(samples),'synthetic_noise':True,'method':'seeded 50Hz hum plus random uncorrelated white noise','variants':[]}
 for snr in (20,10,5):
  rng=random.Random(2026+snr);raw=[rng.uniform(-1,1)+0.6*math.sin(2*math.pi*50*i/rate) for i in range(len(samples))]
  noise_rms=(sum(x*x for x in raw)/max(1,len(raw)))**.5 or 1
  factor=rms/(10**(snr/20))/noise_rms
  mixed=[int(max(-32768,min(32767,round(s+factor*n)))) for s,n in zip(samples,raw)]
  path=out/f'{src.stem}_snr_{snr}db.wav'
  with wave.open(str(path),'wb') as w:
   w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(struct.pack('<'+'h'*len(mixed),*mixed))
  manifest['variants'].append({'snr_db_target':snr,'path':str(path),'is_actual_field_recording':False})
 (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
 print('Created noise variants:',*[x['path'] for x in manifest['variants']],sep='\n - ')
 print('These are reproducible synthetic noise mixes, not actual pump-house field testing.')
 return 0
if __name__=='__main__':sys.exit(main())
