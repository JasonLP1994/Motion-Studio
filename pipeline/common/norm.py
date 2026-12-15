import sys,json,subprocess
i,o,I=sys.argv[1],sys.argv[2],sys.argv[3]
r=subprocess.run(['ffmpeg','-hide_banner','-i',i,'-af',f'loudnorm=I={I}:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
j=json.loads(r[r.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i',i,'-af',f"loudnorm=I={I}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,alimiter=limit=0.84,aresample=48000",'-ac','2','-ar','48000',o],check=True)
