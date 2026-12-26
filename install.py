"""Installeer uitsluitend de skill in je persoonlijke map. Geen netwerk of beheerder nodig."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,sys,stat,os,uuid,shutil,re
ROOT=Path(__file__).resolve().parent
def link(p):
    return p.is_symlink()or bool(getattr(p.lstat(),'st_file_attributes',0)&0x400)
def check():
    manifest=ROOT/'SHA256SUMS'
    if link(manifest):raise ValueError('Gebruik de originele uitgepakte map.')
    entries={}
    for line in manifest.read_text('utf-8-sig').splitlines():
        dig,name=line.split('  ',1)
        if not re.fullmatch('[a-f0-9]{64}',dig)or not re.fullmatch(r'[A-Za-z0-9_. /-]+',name) or name.startswith('/') or '..'in name or name in entries:
            raise ValueError('Ongeldige inventaris.')
        f=ROOT/PurePosixPath(name)
        for p in (f,*f.parents):
            if p==ROOT:break
            if link(p):raise ValueError('Onverwachte koppeling in pakket.')
        if not f.is_file()or hashlib.sha256(f.read_bytes()).hexdigest()!=dig:
            raise ValueError('Beschadigd of gewijzigd pakket. Controleer '+name)
        entries[name]=dig
    if not {'ai-beest/SKILL.md','START-HIER.html','install.py','ai-beest/scripts/zelftest.py'}.issubset(entries):raise ValueError('Onvolledig pakket.')
    for f in (ROOT/'ai-beest').rglob('*'):
        if link(f):raise ValueError('Ongeldige link.')
        if f.is_file()and f.relative_to(ROOT).as_posix()not in entries and not (f.suffix=='.pyc' and f.parent.name=='__pycache__'):
            raise ValueError('Onverwacht bestand in de skill. Pak het originele archief opnieuw uit.')
    return entries
def copy(entries,target):
    files={n[len('ai-beest/'):]:v for n,v in entries.items()if n.startswith('ai-beest/')}
    for parent in (target,*target.parents):
        if parent==Path.home().parent:break
        if parent.is_symlink() or (parent.exists()and link(parent)):raise ValueError('Koppeling in bestemming. Kies handmatige installatie.')
    if target.exists():
        if target.is_dir()and all((target/n).is_file()and not link(target/n)and hashlib.sha256((target/n).read_bytes()).hexdigest()==v for n,v in files.items())and not any(link(t)or(t.is_file()and t.relative_to(target).as_posix()not in files and t.suffix!='.pyc')for t in target.rglob('*')):
            print('Al aanwezig en gelijk',target);return
        raise FileExistsError('Bestaande versie behouden. Vergelijk en maak eerst een back-up van '+str(target))
    target.parent.mkdir(parents=True,exist_ok=True)
    tmp=target.parent/('.ai-beest-'+uuid.uuid4().hex)
    tmp.mkdir(mode=0o700)
    try:
        for n,d in files.items():
            f=tmp/n;f.parent.mkdir(exist_ok=True,parents=True)
            data=(ROOT/'ai-beest'/n).read_bytes()
            if hashlib.sha256(data).hexdigest()!=d:raise ValueError('Bron gewijzigd.')
            f.write_bytes(data)
        if target.exists()or target.is_symlink():raise FileExistsError(target)
        tmp.rename(target)
    finally:
        if tmp.is_dir()and not tmp.is_symlink():shutil.rmtree(tmp)
    print('Skill klaar in',target)
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('doel',choices=('controle','codex','claude','beide'),nargs='?',default='controle')
    x=a.parse_args();entries=check()
    print(len(entries),'bestanden gecontroleerd.')
    if x.doel in ('codex','beide'):copy(entries,Path.home()/'.agents/skills/ai-beest')
    if x.doel in ('claude','beide'):copy(entries,Path.home()/'.claude/skills/ai-beest')
    if x.doel!='controle':print('Open een nieuwe sessie. Codex gebruikt $ai-beest en Claude Code /ai-beest.')
if __name__=='__main__':
    try:main()
    except (ValueError,OSError)as e:raise SystemExit(str(e))

