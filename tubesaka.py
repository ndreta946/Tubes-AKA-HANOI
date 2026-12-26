import os
import sys
import time
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


def hanoi_rekursif(n):
    asal = list(range(n, 0, -1))
    transit = []
    tujuan = []

    def pindahkan(k, src, aux, dst):
        if k == 1:
            dst.append(src.pop())
            return 1
        langkah = 0
        langkah += pindahkan(k - 1, src, dst, aux)
        dst.append(src.pop())
        langkah += 1
        langkah += pindahkan(k - 1, aux, src, dst)
        return langkah

    total_langkah = pindahkan(n, asal, transit, tujuan)
    return total_langkah, asal, transit, tujuan


def hanoi_iteratif(n):
    total_langkah = (2 ** n) - 1
    asal = list(range(n, 0, -1))
    transit = []
    tujuan = []

    if n % 2 == 0:
        x, y = transit, tujuan
    else:
        x, y = tujuan, transit

    def pindah_legal(tiang_a, tiang_b):
        if not tiang_a:
            tiang_a.append(tiang_b.pop())
        elif not tiang_b:
            tiang_b.append(tiang_a.pop())
        elif tiang_a[-1] > tiang_b[-1]:
            tiang_a.append(tiang_b.pop())
        else:
            tiang_b.append(tiang_a.pop())

    for i in range(1, total_langkah + 1):
        if i % 3 == 1:
            pindah_legal(asal, x)
        elif i % 3 == 2:
            pindah_legal(asal, y)
        else:
            pindah_legal(x, y)

    return total_langkah, asal, transit, tujuan


def muat_info_dataset(filepath="amazon_delivery.csv"):
    try:
        df = pd.read_csv(resource_path(filepath))
        jml_kategori = df["Category"].nunique()
        jml_baris = len(df)
        return jml_baris, jml_kategori
    except Exception:
        return None, 16


