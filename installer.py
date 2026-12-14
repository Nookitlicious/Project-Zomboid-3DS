"""Bilingual private installer development UI. No public asset host configured."""
import datetime, os, queue, re, string, sys, threading, tkinter as tk
import ctypes
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
import installer_core as core
import installer_download as downloads
from embedded_archive import locate, EmbeddedArchive

def find_game():
    roots=[Path.home()/'.steam/steam',Path.home()/'.local/share/Steam',Path.home()/'.steam/root',Path.home()/'.var/app/com.valvesoftware.Steam/.local/share/Steam',Path.home()/'Library/Application Support/Steam']
    if os.name=='nt':
        for l in string.ascii_uppercase:
            p=Path(l+':/')
            if p.is_dir():roots.extend([p/'Program Files (x86)/Steam',p/'Program Files/Steam',p/'Steam',p/'SteamLibrary'])
    candidates=[]
    for root in roots:
        if not root.is_dir():continue
        candidates.append(root/'steamapps/common/ProjectZomboid')
        try:
            text=(root/'steamapps/libraryfolders.vdf').read_text(errors='replace')
            for raw in re.findall(r'"path"\s*"([^"\n]+)"',text):candidates.append(Path(raw.replace('\\\\','\\'))/'steamapps/common/ProjectZomboid')
        except OSError:pass
    return next((p for p in candidates if p.is_dir()),None)

def find_destinations():
    """Suggest recognizable 3DS volumes, never silently select arbitrary drives."""
    roots=[]
    if os.name=='nt':
        for l in string.ascii_uppercase:
            p=Path(l+':/')
            if p.is_dir() and ctypes.windll.kernel32.GetDriveTypeW(str(p)) in (2,3):roots.append(p)
    else:
        for parent in (Path('/Volumes'),Path('/media')/Path.home().name,Path('/run/media')/Path.home().name,Path('/mnt')):
            if parent.is_dir():
                try:roots.extend(p for p in parent.iterdir() if p.is_dir())
                except OSError:pass
    return [p for p in roots if (p/'Nintendo 3DS').is_dir() and (p/'3ds').is_dir()]


def bundled_package(allow_picker=False):
    if getattr(sys,'frozen',False) and (core.HERE/'embedded-required.txt').exists():
        if (core.HERE/'embedded-required.txt').read_text(encoding='utf-8').strip()=='mac-resource-v1':
            if sys.platform!='darwin':raise ValueError('Wrong installer platform')
            app=Path(sys.executable).resolve().parent.parent.parent
            report,_=core.load_release()
            # Keep the large ZIP next to the signed .app, not inside its seal.
            candidates=[app.parent/'installation-data.zip',app/'Contents/Resources/installation-data.zip']
            p=next((x for x in candidates if x.is_file() and x.stat().st_size==report['archive_bytes']),None)
            if p is None and allow_picker:
                # Finder translocation or a moved app can hide the sibling path.
                selected=filedialog.askopenfilename(title='Locate included installation-data.zip',filetypes=[('Installation data','installation-data.zip')])
                if selected:p=Path(selected)
            if p is None or not p.is_file() or p.stat().st_size!=report['archive_bytes']:raise ValueError('Installation files missing or damaged. Extract the entire download and keep installation-data.zip next to the app.')
            return EmbeddedArchive(p,0,report['archive_bytes'],report['archive_sha256'])
        bundle=locate(Path(sys.executable))
        if bundle is None:raise ValueError('Installation files missing or damaged')
        return bundle
    p=core.HERE/'Alpha1-Private-Clean-Distribution.zip'
    return p if p.is_file() else None

