"""Antarmuka pengguna berbasis grafis menggunakan library bawaan tkinter."""
# Library tkinter menyediakan komponen GUI dasar, ttk untuk widget modern, dan messagebox untuk dialog pop-up
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pathlib import Path  # Lokasi file penyimpanan relatif terhadap proyek.
from .akun import LayananAkun
from .adopsi import LayananAdopsi, STATUS_PENGAJUAN

from .layanan import Katalog, KUNCI_URUT, hitung_status, hitung_multi_status
from .model import JENIS_HEWAN, KELAMIN_HEWAN, STATUS_HEWAN


class FormHewan(tk.Toplevel):
    """Jendela dialog form untuk menambah atau mengubah data hewan."""

    def __init__(self, induk, judul, hewan=None, saat_simpan=None, kunci_status=False):
        """Membangun komponen input form dan mengisi data lama jika dalam mode ubah."""
        super().__init__(induk)
        self.title(judul)
        self.resizable(False, False)
        self.transient(induk)
        self.grab_set()
        self.saat_simpan = saat_simpan

        self.var = {
            "nama": tk.StringVar(),
            "jenis": tk.StringVar(value=JENIS_HEWAN[0]),
            "usia": tk.StringVar(),
            "kelamin": tk.StringVar(value=KELAMIN_HEWAN[0]),
            "kesehatan": tk.StringVar(),
            "deskripsi": tk.StringVar(),
            "status": tk.StringVar(value=STATUS_HEWAN[0]),
        }
        if hewan is not None:
            for kunci, variabel in self.var.items():
                variabel.set(getattr(hewan, kunci))

        baris_form = [
            ("Nama", "nama", None),
            ("Jenis", "jenis", JENIS_HEWAN),
            ("Usia (tahun)", "usia", None),
            ("Jenis kelamin", "kelamin", KELAMIN_HEWAN),
            ("Kondisi kesehatan", "kesehatan", None),
            ("Deskripsi", "deskripsi", None),
            ("Status dasar (terkunci)" if kunci_status else "Status", "status", STATUS_HEWAN),
        ]
        for i, (label, kunci, pilihan) in enumerate(baris_form):
            ttk.Label(self, text=label).grid(
                row=i, column=0, sticky="w", padx=10, pady=4)
            if pilihan:
                widget = ttk.Combobox(self, textvariable=self.var[kunci],
                                      values=pilihan, state="readonly",
                                      width=28)
            else:
                widget = ttk.Entry(self, textvariable=self.var[kunci],
                                   width=31)
            if kunci == "status" and kunci_status:
                widget.configure(state="disabled")
            widget.grid(row=i, column=1, padx=10, pady=4)

        frame = ttk.Frame(self)
        frame.grid(row=len(baris_form), column=0, columnspan=2, pady=10)
        ttk.Button(frame, text="Simpan", command=self.simpan).pack(
            side="left", padx=5)
        ttk.Button(frame, text="Batal", command=self.destroy).pack(
            side="left", padx=5)

    def simpan(self):
        """Mengumpulkan input form lalu mengirimkannya sebagai keyword argument ke callback."""
        data = {kunci: variabel.get() for kunci, variabel in self.var.items()}
        try:
            self.saat_simpan(**data)
        except (ValueError, OSError) as error:
            messagebox.showerror("Input tidak valid", str(error), parent=self)
            return
        self.destroy()