class AplikasiHanoiLogistik:
    def __init__(self, root):
        self.root = root
        self.root.title("Analisis Kompleksitas Menara Hanoi - Logistik Amazon")
        self.root.geometry("1080x680")

        jml_baris, self.max_kategori = muat_info_dataset()

        header_frame = tk.Frame(root, bg="#1f4e79", pady=10)
        header_frame.pack(fill="x")
        tk.Label(
            header_frame,
            text="Perbandingan Menara Hanoi: Iteratif vs Rekursif (O(2^n))",
            font=("Arial", 14, "bold"),
            fg="white",
            bg="#1f4e79"
        ).pack()

        info_text = (
            f"Dataset: amazon_delivery.csv ({jml_baris:,} pesanan | {self.max_kategori} kategori sortir unik)"
            if jml_baris
            else "Dataset: amazon_delivery.csv tidak ditemukan di folder ini (menggunakan default n=16)"
        )
        tk.Label(header_frame, text=info_text, font=("Arial", 9), fg="#dce6f1", bg="#1f4e79").pack()

        control_frame = tk.LabelFrame(root, text="Pengaturan Pengujian", padx=10, pady=8)
        control_frame.pack(fill="x", padx=12, pady=8)

        tk.Label(control_frame, text="Pilih Algoritma:").grid(row=0, column=0, sticky="w", padx=5)
        self.mode_var = tk.StringVar(value="Keduanya")
        for idx, teks in enumerate(["Keduanya", "Rekursif", "Iteratif"]):
            tk.Radiobutton(
                control_frame, text=teks, variable=self.mode_var, value=teks
            ).grid(row=0, column=idx + 1, padx=5)

        tk.Label(control_frame, text="Daftar Ukuran Input n (pisahkan koma, maks 20):").grid(
            row=1, column=0, sticky="w", padx=5, pady=6
        )
        self.input_n_var = tk.StringVar(value="2, 4, 6, 8, 10, 12, 14, 16, 18")
        tk.Entry(control_frame, textvariable=self.input_n_var, width=35).grid(
            row=1, column=1, columnspan=3, sticky="w", padx=5
        )

        tk.Button(
            control_frame,
            text=f"Gunakan n Dataset (2..{self.max_kategori})",
            command=self.set_n_dataset,
            bg="#e7e6e6"
        ).grid(row=1, column=4, padx=5)

        tk.Button(
            control_frame,
            text="Jalankan Pengujian",
            command=self.jalankan_pengujian,
            bg="#2e7d32",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=12
        ).grid(row=0, column=4, padx=5, sticky="ew")

        main_frame = tk.Frame(root)
        main_frame.pack(fill="both", expand=True, padx=12, pady=5)

        table_frame = tk.LabelFrame(main_frame, text="Tabel Perbandingan Running Time (ms)")
        table_frame.pack(side="left", fill="both", expand=False, padx=(0, 8))

        kolom = ("n", "langkah", "rekursif", "iteratif")
        self.tree = ttk.Treeview(table_frame, columns=kolom, show="headings", height=20)
        self.tree.heading("n", text="Input (n)")
        self.tree.heading("langkah", text="Langkah (2^n - 1)")
        self.tree.heading("rekursif", text="Rekursif (ms)")
        self.tree.heading("iteratif", text="Iteratif (ms)")

        self.tree.column("n", width=65, anchor="center")
        self.tree.column("langkah", width=115, anchor="e")
        self.tree.column("rekursif", width=105, anchor="e")
        self.tree.column("iteratif", width=105, anchor="e")
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)

        graph_frame = tk.LabelFrame(main_frame, text="Grafik Perbandingan Running Time")
        graph_frame.pack(side="right", fill="both", expand=True)

        self.fig, self.ax = plt.subplots(figsize=(6, 4.5), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def set_n_dataset(self):
        daftar = ", ".join(str(i) for i in range(2, self.max_kategori + 1, 2))
        self.input_n_var.set(daftar)

    def jalankan_pengujian(self):
        try:
            daftar_n = sorted(set(int(x.strip()) for x in self.input_n_var.get().split(",") if x.strip()))
            if not daftar_n or any(n < 1 or n > 20 for n in daftar_n):
                raise ValueError
        except ValueError:
            messagebox.showerror("Input Tidak Valid", "Masukkan angka n antara 1 sampai 20, dipisahkan koma.")
            return

        mode = self.mode_var.get()

        for item in self.tree.get_children():
            self.tree.delete(item)

        waktu_rekursif = []
        waktu_iteratif = []

        for n in daftar_n:
            total_langkah = (2 ** n) - 1
            expected = list(range(n, 0, -1))
            t_rek_str = "-"
            t_ite_str = "-"

            if mode in ("Keduanya", "Rekursif"):
                mulai = time.perf_counter()
                langkah_r, asal_r, transit_r, tujuan_r = hanoi_rekursif(n)
                durasi_ms = (time.perf_counter() - mulai) * 1000
                assert langkah_r == total_langkah and not asal_r and not transit_r and tujuan_r == expected
                waktu_rekursif.append(durasi_ms)
                t_rek_str = f"{durasi_ms:.4f}"

            if mode in ("Keduanya", "Iteratif"):
                mulai = time.perf_counter()
                langkah_i, asal_i, transit_i, tujuan_i = hanoi_iteratif(n)
                durasi_ms = (time.perf_counter() - mulai) * 1000
                assert langkah_i == total_langkah and not asal_i and not transit_i and tujuan_i == expected
                waktu_iteratif.append(durasi_ms)
                t_ite_str = f"{durasi_ms:.4f}"

            self.tree.insert("", "end", values=(n, f"{total_langkah:,}", t_rek_str, t_ite_str))

        self.ax.clear()
        if waktu_rekursif:
            self.ax.plot(daftar_n, waktu_rekursif, marker="o", color="#1f77b4", linewidth=2, label="Rekursif O(2^n)")
        if waktu_iteratif:
            self.ax.plot(daftar_n, waktu_iteratif, marker="s", color="#d62728", linewidth=2, label="Iteratif O(2^n)")

        self.ax.set_title("Running Time Menara Hanoi: Iteratif vs Rekursif")
        self.ax.set_xlabel("Jumlah Tahap Sortir Paket (n)")
        self.ax.set_ylabel("Waktu Eksekusi (milidetik)")
        self.ax.grid(True, linestyle="--", alpha=0.6)
        self.ax.legend()
        self.fig.tight_layout()
        self.canvas.draw()


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiHanoiLogistik(root)
    root.mainloop()
