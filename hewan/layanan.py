"""Logika bisnis PawCare: validasi, searching, sorting Merge Sort, rekursi, *args, dan class Katalog."""
from .model import (Hewan, JENIS_HEWAN, KELAMIN_HEWAN, STATUS_HEWAN,
                    USIA_MIN, USIA_MAX, PEMISAH)
from .penyimpanan import NAMA_FILE, muat_semua, simpan_semua


def nomor_id(id_hewan):
    """Mengambil nilai angka dari format ID seperti 'A003' menjadi 3, atau None jika tidak valid."""
    teks = str(id_hewan).strip().upper()
    if len(teks) < 2 or teks[0] != "A" or not teks[1:].isdigit():
        return None
    return int(teks[1:])


# Dictionary lambda sebagai pemetaan kunci pengurutan dinamis
KUNCI_URUT = {
    "ID": lambda h: nomor_id(h.id) or 0,
    "Nama": lambda h: h.nama.lower(),
    "Usia": lambda h: h.usia,
}


def buat_data_dummy():
    """Menghasilkan daftar data awal saat file penyimpanan belum tersedia."""
    return [
        Hewan("A001", "Mochi", "Kucing", 2, "Betina", "Sehat",
              "Kucing manis, jinak, suka bermain bola", "Tersedia"),
        Hewan("A002", "Bruno", "Anjing", 3, "Jantan", "Sehat",
              "Anjing aktif, sudah terlatih duduk dan salam", "Tersedia"),
        Hewan("A003", "Luna", "Kucing", 1, "Betina", "Butuh vaksin",
              "Anak kucing pemalu, cocok untuk rumah tenang", "Tersedia"),
        Hewan("A004", "Snowy", "Kelinci", 1, "Jantan", "Sehat",
              "Kelinci putih, suka makan wortel", "Diproses"),
        Hewan("A005", "Rocky", "Anjing", 5, "Jantan", "Luka ringan di kaki",
              "Anjing setia, butuh perawatan luka ringan", "Tersedia"),
        Hewan("A006", "Oyen", "Kucing", 4, "Jantan", "Sehat",
              "Kucing oranye yang ramah", "Teradopsi"),
    ]


# ================= VALIDASI =================
def bersihkan_teks(teks):
    """Menghapus spasi berlebih dan mengganti karakter pemisah agar format file aman."""
    return " ".join(str(teks).splitlines()).strip().replace(PEMISAH, "/")


def validasi(nama, jenis, usia, kelamin, kesehatan, deskripsi,
             status="Tersedia"):
    """Memvalidasi seluruh field input hewan dan mengembalikan dictionary bersih."""
    nama = bersihkan_teks(nama)
    kesehatan = bersihkan_teks(kesehatan)
    deskripsi = bersihkan_teks(deskripsi)

    if not nama:
        raise ValueError("Nama tidak boleh kosong.")
    if not any(huruf.isalpha() for huruf in nama):
        raise ValueError("Nama harus mengandung setidaknya satu huruf.") 
    if not kesehatan:
        raise ValueError("Kondisi kesehatan tidak boleh kosong.")
    if not any(huruf.isalpha() for huruf in kesehatan):
        raise ValueError("Kondisi Kesahatan harus mengandung setidaknya satu huruf.") 
    if not deskripsi:
        raise ValueError("Deskripsi tidak boleh kosong.")
    if jenis not in JENIS_HEWAN:
        raise ValueError("Jenis hewan tidak valid.")
    if kelamin not in KELAMIN_HEWAN:
        raise ValueError("Jenis kelamin tidak valid.")
    if status not in STATUS_HEWAN:
        raise ValueError("Status tidak valid.")
    try:
        usia = int(usia)
    except (TypeError, ValueError):
        raise ValueError("Usia harus berupa angka.")
    if not USIA_MIN <= usia <= USIA_MAX:
        raise ValueError(f"Usia harus antara {USIA_MIN} - {USIA_MAX} tahun.")

    return {"nama": nama, "jenis": jenis, "usia": usia, "kelamin": kelamin,
            "kesehatan": kesehatan, "deskripsi": deskripsi, "status": status}


# ================= SEARCHING =================
def linear_search_nama(daftar, kata):
    """Melakukan Linear Search untuk mencari hewan yang namanya memuat kata kunci."""
    kata_kecil = kata.strip().lower()
    hasil = []
    for hewan in daftar:
        if kata_kecil in hewan.nama.lower():
            hasil.append(hewan)
    return hasil


def binary_search_id(daftar, id_cari):
    """Melakukan Binary Search berdasarkan ID pada list yang sudah terurut menurut ID."""
    target = nomor_id(id_cari)
    if target is None:
        return -1

    awal, akhir = 0, len(daftar) - 1
    while awal <= akhir:
        tengah = (awal + akhir) // 2
        nilai = nomor_id(daftar[tengah].id)
        if nilai is None:
            return -1
        if nilai == target:
            return tengah
        if nilai < target:
            awal = tengah + 1
        else:
            akhir = tengah - 1
    return -1