ES={
 'Retire this folder after verification? Only recognized saves and settings will be backed up.':'¿Retirar esta carpeta después de verificar? Solo se respaldarán partidas y ajustes reconocidos.',
 'Recognized saves and settings are backed up to your PC. Old game assets are kept on the destination until verification succeeds, then removed. No full PC asset backup. Continue?':'Las partidas y ajustes reconocidos se respaldan en tu PC. Los recursos antiguos permanecen en el destino hasta que se verifiquen los nuevos y luego se eliminan. Sin respaldo completo de recursos en la PC. ¿Continuar?',
 'Select game, destination and backup locations.':'Selecciona las carpetas del juego, destino y respaldo.',
 'Universal Installer Beta 1.0':'Instalador universal Beta 1.0',
 'Original Build 41 folder':'Carpeta original de Build 41',
 'SD card or export folder':'Tarjeta SD o carpeta de exportación',
 'Installation file or authorized HTTPS URL':'Archivo de instalación o URL HTTPS autorizada',
 'PC backup location':'Ubicación de respaldo en la PC', 'Browse':'Buscar',
 'Your existing saves are backed up and preserved.':'Se respaldan y conservan tus partidas guardadas.',
 'INSTALL / UPDATE / REPAIR':'INSTALAR / ACTUALIZAR / REPARAR',
 'Installation running':'Instalación en curso','Wait for the operation to finish before closing.':'Espera a que termine la operación antes de cerrar.',
 'Select all four locations.':'Selecciona las cuatro ubicaciones.', 'Cannot start':'No se puede iniciar',
 'Other Zomboid folder':'Otra carpeta de Zomboid','Back up and retire this folder after verification?':'¿Respaldar y retirar esta carpeta después de verificar?',
 'Confirm installation':'Confirmar instalación','Install verified Alpha assets to:':'Instalar recursos verificados de Alpha en:',
 'Known old folders:':'Carpetas antiguas conocidas:', 'Additional selected folders:':'Carpetas adicionales seleccionadas:', 'None':'Ninguna',
 'Legacy folders, replaced files and personal saves will be backed up to your PC. Identical files stay in place. Conflicting saves stop the update. Continue?':'Las carpetas antiguas, los archivos reemplazados y las partidas se respaldarán en tu PC. Los archivos idénticos no se cambian. Si hay partidas en conflicto, se detiene la actualización. ¿Continuar?',
 'Private download':'Descarga privada','Use this URL only if you are authorized to access and distribute the package. Continue?':'Usa esta URL solo si tienes autorización para acceder y distribuir el paquete. ¿Continuar?',
 'Files verified. Install the CIA with FBI.':'Archivos verificados. Instala el CIA con FBI.', 'Installation verified':'Instalación verificada',
 'Backup:':'Respaldo:', 'Preserved personal files:':'Archivos personales conservados:', 'Files reused:':'Archivos reutilizados:', 'Files written:':'Archivos escritos:',
 'Installation stopped.':'Instalación detenida.', 'Installation stopped':'Instalación detenida',
 'Downloading verified package':'Descargando paquete verificado', 'Backing up legacy folders, changed files and saves...':'Respaldando carpetas antiguas, archivos modificados y partidas...',
 'Activating verified changes and retiring old folders...':'Activando cambios verificados y retirando carpetas antiguas...',
 'ZIP files':'Archivos ZIP', 'Select an existing SD or export folder':'Selecciona una tarjeta SD o carpeta de exportación existente',
 'Game source and destination must be separate':'El origen y el destino deben estar separados',
 'Checking original game files...':'Verificando archivos originales del juego...',
 'Verifying installation files...':'Verificando archivos de instalación...',
 'Backing up saves and settings...':'Respaldando partidas y ajustes...',
 'Checking staged files...':'Comprobando archivos preparados...',
 'Verifying installed files...':'Verificando archivos instalados...',
 'Removing obsolete folders...':'Eliminando carpetas antiguas...',
 'Settings conflicts resolved:':'Conflictos de ajustes resueltos:',
 'Select a valid ZIP or authorized HTTPS URL.':'Selecciona un ZIP válido o una URL HTTPS autorizada.',
}

