"""Model data dan konstanta utama aplikasi PawCare."""

JENIS_HEWAN = ("Kucing", "Anjing", "Kelinci", "Lainnya")
KELAMIN_HEWAN = ("Jantan", "Betina")
STATUS_HEWAN = ("Tersedia", "Diproses", "Teradopsi")
USIA_MIN = 0
USIA_MAX = 30
PEMISAH = "|"  # Karakter pemisah antar kolom pada file teks


class Hewan:
    """Merepresentasikan satu entitas data hewan yang dikelola di katalog."""

    def __init__(self, id_hewan, nama, jenis, usia, kelamin,
                 kesehatan, deskripsi, status="Tersedia"):
        """Inisialisasi atribut objek Hewan."""
        self.id = id_hewan
        self.nama = nama
        self.jenis = jenis
        self.usia = int(usia)
        self.kelamin = kelamin
        self.kesehatan = kesehatan
        self.deskripsi = deskripsi
        self.status = status

    def ke_baris(self):
        """Mengubah objek Hewan menjadi satu baris teks berpemisah pipa."""
        kolom = [self.id, self.nama, self.jenis, self.usia, self.kelamin,
                 self.kesehatan, self.deskripsi, self.status]
        return PEMISAH.join(str(k) for k in kolom)

    @staticmethod
    def dari_baris(baris):
        """Mengubah satu baris teks dari file menjadi objek Hewan yang tervalidasi."""
        kolom = baris.strip().split(PEMISAH)
        if len(kolom) != 8:
            raise ValueError("Format jumlah kolom tidak valid.")

        id_hewan, nama, jenis, usia_teks, kelamin, kesehatan, deskripsi, status = kolom
        id_bersih = id_hewan.strip().upper()
        if len(id_bersih) < 2 or id_bersih[0] != "A" or not id_bersih[1:].isdigit():
            raise ValueError("Format ID hewan tidak valid.")
        if not nama.strip() or not kesehatan.strip() or not deskripsi.strip():
            raise ValueError("Kolom teks wajib tidak boleh kosong.")
        if not any((huruf.isalpha() for huruf in nama)):
            raise ValueError("Nama harus mengandung setidaknya satu huruf.")
        if not any((huruf.isalpha() for huruf in kesehatan)):
            raise ValueError("Kondisi kesehatan harus mengandung setidaknya satu huruf.")
        if jenis not in JENIS_HEWAN or kelamin not in KELAMIN_HEWAN or status not in STATUS_HEWAN:
            raise ValueError("Nilai kategori pada file tidak valid.")

        usia = int(usia_teks)
        if not USIA_MIN <= usia <= USIA_MAX:
            raise ValueError("Usia pada file di luar batas yang diizinkan.")

        return Hewan(
            id_bersih, nama.strip(), jenis, usia, kelamin,
            kesehatan.strip(), deskripsi.strip(), status
        )