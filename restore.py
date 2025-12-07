#!/usr/bin/env python3
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import subprocess
import os
import threading
import re

class MP4FixerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MP4 Fixer - Perbaiki Durasi Video")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        
        # Variabel
        self.input_file = ""
        self.output_file = ""
        self.process = None
        
        # Style
        self.bg_color = "#f0f0f0"
        self.root.configure(bg=self.bg_color)
        
        # Header
        header_frame = tk.Frame(root, bg="#2c3e50", height=60)
        header_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            header_frame, 
            text="🔧 MP4 Fixer", 
            font=("Arial", 16, "bold"),
            bg="#2c3e50", 
            fg="white"
        )
        title_label.pack(pady=15)
        
        # Main Frame
        main_frame = tk.Frame(root, bg=self.bg_color, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # File Selection
        file_frame = tk.Frame(main_frame, bg=self.bg_color)
        file_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(
            file_frame, 
            text="Pilih File MP4 Rusak:", 
            font=("Arial", 10, "bold"),
            bg=self.bg_color
        ).pack(anchor=tk.W)
        
        self.file_entry = tk.Entry(file_frame, width=50, font=("Arial", 10))
        self.file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        browse_btn = tk.Button(
            file_frame, 
            text="Browse...", 
            command=self.browse_file,
            bg="#3498db", 
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.RAISED,
            bd=2
        )
        browse_btn.pack(side=tk.RIGHT)
        
        # Progress Bar
        self.progress_frame = tk.Frame(main_frame, bg=self.bg_color)
        self.progress_frame.pack(fill=tk.X, pady=10)
        
        self.progress = tk.Canvas(
            self.progress_frame, 
            height=20, 
            bg="white", 
            highlightthickness=1,
            highlightbackground="#bdc3c7"
        )
        self.progress.pack(fill=tk.X)
        
        self.progress_label = tk.Label(
            self.progress_frame, 
            text="Status: Siap", 
            font=("Arial", 9),
            bg=self.bg_color
        )
        self.progress_label.pack(anchor=tk.W)
        
        # Log Area
        log_frame = tk.Frame(main_frame, bg=self.bg_color)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tk.Label(
            log_frame, 
            text="Log Proses:", 
            font=("Arial", 10, "bold"),
            bg=self.bg_color
        ).pack(anchor=tk.W)
        
        self.log_area = scrolledtext.ScrolledText(
            log_frame, 
            width=60, 
            height=10,
            font=("Courier", 9),
            bg="white",
            relief=tk.SUNKEN,
            bd=2
        )
        self.log_area.pack(fill=tk.BOTH, expand=True)
        
        # Buttons
        btn_frame = tk.Frame(main_frame, bg=self.bg_color)
        btn_frame.pack(fill=tk.X, pady=10)
        
        self.fix_btn = tk.Button(
            btn_frame, 
            text="🔧 Perbaiki File", 
            command=self.start_fix,
            bg="#27ae60", 
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.RAISED,
            bd=2,
            width=15
        )
        self.fix_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = tk.Button(
            btn_frame, 
            text="⏹ Hentikan", 
            command=self.stop_process,
            bg="#e74c3c", 
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.RAISED,
            bd=2,
            width=15,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        exit_btn = tk.Button(
            btn_frame, 
            text="Keluar", 
            command=root.quit,
            bg="#95a5a6", 
            fg="white",
            font=("Arial", 10, "bold"),
            relief=tk.RAISED,
            bd=2,
            width=15
        )
        exit_btn.pack(side=tk.RIGHT, padx=5)
        
        # Footer
        footer_frame = tk.Frame(root, bg="#34495e", height=30)
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        footer_label = tk.Label(
            footer_frame, 
            text="MP4 Fixer v1.0 - Memperbaiki durasi video yang salah", 
            font=("Arial", 8),
            bg="#34495e", 
            fg="white"
        )
        footer_label.pack(pady=5)
    
    def browse_file(self):
        file_path = filedialog.askopenfilename(
            title="Pilih File MP4 Rusak",
            filetypes=[("MP4 Files", "*.mp4"), ("All Files", "*.*")]
        )
        if file_path:
            self.input_file = file_path
            self.file_entry.delete(0, tk.END)
            self.file_entry.insert(0, file_path)
            self.log("✅ File dipilih: " + os.path.basename(file_path))
    
    def log(self, message):
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.root.update_idletasks()
    
    def update_progress(self, value, text):
        self.progress.delete("all")
        self.progress.create_rectangle(0, 0, int(value * self.progress.winfo_width()), 20, fill="#3498db", outline="")
        self.progress_label.config(text=f"Status: {text}")
        self.root.update_idletasks()
    
    def start_fix(self):
        if not self.input_file:
            messagebox.showwarning("Peringatan", "Silakan pilih file MP4 terlebih dahulu!")
            return
        
        self.fix_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.log_area.delete(1.0, tk.END)
        self.update_progress(0, "Memulai perbaikan...")
        
        # Jalankan proses di thread terpisah
        threading.Thread(target=self.fix_mp4, daemon=True).start()
    
    def stop_process(self):
        if self.process:
            self.process.terminate()
            self.log("❌ Proses dihentikan oleh pengguna")
            self.update_progress(0, "Proses dihentikan")
            self.fix_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
    
    def get_duration(self, file_path):
        """Mendapatkan durasi video dalam detik menggunakan ffprobe"""
        cmd = [
            'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
            '-of', 'csv=p=0', file_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return float(result.stdout.strip())
        except:
            return 0.0
    
    def fix_mp4(self):
        try:
            input_file = self.input_file
            base_name = os.path.splitext(input_file)[0]
            output_file = f"{base_name}_fixed.mp4"
            self.output_file = output_file
            
            self.log(f"🔧 Memperbaiki file: {os.path.basename(input_file)}")
            self.log("⏳ Memeriksa durasi asli...")
            
            original_duration = self.get_duration(input_file)
            self.log(f"📏 Durasi asli: {original_duration:.2f} detik")
            
            # Metode 1: Perbaikan metadata tanpa re-encode
            self.log("\n🔧 Metode 1: Perbaikan metadata...")
            self.update_progress(0.2, "Memperbaiki metadata...")
            
            cmd = [
                'ffmpeg', '-i', input_file, '-c', 'copy', '-map_metadata', '-1',
                '-movflags', '+faststart', '-y', output_file
            ]
            
            self.process = subprocess.Popen(
                cmd, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.STDOUT,
                universal_newlines=True
            )
            
            for line in self.process.stdout:
                if "time=" in line:
                    time_match = re.search(r"time=(\d+):(\d+):(\d+\.\d+)", line)
                    if time_match:
                        hours = int(time_match.group(1))
                        minutes = int(time_match.group(2))
                        seconds = float(time_match.group(3))
                        total_seconds = hours * 3600 + minutes * 60 + seconds
                        progress = min(total_seconds / 3600, 1.0)  # Asumsi max 1 jam
                        self.update_progress(progress, "Memproses...")
            
            self.process.wait()
            
            fixed_duration = self.get_duration(output_file)
            self.log(f"📏 Durasi setelah perbaikan: {fixed_duration:.2f} detik")
            
            if fixed_duration > 3000:  # Lebih dari 50 menit
                self.log("✅ Berhasil! File telah diperbaiki.")
                self.update_progress(1.0, "Perbaikan selesai!")
                messagebox.showinfo("Sukses", f"File berhasil diperbaiki!\nDisimpan sebagai: {output_file}")
                self.fix_btn.config(state=tk.NORMAL)
                self.stop_btn.config(state=tk.DISABLED)
                return
            
            # Metode 2: Rebuild timestamp
            self.log("\n🔧 Metode 2: Rebuild timestamp...")
            self.update_progress(0.4, "Rebuild timestamp...")
            
            cmd = [
                'ffmpeg', '-fflags', '+genpts', '-i', input_file, '-c', 'copy',
                '-map_metadata', '-1', '-y', output_file
            ]
            
            self.process = subprocess.Popen(
                cmd, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.STDOUT,
                universal_newlines=True
            )
            
            for line in self.process.stdout:
                if "time=" in line:
                    time_match = re.search(r"time=(\d+):(\d+):(\d+\.\d+)", line)
                    if time_match:
                        hours = int(time_match.group(1))
                        minutes = int(time_match.group(2))
                        seconds = float(time_match.group(3))
                        total_seconds = hours * 3600 + minutes * 60 + seconds
                        progress = min(0.4 + (total_seconds / 3600) * 0.4, 0.8)
                        self.update_progress(progress, "Memproses...")
            
            self.process.wait()
            
            fixed_duration = self.get_duration(output_file)
            self.log(f"📏 Durasi setelah rebuild: {fixed_duration:.2f} detik")
            
            if fixed_duration > 3000:
                self.log("✅ Berhasil setelah rebuild timestamp!")
                self.update_progress(1.0, "Perbaikan selesai!")
                messagebox.showinfo("Sukses", f"File berhasil diperbaiki!\nDisimpan sebagai: {output_file}")
                self.fix_btn.config(state=tk.NORMAL)
                self.stop_btn.config(state=tk.DISABLED)
                return
            
            # Metode 3: Re-encode video
            self.log("\n🔧 Metode 3: Re-encode video (mungkin memakan waktu lama)...")
            self.update_progress(0.8, "Re-encode video...")
            
            cmd = [
                'ffmpeg', '-i', input_file, '-c:v', 'libx264', '-preset', 'fast',
                '-crf', '23', '-c:a', 'aac', '-b:a', '128k', '-y', output_file
            ]
            
            self.process = subprocess.Popen(
                cmd, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.STDOUT,
                universal_newlines=True
            )
            
            for line in self.process.stdout:
                if "time=" in line:
                    time_match = re.search(r"time=(\d+):(\d+):(\d+\.\d+)", line)
                    if time_match:
                        hours = int(time_match.group(1))
                        minutes = int(time_match.group(2))
                        seconds = float(time_match.group(3))
                        total_seconds = hours * 3600 + minutes * 60 + seconds
                        progress = min(0.8 + (total_seconds / 3600) * 0.2, 1.0)
                        self.update_progress(progress, "Re-encoding...")
            
            self.process.wait()
            
            fixed_duration = get_duration(output_file)
            self.log(f"📏 Durasi setelah re-encode: {fixed_duration:.2f} detik")
            
            if fixed_duration > 3000:
                self.log("✅ Berhasil setelah re-encode!")
                self.update_progress(1.0, "Perbaikan selesai!")
                messagebox.showinfo("Sukses", f"File berhasil diperbaiki!\nDisimpan sebagai: {output_file}")
            else:
                self.log("❌ Gagal memperbaiki durasi video")
                self.update_progress(0, "Perbaikan gagal")
                messagebox.showerror("Gagal", "Tidak dapat memperbaiki file. Coba metode manual.")
            
            self.fix_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            
        except Exception as e:
            self.log(f"❌ Error: {str(e)}")
            self.update_progress(0, "Terjadi kesalahan")
            messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")
            self.fix_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = MP4FixerApp(root)
    root.mainloop()