class App:
 def __init__(self):
    self.root=tk.Tk();self.root.geometry('780x540');self.root.minsize(670,520);self.root.configure(bg='#17191b');self.events=queue.Queue();self.busy=False;self.language=tk.StringVar(value='English');self.localized=[];self.controls=[]
    st=ttk.Style();st.theme_use('clam');st.configure('TFrame',background='#17191b');st.configure('TLabel',background='#17191b',foreground='#eceee9');st.configure('TButton',padding=8);st.configure('Header.TLabel',font=('TkDefaultFont',20,'bold'));st.configure('Hint.TLabel',foreground='#aebca9');st.configure('Start.TButton',background='#456044',foreground='white',font=('TkDefaultFont',12,'bold'))
    f=ttk.Frame(self.root,padding=22);f.pack(fill='both',expand=True);f.columnconfigure(0,weight=1)
    top=ttk.Frame(f);top.grid(row=0,column=0,sticky='ew');ttk.Label(top,text='NOOKITLICIOUS',style='Hint.TLabel').pack(side='left');self.lang=ttk.Combobox(top,textvariable=self.language,values=['English','Español'],state='readonly',width=12);self.lang.pack(side='right');self.lang.bind('<<ComboboxSelected>>',lambda e:self.refresh())
    ttk.Label(f,text='PROJECT ZOMBOID 3DS',style='Header.TLabel').grid(row=1,column=0,sticky='w');self.loc(ttk.Label(f,style='Hint.TLabel'),'Universal Installer Beta 1.0',prefix='Expansion 5.0 — Alpha 1 | ').grid(row=2,column=0,sticky='w',pady=(0,12))
    game=find_game();self.game=tk.StringVar(value=str(game or ''));choices=find_destinations();self.dest=tk.StringVar(value=str(choices[0]) if len(choices)==1 else '');self.bundled=bundled_package(allow_picker=True);self.package=tk.StringVar(value=str(self.bundled or Path.home()/'Downloads/Zomboid50-Alpha1-Distribution/Alpha1-Private-Clean-Distribution.zip'));self.back=tk.StringVar(value=str(Path.home()/'Documents/Zomboid3DS-Backups'))
    for i,(label,var,isfile) in enumerate([('Original Build 41 folder',self.game,False),('SD card or export folder',self.dest,False),('Installation file or authorized HTTPS URL',self.package,True),('PC backup location',self.back,False)]):
        row=3+i*2
        if isfile and self.bundled:continue
        self.loc(ttk.Label(f),label).grid(row=row,column=0,sticky='w');fr=ttk.Frame(f);fr.grid(row=row+1,column=0,sticky='ew',pady=(0,8));fr.columnconfigure(0,weight=1);entry=ttk.Entry(fr,textvariable=var);entry.grid(row=0,column=0,sticky='ew');button=self.loc(ttk.Button(fr,command=lambda v=var,b=isfile:self.pick(v,b)),'Browse');button.grid(row=0,column=1,padx=(6,0));self.controls.extend([entry,button])
    self.status=tk.StringVar();self.status_key='Your existing saves are backed up and preserved.';ttk.Label(f,textvariable=self.status,style='Hint.TLabel',wraplength=690).grid(row=11,column=0,sticky='w',pady=(8,4));self.bar=ttk.Progressbar(f,mode='determinate',maximum=100);self.bar.grid(row=12,column=0,sticky='ew',pady=(0,10));self.go=self.loc(ttk.Button(f,style='Start.TButton',command=self.start),'INSTALL / UPDATE / REPAIR');self.go.grid(row=13,column=0,sticky='ew');self.root.protocol('WM_DELETE_WINDOW',self.close);self.refresh();self.root.after(100,self.poll)
 def tr(self,s):return ES.get(s,s) if self.language.get()=='Español' else s
 def loc(self,w,key,prefix=''):
    self.localized.append((w,key,prefix));w.configure(text=prefix+self.tr(key));return w
 def refresh(self):
    self.root.title('Project Zomboid 3DS | Alpha 1 — '+self.tr('Universal Installer Beta 1.0'))
    for w,key,prefix in self.localized:w.configure(text=prefix+self.tr(key))
    self.status.set(self.tr(self.status_key))
 def pick(self,var,isfile):
    p=filedialog.askopenfilename(filetypes=[(self.tr('ZIP files'),'*.zip')]) if isfile else filedialog.askdirectory()
    if p:var.set(p)
 def close(self):
    if self.busy:messagebox.showwarning(self.tr('Installation running'),self.tr('Wait for the operation to finish before closing.'))
    else:self.root.destroy()
 def running(self,active):
    self.busy=active
    for w in self.controls+[self.go]:w.configure(state='disabled' if active else 'normal')
    self.lang.configure(state='disabled' if active else 'readonly')
 def start(self):
    t=self.tr
    try:
        if not all(v.get().strip() for v in (self.game,self.dest,self.package,self.back)):raise ValueError(t('Select game, destination and backup locations.' if self.bundled else 'Select all four locations.'))
        game,dest,back=[Path(v.get()).expanduser().resolve() for v in (self.game,self.dest,self.back)];source=str(self.bundled) if self.bundled else self.package.get().strip();remote=source.lower().startswith('https://')
        core.need(dest.is_dir(),t('Select an existing SD or export folder'));core.need(not dest.is_relative_to(game) and not game.is_relative_to(dest),t('Game source and destination must be separate'))
        core.need(not back.is_relative_to(dest) and not dest.is_relative_to(back),'PC backup must be separate from SD or export destination')
        if remote:
            downloads.validate_url(source)
            if not messagebox.askyesno(t('Private download'),t('Use this URL only if you are authorized to access and distribute the package. Continue?')):return
        elif not self.bundled:core.need(Path(source).expanduser().is_file(),t('Select a valid ZIP or authorized HTTPS URL.'))
        found=core.discover(dest);other=[]
        for n in found['other']:
            if messagebox.askyesno(t('Other Zomboid folder'),t('Retire this folder after verification? Only recognized saves and settings will be backed up.' if isinstance(self.bundled,EmbeddedArchive) else 'Back up and retire this folder after verification?')+'\n3ds/'+n):other.append(n)
        msg=t('Install verified Alpha assets to:')+'\n'+str(dest)+'\n\n'+t('Known old folders:')+' '+(', '.join(found['known']) or t('None'))+'\n'+t('Additional selected folders:')+' '+(', '.join(other) or t('None'))+'\n\n'+t('Recognized saves and settings are backed up to your PC. Old game assets are kept on the destination until verification succeeds, then removed. No full PC asset backup. Continue?' if isinstance(self.bundled,EmbeddedArchive) else 'Legacy folders, replaced files and personal saves will be backed up to your PC. Identical files stay in place. Conflicting saves stop the update. Continue?')
        if not messagebox.askyesno(t('Confirm installation'),msg):return
        backup=back/('Alpha1-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'));self.running(True);self.bar['value']=0
        def work():
            try:
                self.events.put(('progress','Checking original game files...'));core.verify_game(game);release=core.load_release()
                if remote:
                    cache=back/'DownloadCache';package=downloads.fetch(source,cache,release[0],lambda d,n:self.events.put(('download',(d,n))))
                else:package=self.bundled if self.bundled else Path(source).expanduser().resolve()
                self.events.put(('installing',None));self.events.put(('done',core.install(dest,package,backup,other,lambda msg:self.events.put(('progress',msg)),release,full_backup=not isinstance(package,EmbeddedArchive))))
            except Exception as e:self.events.put(('error',str(e)))
        threading.Thread(target=work,daemon=False).start()
    except Exception as e:messagebox.showerror(t('Cannot start'),str(e))
 def poll(self):
    t=self.tr
    try:
        while True:
            k,v=self.events.get_nowait()
            if k=='progress':
                self.status_key=v;msg=t(v)
                m=re.fullmatch(r'Verifying installation files: (\d+)/(\d+) bytes',v)
                if m:
                    d,n=map(int,m.groups());self.bar.stop();self.bar.configure(mode='determinate',value=100*d/n if n else 100)
                    label='Verificando archivos de instalación' if self.language.get()=='Español' else 'Verifying installation files'
                    msg=f'{label}: {100*d/n if n else 100:.0f}%'
                else:
                    m2=re.fullmatch(r'Verifying installed files: ([\d,]+)/([\d,]+)',v)
                    if m2:
                        d,n=(int(x.replace(',','')) for x in m2.groups());self.bar.stop();self.bar.configure(mode='determinate',value=100*d/n if n else 100)
                    elif str(self.bar['mode'])!='indeterminate':self.bar.configure(mode='indeterminate');self.bar.start(15)
                if self.language.get()=='Español':
                    for en,es in [('Checking existing installation: ','Comprobando instalación existente: '),('Rechecking existing installation: ','Volviendo a comprobar la instalación: '),('Verifying installed files: ','Verificando archivos instalados: ')]:
                        if v.startswith(en):msg=es+v[len(en):].replace(' files)',' archivos)')
                    m=re.fullmatch(r'Reusing ([\d,]+) verified files; preparing ([\d,]+) changed files\.\.\.',v)
                    if m:msg=f'Reutilizando {m[1]} archivos verificados; preparando {m[2]} archivos modificados...'
                    m=re.fullmatch(r'Checked ([\d,]+)/([\d,]+) archive entries',v)
                    if m:msg=f'Verificadas {m[1]}/{m[2]} entradas del archivo'
                self.status.set(msg)
            elif k=='download':
                self.bar['value']=100*v[0]/v[1];self.status.set(f"{t('Downloading verified package')}: {v[0]/1048576:,.1f} / {v[1]/1048576:,.1f} MiB")
            elif k=='installing':self.bar.configure(mode='indeterminate');self.bar.start(15)
            else:
                self.running(False);self.bar.stop();self.bar.configure(mode='determinate',value=100 if k=='done' else 0)
                if k=='done':
                    self.status_key='Files verified. Install the CIA with FBI.';self.status.set(t(self.status_key));messagebox.showinfo(t('Installation verified'),'CIA: '+v['cia']+'\n'+t('Backup:')+' '+v['backup']+'\n'+t('Preserved personal files:')+' '+str(v['preserved_personal_files'])+'\n'+t('Files reused:')+' '+str(v['reused_files'])+'\n'+t('Files written:')+' '+str(v['written_files'])+'\n'+t('Settings conflicts resolved:')+' '+str(v.get('resolved_setting_conflicts',0)))
                else:self.status_key='Installation stopped.';self.status.set(t(self.status_key));messagebox.showerror(t('Installation stopped'),v)
    except queue.Empty:pass
    self.root.after(100,self.poll)
