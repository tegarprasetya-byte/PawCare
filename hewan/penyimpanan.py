"""Modul file handling untuk menyimpan dan memuat data hewan dari file teks."""
import os

from .model import Hewan
from .berkas import tulis_aman

# Lokasi default file penyimpanan di direktori utama project
NAMA_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data_hewan.txt",
)


def simpan_semua(daftar, nama_file=NAMA_FILE):
    """Menulis seluruh daftar objek Hewan ke file teks menggunakan mode 'w'."""
    tulis_aman(nama_file, "".join(hewan.ke_baris() + "\n" for hewan in daftar))


def muat_semua(nama_file=NAMA_FILE):
    """Membaca data hewan dari file teks menggunakan mode 'r' dengan penanganan error."""
    daftar = []
    ids = set()
    try:
        with open(nama_file, "r") as file:
            for baris in file:
                if not baris.strip():
                    continue
                try:
                    hewan = Hewan.dari_baris(baris)
                    angka = int(hewan.id[1:])
                    if angka in ids:
                        raise ValueError("ID duplikat")
                    ids.add(angka)
                    daftar.append(hewan)
                except ValueError:
                    print("[PERINGATAN] Baris korup dilewati:", baris.strip())
    except FileNotFoundError:
        return None
    except (UnicodeDecodeError, OSError) as error:
        print("[PERINGATAN] Gagal membaca file data:", error)
        raise ValueError("File hewan gagal dibaca; data tidak ditimpa.") from error
    return daftar