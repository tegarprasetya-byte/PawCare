"""Layanan pengajuan adopsi dan pengelolaan hewan berbasis hak akses."""
from copy import copy  # Salinan objek untuk menampilkan status turunan.
from datetime import datetime  # Waktu pengajuan dan perubahan status.
from dataclasses import dataclass, asdict, replace  # Model dan pembaruan pengajuan.
from .berkas import baca_data, simpan_data


KOLOM_PENGAJUAN = (
    "id",
    "id_hewan",
    "nama_hewan",
    "username",
    "nama_pemohon",
    "kontak",
    "alamat",
    "alasan",
    "tanggal",
    "status",
    "catatan",
    "diperbarui"
)

STATUS_PENGAJUAN = ('Menunggu', 'Disetujui', 'Ditolak', 'Selesai')
AKTIF = ('Menunggu', 'Disetujui')


@dataclass(frozen=True)
class Pengajuan:
    """Satu pengajuan milik pengguna untuk satu hewan."""
    id: str
    id_hewan: str
    nama_hewan: str
    username: str
    nama_pemohon: str
    kontak: str
    alamat: str
    alasan: str
    tanggal: str
    status: str = 'Menunggu'
    catatan: str = ''
    diperbarui: str = ''


class LayananAdopsi:
    """Menegakkan akses admin/pengguna dan aturan transisi status."""

    def __init__(self, akun, katalog, nama_file):
        """Muat pengajuan; tolak data rusak atau referensi yang tidak valid."""
        self.akun, self.katalog, self.nama_file = akun, katalog, nama_file
        self.data = []
        ids, terkunci = set(), set()
        for baris in baca_data(nama_file, KOLOM_PENGAJUAN):
            try:
                p = Pengajuan(**baris)
                valid = (all(isinstance(v, str) for v in asdict(p).values())
                         and p.id.startswith('P') and p.id[1:].isdigit()
                         and p.id not in ids and p.status in STATUS_PENGAJUAN
                         and self.katalog.cari_id(p.id_hewan) is not None
                         and any(a['username'] == p.username and a['role'] == 'pengguna' for a in akun.data)
                         and (p.status == 'Ditolak' or p.id_hewan not in terkunci))
            except (TypeError, ValueError):
                valid = False
            if not valid:
                raise ValueError('Data pengajuan rusak atau referensi tidak valid.')
            ids.add(p.id)
            if p.status != 'Ditolak':
                if self.katalog.cari_id(p.id_hewan).status != 'Tersedia':
                    raise ValueError('Status dasar hewan tidak cocok dengan pengajuan.')
                terkunci.add(p.id_hewan)
            self.data.append(p)

    def _simpan(self, hasil):
        """Simpan terlebih dahulu, baru ganti data di memori."""
        simpan_data(self.nama_file, [asdict(p) for p in hasil], KOLOM_PENGAJUAN)
        self.data = hasil

    @staticmethod
    def _waktu():
        """Buat timestamp lokal dalam format ISO."""
        return datetime.now().isoformat(timespec='seconds')

    def terkunci(self, id_hewan):
        """Status hewan dikendalikan pengajuan aktif atau selesai."""
        return any(p.id_hewan == id_hewan and p.status != 'Ditolak' for p in self.data)

    def status_hewan(self, hewan):
        """Turunkan status efektif dari pengajuan agar tidak perlu menulis dua file."""
        for p in self.data:
            if p.id_hewan == hewan.id:
                if p.status == 'Selesai':
                    return 'Teradopsi'
                if p.status in AKTIF:
                    return 'Diproses'
        return hewan.status

    def daftar_hewan(self, status='Semua', **filter_data):
        """Tampilkan katalog dengan algoritma lama dan status adopsi efektif."""
        self.akun.wajib()
        hasil = []
        for h in self.katalog.daftar_tampil(**filter_data):
            tampilan = copy(h)
            tampilan.status = self.status_hewan(h)
            if status == 'Semua' or tampilan.status == status:
                hasil.append(tampilan)
        return hasil

    def detail_hewan(self, id_hewan):
        """Ambil detail hewan dengan status efektif, setelah login."""
        self.akun.wajib()
        h = self.katalog.cari_id(id_hewan)
        if h is None:
            raise ValueError('Hewan tidak ditemukan.')
        hasil = copy(h)
        hasil.status = self.status_hewan(h)
        return hasil

    def tambah_hewan(self, **data):
        """Hanya admin dapat menambahkan hewan."""
        self.akun.wajib('admin')
        return self.katalog.tambah(**data)

    def ubah_hewan(self, id_hewan, **data):
        """Admin boleh mengubah atribut; status terkunci dikelola oleh pengajuan."""
        self.akun.wajib('admin')
        h = self.katalog.cari_id(id_hewan)
        if h is None:
            raise ValueError('Hewan tidak ditemukan.')
        if self.terkunci(h.id) and data.get('status', h.status) != h.status:
            raise ValueError('Status hewan ini dikelola melalui menu pengajuan.')
        self.katalog.ubah(h.id, **data)

    def hapus_hewan(self, id_hewan):
        """Cegah penghapusan hewan yang memiliki riwayat agar referensi tetap utuh."""
        self.akun.wajib('admin')
        h = self.katalog.cari_id(id_hewan)
        if h is None:
            raise ValueError('Hewan tidak ditemukan.')
        if any(p.id_hewan == h.id for p in self.data):
            raise ValueError('Hewan memiliki riwayat pengajuan dan tidak dapat dihapus.')
        self.katalog.hapus(h.id)

    def ajukan(self, id_hewan, kontak, alamat, alasan):
        """Pengguna mengajukan adopsi hewan tersedia; satu pengajuan aktif per hewan."""
        a = self.akun.wajib('pengguna')
        h = self.katalog.cari_id(id_hewan)
        if h is None or self.status_hewan(h) != 'Tersedia':
            raise ValueError('Hewan tidak tersedia untuk adopsi.')
        kontak, alamat, alasan = (x.strip() for x in (kontak, alamat, alasan))
        if not kontak or not alamat or not alasan:
            raise ValueError('Kontak, alamat, dan alasan wajib diisi.')
        if len(kontak) > 100 or len(alamat) > 500 or len(alasan) > 1000:
            raise ValueError('Input terlalu panjang (kontak 100, alamat 500, alasan 1000 karakter).')
        nomor = max((int(p.id[1:]) for p in self.data), default=0) + 1
        p = Pengajuan(f'P{nomor:03d}', h.id, h.nama, a.username, a.nama,
                      kontak, alamat, alasan, self._waktu())
        self._simpan(self.data + [p])
        return p

    def daftar_pengajuan(self, status='Semua'):
        """Admin melihat semua; pengguna hanya melihat pengajuan miliknya."""
        a = self.akun.wajib()
        return [p for p in self.data if (a.role == 'admin' or p.username == a.username)
                and (status == 'Semua' or p.status == status)]

    def proses(self, id_pengajuan, status, catatan=''):
        """Admin menyetujui/menolak, lalu menandai serah terima selesai."""
        self.akun.wajib('admin')
        p = next((p for p in self.data if p.id == id_pengajuan), None)
        if p is None:
            raise ValueError('Pengajuan tidak ditemukan.')
        transisi = {'Menunggu': ('Disetujui', 'Ditolak'), 'Disetujui': ('Selesai', 'Ditolak')}
        if status not in transisi.get(p.status, ()):
            raise ValueError('Perubahan status tidak diizinkan.')
        catatan = catatan.strip()
        if status == 'Ditolak' and not catatan:
            raise ValueError('Alasan penolakan wajib diisi.')
        if len(catatan) > 1000:
            raise ValueError('Catatan maksimal 1000 karakter.')
        catatan = catatan or p.catatan
        baru = replace(p, status=status, catatan=catatan, diperbarui=self._waktu())
        self._simpan([baru if item.id == p.id else item for item in self.data])
        return baru
