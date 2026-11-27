import tkinter as tk
from tkinter import ttk
import subprocess, threading, psutil, time, re, os, signal

class CastTVController:
    def __init__(self, root):
        self.root = root
        self.root.title("CastTV Server Controller")
        self.root.geometry("550x450")
        self.root.configure(bg="#1e1e1e")
        self.proc = None
        self.pid = None

        tk.Label(root, text="📺 CastTV Server", font=("Arial", 16, "bold"), fg="#00ffcc", bg="#1e1e1e").pack(pady=10)
        
        self.status_lbl = tk.Label(root, text="Status: STOPPED", fg="red", bg="#1e1e1e", font=("Arial", 12))
        self.status_lbl.pack()
        self.info_lbl = tk.Label(root, text="IP: - | PIN: -", fg="white", bg="#1e1e1e", font=("Arial", 11))
        self.info_lbl.pack(pady=5)
        
        btn_frame = tk.Frame(root, bg="#1e1e1e")
        btn_frame.pack(pady=10)
        self.start_btn = tk.Button(btn_frame, text="▶ START", command=self.start_server, bg="#28a745", fg="white", width=10, font=("Arial", 10, "bold"))
        self.start_btn.pack(side=tk.LEFT, padx=10)
        self.stop_btn = tk.Button(btn_frame, text="⏹ STOP", command=self.stop_server, bg="#dc3545", fg="white", width=10, font=("Arial", 10, "bold"), state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=10)

        self.perf_lbl = tk.Label(root, text="CPU: 0% | RAM: 0 MB", fg="#aaaaaa", bg="#1e1e1e", font=("Arial", 10))
        self.perf_lbl.pack(pady=5)

        list_frame = tk.Frame(root, bg="#1e1e1e")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        
        tk.Label(list_frame, text="Connected Devices:", fg="white", bg="#1e1e1e", anchor="w").pack(fill=tk.X)
        
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#2d2d2d", foreground="white", fieldbackground="#2d2d2d", borderwidth=0)
        style.configure("Treeview.Heading", background="#444", foreground="white", relief="flat")
        
        self.tree = ttk.Treeview(list_frame, columns=("IP", "Device", "Status"), show="headings", height=8)
        self.tree.heading("IP", text="IP Address")
        self.tree.heading("Device", text="Device Name")
        self.tree.heading("Status", text="Status")
        self.tree.column("IP", width=120)
        self.tree.column("Device", width=180)
        self.tree.column("Status", width=100)
        self.tree.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Button(root, text="Clear List", command=self.clear_list, bg="#444", fg="white").pack(pady=5)

    def clear_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def start_server(self):
        self.clear_list()
        self.proc = subprocess.Popen(["python3", "-u", "server.py"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, preexec_fn=os.setsid)
        self.pid = self.proc.pid
        self.status_lbl.config(text="Status: RUNNING", fg="#00ffcc")
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        
        threading.Thread(target=self.read_logs, daemon=True).start()
        threading.Thread(target=self.monitor_performance, daemon=True).start()

    def stop_server(self):
        # THE NUCLEAR OPTION: Automatically pass "password" to sudo and kill by process name
        subprocess.run('echo "password" | sudo -S pkill -9 -f server.py', shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Ensure the python subprocess reference is cleaned up
        if self.proc:
            try:
                self.proc.terminate()
            except:
                pass
            self.proc = None

        self.status_lbl.config(text="Status: STOPPED", fg="red")
        self.info_lbl.config(text="IP: - | PIN: -")
        self.perf_lbl.config(text="CPU: 0% | RAM: 0 MB")
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)

    def read_logs(self):
        if not self.proc: return
        for line in iter(self.proc.stdout.readline, ''):
            if "IP:" in line and "PIN:" in line:
                match = re.search(r"IP: ([\d\.]+) \| PIN: (\d+)", line)
                if match:
                    self.root.after(0, lambda: self.info_lbl.config(text=f"IP: {match.group(1)} | PIN: {match.group(2)}"))
            
            elif "NEW_DEVICE|" in line:
                try:
                    parts = line.strip().split("|")
                    if len(parts) >= 3:
                        ip = parts[1].strip()
                        dev_name = parts[2].strip()
                        self.root.after(0, lambda i=ip, d=dev_name: self.add_device(i, d))
                except Exception:
                    pass

    def add_device(self, ip, dev_name):
        for child in self.tree.get_children():
            if self.tree.item(child)["values"][0] == ip:
                return
        self.tree.insert("", tk.END, values=(ip, dev_name, "🟢 Connected"))

    def monitor_performance(self):
        while self.proc:
            try:
                p = psutil.Process(self.pid)
                cpu = p.cpu_percent(interval=1)
                ram = p.memory_info().rss / (1024 * 1024)
                self.root.after(0, lambda: self.perf_lbl.config(text=f"CPU: {cpu}% | RAM: {ram:.1f} MB"))
            except psutil.NoSuchProcess:
                break
            time.sleep(1)

if __name__ == "__main__":
    root = tk.Tk()
    app = CastTVController(root)
    root.mainloop()
