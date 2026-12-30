import threading
import tkinter as tk
from tkinter import ttk, messagebox
import serial
import serial.tools.list_ports


class ScaraControlGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("SCARA Speed & Time Control")
        self.root.geometry("660x540")

        self.ser = None
        self.reading = False

        self.axes = ["X", "Y", "Z", "A"]
        self.default_speeds = {"X": "1100", "Y": "1100", "Z": "550", "A": "800"}
        self.speed_vars = {ax: tk.StringVar(value=self.default_speeds[ax]) for ax in self.axes}

        self.selected_axis = tk.StringVar(value="A")
        self.single_dir = tk.StringVar(value="+")
        self.single_sec = tk.StringVar(value="4")

        self.all_dir = tk.StringVar(value="+")
        self.all_sec = tk.StringVar(value="3")

        self._build_ui()
        self.refresh_ports()

    def _build_ui(self):
        pad = {"padx": 8, "pady": 6}

        ttk.Label(self.root, text="SCARA Robot Control", font=("Segoe UI", 20)).pack(pady=(10, 6))

        top = ttk.Frame(self.root)
        top.pack(fill="x", padx=14, pady=4)

        ttk.Label(top, text="Port:").pack(side="left")
        self.port_cb = ttk.Combobox(top, width=12, state="readonly")
        self.port_cb.pack(side="left", padx=(4, 8))

        ttk.Button(top, text="Yenile", command=self.refresh_ports).pack(side="left", padx=2)
        self.conn_btn = ttk.Button(top, text="Baglan", command=self.toggle_connection)
        self.conn_btn.pack(side="left", padx=4)
        ttk.Button(top, text="Kes", command=self.stop_action).pack(side="left", padx=4)
        ttk.Button(top, text="Hizlari Goster (D)", command=lambda: self.send_cmd("D")).pack(side="right")

        mid = ttk.Frame(self.root)
        mid.pack(fill="both", expand=False, padx=14, pady=6)

        speed_box = ttk.LabelFrame(mid, text="Eksen Hizlari (us - kucuk = hizli)")
        speed_box.pack(side="left", fill="both", expand=True, padx=(0, 6))

        labels = {
            "X": "X",
            "Y": "Y",
            "Z": "Z",
            "A": "A (Bagimsiz)",
        }

        for row, ax in enumerate(self.axes):
            ttk.Label(speed_box, text=labels[ax], width=14).grid(row=row, column=0, sticky="w", **pad)
            entry = ttk.Entry(speed_box, textvariable=self.speed_vars[ax], width=8)
            entry.grid(row=row, column=1, **pad)
            ttk.Button(
                speed_box,
                text="Kaydet",
                command=lambda a=ax: self.save_speed(a),
            ).grid(row=row, column=2, **pad)

        right_col = ttk.Frame(mid)
        right_col.pack(side="left", fill="both", expand=True, padx=(6, 0))

        single_box = ttk.LabelFrame(right_col, text="Tek Eksen Sureli Calistir")
        single_box.pack(fill="x", pady=(0, 8))

        r_axis = ttk.Frame(single_box)
        r_axis.pack(fill="x", padx=8, pady=4)
        ttk.Label(r_axis, text="Eksen:").pack(side="left")
        for ax in self.axes:
            ttk.Radiobutton(r_axis, text=ax, variable=self.selected_axis, value=ax).pack(side="left", padx=4)

        r_dir = ttk.Frame(single_box)
        r_dir.pack(fill="x", padx=8, pady=4)
        ttk.Label(r_dir, text="Yon:").pack(side="left")
        ttk.Radiobutton(r_dir, text="+", variable=self.single_dir, value="+").pack(side="left", padx=6)
        ttk.Radiobutton(r_dir, text="-", variable=self.single_dir, value="-").pack(side="left", padx=6)
        ttk.Label(r_dir, text="Sure (sn):").pack(side="left", padx=(10, 4))
        ttk.Entry(r_dir, textvariable=self.single_sec, width=6).pack(side="left")

        ttk.Button(single_box, text="EKSENI CALISTIR", command=self.run_single_axis).pack(fill="x", padx=8, pady=6)

        all_box = ttk.LabelFrame(right_col, text="Tum Eksenler Ayni Anda")
        all_box.pack(fill="x")

        r_all = ttk.Frame(all_box)
        r_all.pack(fill="x", padx=8, pady=4)
        ttk.Label(r_all, text="Yon:").pack(side="left")
        ttk.Radiobutton(r_all, text="+", variable=self.all_dir, value="+").pack(side="left", padx=6)
        ttk.Radiobutton(r_all, text="-", variable=self.all_dir, value="-").pack(side="left", padx=6)
        ttk.Label(r_all, text="Sure (sn):").pack(side="left", padx=(10, 4))
        ttk.Entry(r_all, textvariable=self.all_sec, width=6).pack(side="left")

        ttk.Button(all_box, text="TUMUNU CALISTIR", command=self.run_all_axes).pack(fill="x", padx=8, pady=6)

        log_box = ttk.LabelFrame(self.root, text="Arduino Durum / Log")
        log_box.pack(fill="both", expand=True, padx=14, pady=(4, 12))

        self.log_text = tk.Text(log_box, height=8, bg="#0b2d6b", fg="#e6f0ff", insertbackground="white")
        self.log_text.pack(fill="both", expand=True, padx=6, pady=6)

    def log(self, msg: str):
        self.root.after(0, self._append_log, msg)

    def _append_log(self, msg: str):
        self.log_text.insert("end", msg + "\n")
        self.log_text.see("end")

    def refresh_ports(self):
        ports = [p.device for p in serial.tools.list_ports.comports()]
        self.port_cb["values"] = ports
        if ports and not self.port_cb.get():
            self.port_cb.set(ports[0])

    def toggle_connection(self):
        if self.ser and self.ser.is_open:
            self.reading = False
            try:
                self.ser.close()
            except Exception:
                pass
            self.ser = None
            self.conn_btn.config(text="Baglan")
            self.log("Baglanti kapatildi.")
            return

        port = self.port_cb.get().strip()
        if not port:
            messagebox.showwarning("Port Yok", "Once bir COM port sec.")
            return

        try:
            self.ser = serial.Serial(port, 115200, timeout=0.2)
            self.reading = True
            self.conn_btn.config(text="Kes / Ayir")
            self.log(f"{port} baglandi (115200).")
            threading.Thread(target=self._read_loop, daemon=True).start()
        except Exception as exc:
            messagebox.showerror("Baglanti Hatasi", str(exc))

    def _read_loop(self):
        while self.reading and self.ser and self.ser.is_open:
            try:
                line = self.ser.readline().decode("utf-8", errors="ignore").strip()
                if line:
                    self.log(line)
            except Exception:
                break

    def send_cmd(self, cmd: str):
        if not self.ser or not self.ser.is_open:
            self.log(f"[UYARI] Bagli degil -> {cmd}")
            return
        try:
            self.ser.write((cmd.strip() + "\n").encode("utf-8"))
            self.log(f"> {cmd}")
        except Exception as exc:
            self.log(f"[HATA] {exc}")

    def save_speed(self, axis: str):
        val = self.speed_vars[axis].get().strip()
        if not val.isdigit() or not (150 <= int(val) <= 10000):
            messagebox.showwarning("Gecersiz Hiz", "Hiz 150-10000 us araliginda olmali.")
            return
        self.send_cmd(f"H {axis} {val}")

    def run_single_axis(self):
        axis = self.selected_axis.get()
        direction = self.single_dir.get()
        sec = self.single_sec.get().strip().replace(",", ".")
        try:
            if float(sec) <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Gecersiz Sure", "Sure 0'dan buyuk olmali.")
            return
        threading.Thread(target=self.send_cmd, args=(f"S {axis} {direction} {sec}",), daemon=True).start()

    def run_all_axes(self):
        direction = self.all_dir.get()
        sec = self.all_sec.get().strip().replace(",", ".")
        try:
            if float(sec) <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Gecersiz Sure", "Sure 0'dan buyuk olmali.")
            return
        threading.Thread(target=self.send_cmd, args=(f"T {direction} {sec}",), daemon=True).start()

    def stop_action(self):
        self.toggle_connection()


if __name__ == "__main__":
    root = tk.Tk()
    ScaraControlGUI(root)
    root.mainloop()