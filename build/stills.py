"""Create one 1080p RGB publicity frame per cut, without fade or H.264 artefacts.
Use the same print emulation and lens falloff as the finished film.
"""
import os,subprocess,tempfile,sys,struct
from pathlib import Path
from finish import ROOT,cube,aperture,print_graph
from player import NAMES,ANCHOR

def export(folder,dest,partial=False):
    folder=Path(folder).resolve();dest=Path(dest).resolve()
    dest.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=dest,prefix='.stills-')as work:
        work=Path(work)
        cube(work/'Eifel.cube',.72)
        aperture(work/'Aperture.ppm')
        # Keep all 16 bits per channel up to the last resize.
        graph=print_graph(mask_input=1)+',format=rgb24[print]'
        for j,(num,name)in enumerate(zip(ANCHOR,NAMES),1):
            src=folder/f'NS_{num:04d}.png'
            dst=dest/f'{j:02d}-{name}.png'
            if partial and not src.is_file():continue
            if not src.is_file():raise FileNotFoundError(src)
            if partial and dst.exists() and src.stat().st_mtime<dst.stat().st_mtime and dst.stat().st_mtime>Path(__file__).stat().st_mtime:continue
            cmd=['ffmpeg','-nostdin','-loglevel','error','-threads','2','-filter_complex_threads','4',
                 '-i',str(src),'-i','Aperture.ppm','-filter_complex',graph,'-map','[print]','-frames:v','1',
                 '-threads','2','-update','1','-compression_level','5','still.png']
            subprocess.run(cmd,check=True,cwd=work)
            done=work/'still.png'
            with done.open('rb')as f:
                assert struct.unpack('>IIBB',f.read(26)[16:26])==(1920,1080,8,2)
            done.replace(dst)
            print('Frame',num,dst.name,flush=True)
if __name__=='__main__':
    export(sys.argv[1] if len(sys.argv)>1 else ROOT/'render/Nordschleife/Frames',ROOT/'output/Views/Track',partial='--partial' in sys.argv)