def self_test(path):
    """Exercise the bundled application in temporary folders, never a real SD."""
    import io, json, platform, unittest
    import test_installer, test_download, test_embedded
    report, entries=core.load_release()
    bundle=bundled_package()
    bundle_ok=None if bundle is None else (bundle.stat().st_size==report['archive_bytes'] and core.sha(bundle)==report['archive_sha256'])
    stream=io.StringIO()
    suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(m) for m in (test_installer,test_download,test_embedded))
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    out={'status':'PASS' if result.wasSuccessful() and bundle_ok is not False else 'FAIL','frozen':bool(getattr(sys,'frozen',False)),
         'platform':platform.platform(),'manifest_entries':len(entries),'asset_archive_sha256':report['archive_sha256'],
         'tests_run':result.testsRun,'skipped':len(result.skipped),'failures':len(result.failures),'errors':len(result.errors),
         'bundled_archive':bool(bundle),'bundled_archive_verified':bundle_ok,'test_log':stream.getvalue(),'real_install_tested':False,'sd_writes':0}
    Path(path).write_text(json.dumps(out,indent=2),encoding='utf-8')
    return 0 if result.wasSuccessful() and bundle_ok is not False else 1

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--self-test':sys.exit(self_test(sys.argv[2]))
    elif len(sys.argv)==1:
        try:App().root.mainloop()
        except ValueError as exc:
            if tk._default_root is not None:
                messagebox.showerror('Project Zomboid 3DS',str(exc));tk._default_root.destroy()
            else:raise
            sys.exit(1)
    else:sys.exit(2)

