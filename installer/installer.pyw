"""Simple graphical developer-preview installer, no game assets bundled."""
import datetime, os, queue, sys, threading, traceback
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from installer_core import *

BG='#171a19'; PANEL='#232825'; FG='#f2f3ee'; MUTED='#b2bbb2'; GREEN='#b9d394'; FONT='Segoe UI'
class Window:
    def __init__(self,root):
        self.root=root;self.busy=False;self.events=queue.Queue();self.log=None
        self.game=tk.StringVar();self.sd=tk.StringVar();self.status=tk.StringVar(value='Choose your game and SD card.');self.detail=tk.StringVar(value='Your saves and converted files will be kept.');self.step=tk.IntVar(value=0)
        self.source=find_source();self.old=find_old(self.source) if self.source else None;self.bash=find_bash()
        root.title('Project Zomboid 3DS | Installer');root.geometry('650x600');root.minsize(600,570);root.configure(bg=BG);root.protocol('WM_DELETE_WINDOW',self.close)
        style=ttk.Style(root);style.theme_use('clam');style.configure('TProgressbar',troughcolor='#343a35',background=GREEN,bordercolor=BG,lightcolor=GREEN,darkcolor=GREEN)
        wrap=tk.Frame(root,bg=BG,padx=30,pady=24);wrap.pack(fill='both',expand=True)
        self.label(wrap,'NOOKITLICIOUS',11,MUTED).pack(anchor='w');self.label(wrap,'PROJECT ZOMBOID 3DS',24,FG,True).pack(anchor='w',pady=(2,0));self.label(wrap,'Installer 3.1  •  Existing setup test',11,MUTED).pack(anchor='w',pady=(2,18))
        self.label(wrap,'1   Your Project Zomboid game',14,FG,True).pack(anchor='w');self.game_entry,self.game_btn=self.pathrow(wrap,self.game,self.choose_game);self.label(wrap,'Steam Build 41 required',10,MUTED).pack(anchor='w',pady=(2,14))
        self.label(wrap,'2   Your Nintendo 3DS SD card',14,FG,True).pack(anchor='w');self.sd_entry,self.sd_btn=self.pathrow(wrap,self.sd,self.choose_sd)
        self.label(wrap,'Use the SD card from your existing 3DS build.',10,MUTED).pack(anchor='w',pady=(2,16))
        self.install_btn=tk.Button(wrap,text='INSTALL PROJECT ZOMBOID 3DS',font=(FONT,14,'bold'),bg=GREEN,fg='#182018',activebackground='#d0e4b8',activeforeground='#182018',relief='flat',pady=12,command=self.start,cursor='hand2');self.install_btn.pack(fill='x')
        box=tk.Frame(wrap,bg=PANEL,padx=15,pady=13);box.pack(fill='both',expand=True,pady=(16,10))
        tk.Label(box,textvariable=self.status,bg=PANEL,fg=FG,font=(FONT,13,'bold'),anchor='w',justify='left',wraplength=530).pack(fill='x');self.bar=ttk.Progressbar(box,maximum=6,variable=self.step);self.bar.pack(fill='x',pady=10)
        tk.Label(box,textvariable=self.detail,bg=PANEL,fg=MUTED,font=(FONT,10),anchor='w',justify='left',wraplength=530).pack(fill='x')
        buttons=tk.Frame(wrap,bg=BG);buttons.pack(fill='x');self.refresh_btn=self.small(buttons,'Find game / SD again',self.detect);self.refresh_btn.pack(side='left');self.log_btn=self.small(buttons,'Open installation log',self.open_log);self.log_btn.pack(side='right');self.log_btn.configure(state='disabled');self.advanced_btn=self.small(buttons,'Developer settings',self.advanced);self.advanced_btn.pack(side='right',padx=10)
        self.detect();root.after(100,self.poll)
    def label(self,p,s,n,color,bold=False):return tk.Label(p,text=s,bg=BG,fg=color,font=(FONT,n,'bold' if bold else 'normal'),anchor='w')
    def small(self,p,s,cmd):return tk.Button(p,text=s,bg=BG,fg=MUTED,activebackground=PANEL,activeforeground=FG,disabledforeground='#656d66',relief='flat',font=(FONT,10),command=cmd,cursor='hand2')
    def pathrow(self,p,var,cmd):
        row=tk.Frame(p,bg=BG);row.pack(fill='x',pady=(5,0));e=tk.Entry(row,textvariable=var,bg=PANEL,fg=FG,insertbackground=FG,relief='flat',font=(FONT,10));e.pack(side='left',fill='x',expand=True,ipady=9);b=tk.Button(row,text='Browse...',command=cmd,bg='#414b42',fg=FG,activebackground='#515e52',activeforeground=FG,relief='flat',padx=13,pady=7,font=(FONT,10));b.pack(side='right',padx=(8,0));return e,b
    def detect(self):
        games=steam_games();cards=sd_candidates()
        if not self.game.get() or not valid_game(Path(self.game.get())):
            if len(games)==1:self.game.set(str(games[0]))
            elif len(games)>1:self.game.set('');self.detail.set('Multiple game installations found. Browse to Build 41.')
        if not self.sd.get() or not Path(self.sd.get()).exists():
            if len(cards)==1:self.sd.set(str(cards[0]))
            elif len(cards)>1:self.sd.set('');self.detail.set('More than one SD card found. Choose the right one.')
        if self.game.get() and self.sd.get():self.status.set('Ready to install');self.detail.set('Click Install. Existing saves and converted assets will be kept.')
    def choose_game(self):
        p=filedialog.askdirectory(title='Choose the ProjectZomboid Build 41 folder',initialdir=self.game.get() or str(Path.home()))
        if p:self.game.set(p)
    def choose_sd(self):
        p=filedialog.askdirectory(title='Choose the root of your Nintendo 3DS SD card',initialdir=self.sd.get() or str(Path.home()))
        if p:self.sd.set(p)
    def advanced(self):
        w=tk.Toplevel(self.root);w.title('Developer settings');w.configure(bg=BG);w.transient(self.root);w.grab_set();w.geometry('580x310');f=tk.Frame(w,bg=BG,padx=18,pady=16);f.pack(fill='both',expand=True)
        items=[]
        for name,field,isfile in [('Current source folder','source',False),('Original 0.26.1 source folder','old',False),('devkitPro MSYS2 bash.exe','bash',True)]:
            var=tk.StringVar(value=str(getattr(self,field) or ''));items.append((field,var));self.label(f,name,11,FG).pack(anchor='w',pady=(4,0))
            def pick(v=var,file=isfile):
                p=filedialog.askopenfilename(parent=w,title='Choose bash.exe') if file else filedialog.askdirectory(parent=w,title='Choose source folder')
                if p:v.set(p)
            self.pathrow(f,var,pick)
        def done():
            for field,var in items:setattr(self,field,Path(var.get()) if var.get() else None)
            w.destroy()
        tk.Button(f,text='Done',command=done,bg=GREEN,fg=BG,relief='flat',padx=24,pady=7).pack(anchor='e',pady=12)
    def start(self):
        if not self.game.get() or not self.sd.get():messagebox.showinfo('Choose game and SD card','Please select both folders first.');return
        if not all((self.source,self.old,self.bash)):
            messagebox.showinfo('Developer setup needed','This early installer needs your existing source, original game data header and devkitPro. Choose their locations in Developer settings.');self.advanced();return
        c=Config(Path(self.game.get()).resolve(),Path(self.sd.get()).resolve(),self.source.resolve(),self.old.resolve(),self.bash.resolve())
        if not messagebox.askyesno('Install Project Zomboid 3DS?',f'Install to {c.sd}?\n\nExisting saves will be kept. Do not unplug the SD card until the installer finishes.'):return
        base=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'Nookitlicious/Zomboid3DS/logs'
        try:base.mkdir(parents=True,exist_ok=True);self.log=base/('install-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.txt')
        except OSError as e:messagebox.showerror('Could not create log',str(e));return
        self.busy=True;self.step.set(0);self.controls(False);self.log_btn.configure(state='normal');self.install_btn.configure(text='INSTALLING…')
        def work():
            r=Runner(self.log,lambda kind,data:self.events.put((kind,data)))
            try:
                with install_lock(base/'installer.lock'):
                    r.write('Installer 3.1 preview; engine 3.0b');r.write(repr(c));path=install(c,r)
                self.events.put(('done',str(path)))
            except Exception as e:r.write(traceback.format_exc());self.events.put(('error',str(e)))
        threading.Thread(target=work,daemon=True).start()
    def controls(self,enabled):
        for x in (self.game_entry,self.game_btn,self.sd_entry,self.sd_btn,self.install_btn,self.refresh_btn,self.advanced_btn):x.configure(state='normal' if enabled else 'disabled')
    def poll(self):
        # Drain bounded batches; long compiler logs must not freeze the GUI.
        for _ in range(200):
            try:kind,data=self.events.get_nowait()
            except queue.Empty:break
            if kind=='step':self.status.set(data[0]);self.step.set(data[1]);self.detail.set('Keep the SD card connected.');
            elif kind=='detail':
                # Technical output stays in the log, not the child's install screen.
                pass
            elif kind=='done':
                self.busy=False;self.controls(True);self.step.set(6);self.status.set('Ready! Install the CIA using FBI.');self.detail.set('Safely eject your SD card. On the 3DS, open FBI → SD → cias → Project-Zomboid-Dev12.0-Expansion3.0b.cia.');self.install_btn.configure(text='INSTALL AGAIN');messagebox.showinfo('Installation complete','The game files are ready. Safely eject the SD card, then install the CIA in FBI.');
            elif kind=='error':
                self.busy=False;self.controls(True);self.status.set('Installation stopped safely');self.detail.set(data);self.install_btn.configure(text='TRY AGAIN');messagebox.showerror('Installation stopped',data+'\n\nUse Open installation log to share the details.');
        self.root.after(100,self.poll)
    def open_log(self):
        if self.log and self.log.exists():
            try:os.startfile(str(self.log))
            except OSError as e:messagebox.showerror('Log',str(e))
    def close(self):
        if self.busy:messagebox.showinfo('Installation in progress','Keep this window open and leave the SD card connected.');return
        self.root.destroy()

if __name__=='__main__':
    root=tk.Tk();Window(root);root.mainloop()
