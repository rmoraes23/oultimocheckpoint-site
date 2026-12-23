from pathlib import Path
from subprocess import run
from datetime import datetime
root=Path(__file__).resolve().parent
for clip,second,name in [('08817',90,'arris'),('20574',50,'castelo'),('32330',50,'algetty'),('44087',70,'ilha'),('44087',110,'sol'),('54080',70,'omen')]:
    src=root.parents[1]/'projects/hltb-snes/brutos'/f'chrono-trigger_{clip}.mp4'
    dest=root/f'{name}.webp'
    if dest.exists(): continue
    run(['ffmpeg','-loglevel','error','-ss',str(second),'-i',str(src),'-frames:v','1','-vf','scale=768:576:flags=neighbor,setsar=1','-quality','90',str(dest)],check=True)
    with (root.parents[1]/'previas/chrono-snes/execucoes.log').open('a',encoding='utf8') as f:
        print(datetime.now(),src,second,dest,file=f)