class AplikasiPawCare(tk.Tk):
    """Jendela utama aplikasi manajemen dan adopsi hewan PawCare."""

    def __init__(self, folder=None):
        """Siapkan layanan dan tampilkan login sebelum katalog dapat diakses."""
        super().__init__()
        self.title("PawCare - Pengelolaan dan Adopsi Hewan")
        folder = Path(folder) if folder else Path(__file__).resolve().parent.parent
        try:
            self.akun = LayananAkun(folder / "data_pengguna.txt")
            self.akun.buat_akun_dummy()
            self.katalog = Katalog(folder / "data_hewan.txt")
            self.adopsi = LayananAdopsi(self.akun, self.katalog, folder / "data_pengajuan.txt")
        except (ValueError, OSError) as error:
            messagebox.showerror("Gagal membuka PawCare", str(error), parent=self)
            self.destroy()
            return
        self.tampil_login()

    def bersihkan_layar(self):
        """Hapus widget lama serta dialog saat berpindah layar."""
        for widget in self.winfo_children():
            widget.destroy()

    def tampil_login(self):
        """Menampilkan halaman login dengan pilihan role."""

        self.bersihkan_layar()

        self.geometry("490x390")
        self.minsize(450, 350)

        frame = ttk.Frame(self, padding=30)

        frame.pack(
            expand=True,
            fill="both"
        )

        # Judul aplikasi

        ttk.Label(
            frame,
            text="PawCare",
            font=("TkDefaultFont", 23, "bold")
        ).pack(pady=(0, 5))

        ttk.Label(
            frame,
            text="Login sebagai"
        ).pack(pady=(0, 5))

        # Variabel input

        self.login_var = {
            "role": tk.StringVar(value="pengguna"),
            "username": tk.StringVar(),
            "password": tk.StringVar()
        }

        # Pilihan admin dan pengguna

        pilihan = ttk.Frame(frame)
        pilihan.pack(pady=8)

        ttk.Radiobutton(
            pilihan,
            text="Admin",
            variable=self.login_var["role"],
            value="admin"
        ).pack(side="left", padx=12)

        ttk.Radiobutton(
            pilihan,
            text="Pengguna",
            variable=self.login_var["role"],
            value="pengguna"
        ).pack(side="left", padx=12)

        # Form login

        form = ttk.Frame(frame)
        form.pack(fill="x")

        fields = [
            ("Username", "username"),
            ("Password", "password")
        ]

        for i, (label, key) in enumerate(fields):

            ttk.Label(
                form,
                text=label
            ).grid(
                row=i,
                column=0,
                sticky="w",
                pady=5
            )

            entry = ttk.Entry(
                form,
                textvariable=self.login_var[key],
                show="*" if key == "password" else ""
            )

            entry.grid(
                row=i,
                column=1,
                sticky="ew",
                padx=(12, 0),
                pady=5
            )

            entry.bind(
                "<Return>",
                lambda e: self.masuk()
            )

        form.columnconfigure(1, weight=1)

        # Tombol login

        ttk.Button(
            frame,
            text="Login",
            command=self.masuk
        ).pack(
            fill="x",
            pady=(14, 6)
        )

        # Tombol registrasi

        ttk.Button(
            frame,
            text="Daftar akun pengguna",
            command=self.buka_registrasi
        ).pack(fill="x")

    def masuk(self):
        """Memvalidasi login berdasarkan pilihan role."""

        d = {
            k: v.get()
            for k, v in self.login_var.items()
            }

        try:
            self.akun.login(
                d["username"],
                d["password"],
                d["role"]
            )

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Gagal masuk",
                str(error),
                parent=self
            )

            return
        self.tampil_dashboard()
    

    def buka_registrasi(self):
        """Buka formulir registrasi khusus pengguna."""
        FormAkun(self, self.akun)

    def logout(self):
        """Akhiri sesi lalu kembali ke halaman login."""
        self.akun.logout()
        self.tampil_login()

    def tampil_dashboard(self):
        """Bangun katalog lama dengan navigasi dan tombol sesuai role."""
        akun = self.akun.wajib()
        self.bersihkan_layar()
        self.geometry("1040x590")
        self.minsize(900, 480)
        header = ttk.Frame(self, padding=8)
        header.pack(fill="x")
        ttk.Label(header, text="PawCare | " + ("Admin" if akun.role == "admin" else "Pengguna"), font=("TkDefaultFont", 15, "bold")).pack(side="left")
        ttk.Button(header, text="Logout", command=self.logout).pack(side="right")
        ttk.Button(header, text="Kelola Pengajuan" if akun.role == "admin" else "Riwayat Pengajuan", command=self.buka_pengajuan).pack(side="right", padx=6)
        ttk.Label(header, text=akun.nama).pack(side="right", padx=8)
        self.buat_filter()
        self.buat_tabel()
        self.buat_tombol()
        self.muat_tabel()

    def buka_pengajuan(self):
        """Buka tabel pengajuan sesuai hak akses sesi."""
        JendelaPengajuan(self)

    def ajukan_adopsi(self):
        """Buka form pengajuan untuk hewan tersedia."""
        h = self.hewan_terpilih()
        if h is None:
            return
        if h.status != "Tersedia":
            messagebox.showwarning("Tidak tersedia", "Hewan sedang diproses atau telah diadopsi.", parent=self)
            return
        FormAdopsi(self, h)

    def buat_combobox(self, induk, label, variabel, nilai, lebar):
        """Membuat dropdown pilihan filter yang otomatis memperbarui tabel saat dipilih."""
        ttk.Label(induk, text=label).pack(side="left", padx=(8, 2))
        kotak = ttk.Combobox(induk, textvariable=variabel, values=nilai,
                             state="readonly", width=lebar)
        kotak.pack(side="left")
        kotak.bind("<<ComboboxSelected>>", lambda e: self.muat_tabel())

    def buat_filter(self):
        """Membangun bar pencarian Nama/ID, filter kategori, pilihan urut, dan tombol reset."""
        self.var_cari = tk.StringVar()
        self.var_jenis = tk.StringVar(value="Semua")
        self.var_status = tk.StringVar(value="Semua")
        self.var_urut = tk.StringVar(value="ID")
        self.var_menurun = tk.BooleanVar(value=False)

        frame = ttk.Frame(self, padding=8)
        frame.pack(fill="x")
        ttk.Label(frame, text="Cari (Nama/ID):").pack(side="left")
        ttk.Entry(frame, textvariable=self.var_cari, width=16).pack(
            side="left", padx=4)
        self.var_cari.trace_add("write", lambda *args: self.muat_tabel())

        self.buat_combobox(frame, "Jenis:", self.var_jenis,
                           ("Semua",) + JENIS_HEWAN, 9)
        self.buat_combobox(frame, "Status:", self.var_status,
                           ("Semua",) + STATUS_HEWAN, 10)
        self.buat_combobox(frame, "Urutkan:", self.var_urut,
                           tuple(KUNCI_URUT), 7)
        ttk.Checkbutton(frame, text="Menurun", variable=self.var_menurun,
                        command=self.muat_tabel).pack(side="left", padx=8)
        ttk.Button(frame, text="Reset", command=self.reset_filter).pack(
            side="left")

    def buat_tabel(self):
        """Membangun komponen Treeview untuk menampilkan data hewan secara tabular."""
        kolom = ("id", "nama", "jenis", "usia", "kelamin", "kesehatan",
                 "status")
        judul = ("ID", "Nama", "Jenis", "Usia", "Kelamin", "Kesehatan",
                 "Status")
        lebar = (60, 110, 90, 60, 80, 220, 90)

        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=8)
        self.tabel = ttk.Treeview(frame, columns=kolom, show="headings",
                                  selectmode="browse")
        for k, j, l in zip(kolom, judul, lebar):
            self.tabel.heading(k, text=j)
            self.tabel.column(k, width=l, anchor="w")
        scroll = ttk.Scrollbar(frame, orient="vertical",
                               command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=scroll.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tabel.bind("<Double-1>", lambda e: self.lihat_detail())

    def buat_tombol(self):
        """Membangun bar tombol aksi CRUD, detail, dan label ringkasan status."""
        frame = ttk.Frame(self, padding=8)
        frame.pack(fill="x")
        if self.akun.wajib().role == "admin":
            for judul, aksi in (("Tambah", self.tambah_hewan), ("Ubah", self.ubah_hewan), ("Hapus", self.hapus_hewan)):
                ttk.Button(frame, text=judul, command=aksi).pack(side="left", padx=3)
        else:
            ttk.Button(frame, text="Ajukan Adopsi", command=self.ajukan_adopsi).pack(side="left", padx=3)
        ttk.Button(frame, text="Detail", command=self.lihat_detail).pack(
            side="left", padx=3)
        self.label_info = ttk.Label(frame, text="")
        self.label_info.pack(side="right")

    def muat_tabel(self):
        """Memuat ulang isi tabel sesuai filter aktif dan memperbarui info agregat status."""
        hasil = self.adopsi.daftar_hewan(
            kata=self.var_cari.get().strip(),
            jenis=self.var_jenis.get(),
            status=self.var_status.get(),
            urut=self.var_urut.get(),
            menurun=self.var_menurun.get(),
        )
        for item in self.tabel.get_children():
            self.tabel.delete(item)
        for h in hasil:
            self.tabel.insert("", "end", iid=h.id, values=(
                h.id, h.nama, h.jenis, f"{h.usia} th", h.kelamin,
                h.kesehatan, h.status))

        semua = self.adopsi.daftar_hewan()
        total = len(semua)
        tersedia = hitung_status(semua, "Tersedia") if total < 800 else hitung_multi_status(semua, "Tersedia")
        aktif = hitung_multi_status(semua, "Tersedia", "Diproses")
        self.label_info.config(
            text=f"Menampilkan {len(hasil)} dari {total} hewan | "
                 f"Tersedia: {tersedia} | Aktif: {aktif}"
        )

    def reset_filter(self):
        """Mengembalikan seluruh filter dan urutan tampilan ke pengaturan awal."""
        self.var_jenis.set("Semua")
        self.var_status.set("Semua")
        self.var_urut.set("ID")
        self.var_menurun.set(False)
        if self.var_cari.get():
            self.var_cari.set("")
        else:
            self.muat_tabel()

    def hewan_terpilih(self):
        """Mengambil objek Hewan yang sedang dipilih pada tabel atau menampilkan peringatan."""
        pilihan = self.tabel.selection()
        if not pilihan:
            messagebox.showwarning("Pilih data",
                                   "Pilih dulu satu hewan di tabel.")
            return None
        return self.adopsi.detail_hewan(pilihan[0])

    def tambah_hewan(self):
        """Membuka form dialog untuk menambahkan data hewan baru."""
        FormHewan(self, "Tambah Hewan", saat_simpan=self.simpan_baru)

    def simpan_baru(self, **data):
        """Menyimpan data hewan baru ke katalog lalu menyegarkan tampilan tabel."""
        self.adopsi.tambah_hewan(**data)
        self.muat_tabel()

    def ubah_hewan(self):
        """Membuka form dialog untuk mengubah data hewan yang sedang dipilih."""
        hewan = self.hewan_terpilih()
        if hewan is None:
            return
        dasar = self.katalog.cari_id(hewan.id)
        FormHewan(self, "Ubah Hewan", hewan=dasar,
                  saat_simpan=lambda **data: self.simpan_ubah(hewan.id, **data),
                  kunci_status=self.adopsi.terkunci(hewan.id))

    def simpan_ubah(self, id_hewan, **data):
        """Menyimpan perubahan data hewan ke katalog lalu menyegarkan tampilan tabel."""
        self.adopsi.ubah_hewan(id_hewan, **data)
        self.muat_tabel()

    def hapus_hewan(self):
        """Menghapus hewan terpilih setelah pengguna mengonfirmasi dialog."""
        hewan = self.hewan_terpilih()
        if hewan is None:
            return
        if messagebox.askyesno("Konfirmasi",
                               f"Yakin hapus {hewan.nama} ({hewan.id})?"):
            try:
                self.adopsi.hapus_hewan(hewan.id)
                self.muat_tabel()
            except (ValueError, OSError) as error:
                messagebox.showerror("Gagal menghapus", str(error))

    def lihat_detail(self):
        """Menampilkan detail lengkap data hewan terpilih melalui dialog informasi."""
        hewan = self.hewan_terpilih()
        if hewan is None:
            return
        teks = (f"ID            : {hewan.id}\n"
                f"Nama          : {hewan.nama}\n"
                f"Jenis         : {hewan.jenis}\n"
                f"Usia          : {hewan.usia} tahun\n"
                f"Jenis kelamin : {hewan.kelamin}\n"
                f"Kesehatan     : {hewan.kesehatan}\n"
                f"Deskripsi     : {hewan.deskripsi}\n"
                f"Status        : {hewan.status}")
        messagebox.showinfo(f"Detail {hewan.nama}", teks)


class FormAkun(tk.Toplevel):
    """Dialog registrasi akun pengguna dengan konfirmasi password."""

    def __init__(self, induk, akun):
        """Buat field registrasi dan tombol simpan."""
        super().__init__(induk)
        self.akun = akun
        self.title("PawCare - Registrasi Pengguna")
        self.transient(induk)
        self.grab_set()
        self.resizable(False, False)
        self.var = {}
        for i, (label, kunci) in enumerate((("Nama lengkap", "nama"), ("Username", "username"), ("Password", "password"), ("Ulangi password", "konfirmasi"))):
            ttk.Label(self, text=label).grid(row=i, column=0, padx=10, pady=6, sticky="w")
            self.var[kunci] = tk.StringVar()
            ttk.Entry(self, textvariable=self.var[kunci], width=30, show="*" if kunci in ("password", "konfirmasi") else "").grid(row=i, column=1, padx=10, pady=6)
        ttk.Label(self, text="Password minimal 8 karakter.").grid(row=4, column=0, columnspan=2, pady=4)
        ttk.Button(self, text="Daftar", command=self.simpan).grid(row=5, column=0, pady=10)
        ttk.Button(self, text="Batal", command=self.destroy).grid(row=5, column=1, pady=10)

    def simpan(self):
        """Simpan akun baru; role pengguna ditentukan oleh layanan."""
        d = {k: v.get() for k, v in self.var.items()}
        try:
            if d['password'] != d['konfirmasi']:
                raise ValueError('Konfirmasi password tidak cocok.')
            self.akun.registrasi(d['username'], d['nama'], d['password'])
        except (ValueError, OSError) as error:
            messagebox.showerror('Gagal daftar', str(error), parent=self)
            return
        messagebox.showinfo('Berhasil', 'Akun dibuat. Silakan login.', parent=self)
        self.destroy()


class FormAdopsi(tk.Toplevel):
    """Dialog pengajuan adopsi untuk pengguna yang sudah login."""

    def __init__(self, induk, hewan):
        """Tampilkan identitas pemohon dan hewan serta field pengajuan."""
        super().__init__(induk)
        self.induk, self.hewan = induk, hewan
        self.title('Ajukan Adopsi - ' + hewan.nama)
        self.transient(induk)
        self.grab_set()
        self.resizable(False, False)
        a = induk.akun.wajib('pengguna')
        ttk.Label(self, text=f'{hewan.id} - {hewan.nama} | Pemohon: {a.nama}', font=('TkDefaultFont', 11, 'bold')).grid(row=0, column=0, columnspan=2, padx=12, pady=12)
        self.kontak = tk.StringVar()
        ttk.Label(self, text='Kontak / No. HP').grid(row=1, column=0, sticky='w', padx=10, pady=5)
        ttk.Entry(self, textvariable=self.kontak, width=40).grid(row=1, column=1, padx=10, pady=5)
        self.teks = {}
        for i, (label, key) in enumerate((('Alamat', 'alamat'), ('Alasan adopsi', 'alasan')), 2):
            ttk.Label(self, text=label).grid(row=i, column=0, sticky='nw', padx=10, pady=5)
            self.teks[key] = tk.Text(self, width=40, height=4, wrap='word')
            self.teks[key].grid(row=i, column=1, padx=10, pady=5)
        ttk.Button(self, text='Kirim Pengajuan', command=self.simpan).grid(row=4, column=0, padx=10, pady=12)
        ttk.Button(self, text='Batal', command=self.destroy).grid(row=4, column=1, pady=12)

    def simpan(self):
        """Kirim pengajuan ke layanan dan segarkan katalog."""
        try:
            p = self.induk.adopsi.ajukan(self.hewan.id, self.kontak.get(), **{k: v.get('1.0', 'end-1c') for k, v in self.teks.items()})
        except (ValueError, OSError) as error:
            messagebox.showerror('Gagal mengajukan', str(error), parent=self)
            return
        self.induk.muat_tabel()
        messagebox.showinfo('Pengajuan terkirim', f'{p.id} berstatus Menunggu. Pantau di Riwayat Pengajuan.', parent=self)
        self.destroy()


class JendelaPengajuan(tk.Toplevel):
    """Tabel pengajuan untuk admin atau riwayat pribadi pengguna."""

    def __init__(self, induk):
        """Bangun tabel, filter status, detail, dan aksi admin."""
        super().__init__(induk)
        self.induk = induk
        self.admin = induk.akun.wajib().role == 'admin'
        self.title('Kelola Pengajuan' if self.admin else 'Riwayat Pengajuan')
        self.geometry('890x420')
        self.minsize(680, 330)
        self.transient(induk)
        self.grab_set()
        atas = ttk.Frame(self, padding=8)
        atas.pack(fill='x')
        ttk.Label(atas, text='Status:').pack(side='left')
        self.status = tk.StringVar(value='Semua')
        filter_status = ttk.Combobox(atas, textvariable=self.status, values=('Semua',) + STATUS_PENGAJUAN, state='readonly', width=14)
        filter_status.pack(side='left', padx=5)
        filter_status.bind('<<ComboboxSelected>>', lambda e: self.muat())
        ttk.Button(atas, text='Refresh', command=self.muat).pack(side='left')
        frame = ttk.Frame(self, padding=(8, 0))
        frame.pack(fill='both', expand=True)
        kolom = ('id', 'hewan', 'pemohon', 'tanggal', 'status')
        self.tabel = ttk.Treeview(frame, columns=kolom, show='headings', selectmode='browse')
        for k, j, w in zip(kolom, ('ID Pengajuan', 'Hewan', 'Pemohon', 'Tanggal', 'Status'), (110, 160, 180, 160, 100)):
            self.tabel.heading(k, text=j)
            self.tabel.column(k, width=w)
        scroll = ttk.Scrollbar(frame, command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=scroll.set)
        self.tabel.pack(side='left', expand=True, fill='both')
        scroll.pack(side='right', fill='y')
        self.tabel.bind('<Double-1>', lambda e: self.detail())
        bawah = ttk.Frame(self, padding=8)
        bawah.pack(fill='x')
        ttk.Button(bawah, text='Detail', command=self.detail).pack(side='left', padx=3)
        if self.admin:
            for label, status in (('Setujui', 'Disetujui'), ('Tolak', 'Ditolak'), ('Selesaikan Adopsi', 'Selesai')):
                ttk.Button(bawah, text=label, command=lambda s=status: self.proses(s)).pack(side='left', padx=3)
        ttk.Button(bawah, text='Tutup', command=self.destroy).pack(side='right')
        self.muat()

    def muat(self):
        """Muat daftar yang sudah dibatasi berdasarkan role dan filter."""
        self.data = self.induk.adopsi.daftar_pengajuan(self.status.get())
        for item in self.tabel.get_children():
            self.tabel.delete(item)
        for p in self.data:
            self.tabel.insert('', 'end', iid=p.id, values=(p.id, f'{p.id_hewan} - {p.nama_hewan}', p.nama_pemohon, p.tanggal.replace('T', ' '), p.status))

    def terpilih(self):
        """Ambil pengajuan dari baris pilihan yang boleh dilihat sesi aktif."""
        pilihan = self.tabel.selection()
        if not pilihan:
            messagebox.showwarning('Pilih data', 'Pilih satu pengajuan.', parent=self)
            return None
        return next((p for p in self.data if p.id == pilihan[0]), None)

    def detail(self):
        """Tampilkan informasi pengajuan beserta catatan admin."""
        p = self.terpilih()
        if p:
            messagebox.showinfo('Detail ' + p.id, f'Hewan: {p.id_hewan} - {p.nama_hewan}\nPemohon: {p.nama_pemohon} ({p.username})\nKontak: {p.kontak}\nAlamat: {p.alamat}\nAlasan: {p.alasan}\nTanggal: {p.tanggal}\nStatus: {p.status}\nCatatan admin: {p.catatan or "-"}\nDiperbarui: {p.diperbarui or "-"}', parent=self)

    def proses(self, status):
        """Konfirmasi keputusan admin, simpan, dan segarkan kedua tabel."""
        p = self.terpilih()
        if not p:
            return
        if status == 'Ditolak':
            catatan = simpledialog.askstring('Alasan penolakan', 'Masukkan alasan penolakan:', parent=self)
            if catatan is None:
                return
        else:
            if not messagebox.askyesno('Konfirmasi', f'Ubah {p.id} menjadi {status}?', parent=self):
                return
            catatan = ''
        try:
            self.induk.adopsi.proses(p.id, status, catatan)
        except (ValueError, OSError) as error:
            messagebox.showerror('Gagal memproses', str(error), parent=self)
            return
        self.muat()
        self.induk.muat_tabel()