# ================= SORTING =================
def merge_sort(daftar, kunci, menurun=False):
    """Mengurutkan daftar dengan Merge Sort O(n log n) dan key caching tanpa mengubah list asli."""
    if len(daftar) <= 1:
        return list(daftar)

    # Prekomputasi kunci satu kali per elemen agar lambda tidak dipanggil berulang
    pasangan = [(kunci(item), item) for item in daftar]
    terurut = _pecah_dan_gabung(pasangan, menurun)
    return [item for _, item in terurut]


def _pecah_dan_gabung(pasangan, menurun):
    """Memecah list menjadi dua bagian secara rekursif lalu menggabungkannya terurut."""
    if len(pasangan) <= 1:
        return pasangan
    tengah = len(pasangan) // 2
    kiri = _pecah_dan_gabung(pasangan[:tengah], menurun)
    kanan = _pecah_dan_gabung(pasangan[tengah:], menurun)
    return _gabung(kiri, kanan, menurun)


def _gabung(kiri, kanan, menurun):
    """Menggabungkan dua sub-list terurut secara stabil sesuai arah pengurutan."""
    hasil = []
    i = j = 0
    while i < len(kiri) and j < len(kanan):
        if menurun:
            ambil_kiri = kiri[i][0] >= kanan[j][0]
        else:
            ambil_kiri = kiri[i][0] <= kanan[j][0]
        if ambil_kiri:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


# ================= REKURSI & AGREGAT (*args) =================
def hitung_status(daftar, status, indeks=0):
    """Menghitung jumlah hewan dengan status tertentu secara rekursif."""
    if indeks >= len(daftar):
        return 0
    cocok = 1 if daftar[indeks].status == status else 0
    return cocok + hitung_status(daftar, status, indeks + 1)


def hitung_multi_status(daftar, *status_dicari):
    """Menghitung agregat jumlah hewan untuk satu atau banyak status menggunakan *args."""
    if not status_dicari:
        return len(daftar)
    target = set(status_dicari)
    return sum(1 for hewan in daftar if hewan.status in target)


# ================= KATALOG =================
class Katalog:
    """Mengelola koleksi data hewan, sinkronisasi file, filter, pencarian, dan pengurutan."""

    def __init__(self, nama_file=NAMA_FILE):
        """Memuat data dari file atau membuat data dummy jika file belum ada."""
        self.nama_file = nama_file
        data = muat_semua(nama_file)
        if data is None:
            data = buat_data_dummy()
            simpan_semua(data, nama_file)
        # Selalu urutkan menurut ID saat dimuat agar binary_search_id tetap akurat
        self.data = merge_sort(data, KUNCI_URUT["ID"])

    def simpan(self):
        """Menyimpan kondisi data terbaru ke file teks."""
        simpan_semua(self.data, self.nama_file)

    def id_baru(self):
        """Menghasilkan ID unik berikutnya secara berurutan dengan format A001."""
        terbesar = 0
        for hewan in self.data:
            angka = nomor_id(hewan.id)
            if angka is not None:
                terbesar = max(terbesar, angka)
        return f"A{terbesar + 1:03d}"

    def cari_id(self, id_hewan):
        """Mencari satu objek Hewan berdasarkan ID memakai binary_search_id."""
        indeks = binary_search_id(self.data, id_hewan)
        return self.data[indeks] if indeks != -1 else None

    def tambah(self, **data):
        """Memvalidasi keyword argument **data, menambah hewan baru, lalu menyimpan ke file."""
        bersih = validasi(**data)
        hewan = Hewan(self.id_baru(), **bersih)
        hasil = self.data + [hewan]
        simpan_semua(hasil, self.nama_file)
        self.data = hasil
        return hewan

    def ubah(self, id_hewan, **data):
        """Memperbarui atribut hewan berdasarkan ID menggunakan **data lalu menyimpan ke file."""
        hewan = self.cari_id(id_hewan)
        if hewan is None:
            raise ValueError("Hewan tidak ditemukan.")
        bersih = validasi(**data)
        baru = Hewan(hewan.id, **bersih)
        hasil = [baru if h is hewan else h for h in self.data]
        simpan_semua(hasil, self.nama_file)
        self.data = hasil

    def hapus(self, id_hewan):
        """Menghapus hewan berdasarkan ID lalu menyimpan perubahan ke file."""
        hewan = self.cari_id(id_hewan)
        if hewan is None:
            raise ValueError("Hewan tidak ditemukan.")
        hasil = [h for h in self.data if h is not hewan]
        simpan_semua(hasil, self.nama_file)
        self.data = hasil

    def daftar_tampil(self, kata="", jenis="Semua", status="Semua",
                      urut="ID", menurun=False):
        """Memfilter berdasarkan pencarian Nama/ID, jenis, dan status, lalu mengurutkannya."""
        hasil = self.data
        if kata:
            if nomor_id(kata) is not None:
                hewan = self.cari_id(kata)
                hasil = [hewan] if hewan is not None else []
            else:
                hasil = linear_search_nama(hasil, kata)
        if jenis != "Semua":
            hasil = [h for h in hasil if h.jenis == jenis]
        if status != "Semua":
            hasil = [h for h in hasil if h.status == status]
        return merge_sort(hasil, KUNCI_URUT[urut], menurun)