"""Pengujian autentikasi, hak akses, pengajuan dan persistensi tanpa GUI."""
import tempfile  # Direktori terisolasi agar data pengguna tidak berubah.
import unittest  # Framework unit testing bawaan.
from pathlib import Path  # Lokasi file pengujian.
from unittest.mock import patch  # Simulasi kegagalan penyimpanan.
from hewan.akun import LayananAkun
from hewan.adopsi import LayananAdopsi
from hewan.layanan import Katalog


class TestAdopsi(unittest.TestCase):
    """Verifikasi perilaku akun dan alur pengajuan pada data sementara."""

    @classmethod
    def setUpClass(cls):
        """Siapkan satu salinan akun hashed untuk semua test agar tidak berulang."""
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'akun.txt'
            akun = LayananAkun(file)
            akun.setup_admin('admin', 'Admin Demo', 'admin-demo-123')
            akun.registrasi('budi', 'Budi', 'budi-demo-123')
            akun.registrasi('siti', 'Siti', 'siti-demo-123')
            with open(file, 'r') as f:
                cls.isi_akun = f.read()

    def setUp(self):
        """Buat data katalog dan pengajuan independen untuk tiap test."""
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name)
        with open(self.path / 'akun.txt', 'w') as f:
            f.write(self.isi_akun)
        self.akun = LayananAkun(self.path / 'akun.txt')
        self.katalog = Katalog(self.path / 'hewan.txt')
        self.adopsi = LayananAdopsi(self.akun, self.katalog, self.path / 'pengajuan.txt')

    def login(self, username):
        """Masuk menggunakan akun demo test."""
        return self.akun.login(username, username + '-demo-123')

    def ajukan(self):
        """Buat pengajuan valid sebagai Budi."""
        self.login('budi')
        return self.adopsi.ajukan('A003', '08123', 'Lampung', 'Ingin merawat Luna')

    def test_setup_admin_dan_hash(self):
        """Setup admin hanya sekali dan password tidak tersimpan sebagai plaintext."""
        akun = LayananAkun(self.path / 'baru.txt')
        self.assertTrue(akun.perlu_admin)
        akun.setup_admin('admin', 'Admin', 'rahasia123')
        self.assertFalse(akun.perlu_admin)
        with open(akun.nama_file, 'r') as f:
            self.assertNotIn('rahasia123', f.read())
        with self.assertRaises(ValueError):
            akun.setup_admin('lain', 'Lain', 'rahasia456')

    def test_registrasi_dan_duplikat(self):
        """Registrasi hanya role pengguna, username duplikat dan password pendek ditolak."""
        self.akun.registrasi('baru', 'Pengguna Baru', 'password123')
        self.assertEqual(self.akun.login('baru', 'password123').role, 'pengguna')
        with self.assertRaises(ValueError):
            self.akun.registrasi('BUDI', 'Duplikat', 'password123')
        with self.assertRaises(ValueError):
            self.akun.registrasi('baru2', 'Pendek', 'abc')

    def test_login_logout(self):
        """Password benar memberi role dan logout menghapus sesi."""
        self.assertEqual(self.login('admin').role, 'admin')
        with self.assertRaises(ValueError):
            self.akun.login('admin', 'salah')
        self.assertIsNone(self.akun.aktif)
        self.login('budi')
        self.akun.logout()
        with self.assertRaises(ValueError):
            self.adopsi.daftar_hewan()

    def test_hak_akses(self):
        """Pengguna tidak boleh CRUD hewan; admin tidak boleh mengajukan."""
        self.login('budi')
        for aksi in (lambda: self.adopsi.tambah_hewan(), lambda: self.adopsi.ubah_hewan('A003'), lambda: self.adopsi.hapus_hewan('A003'), lambda: self.adopsi.proses('P001', 'Disetujui')):
            with self.assertRaises(ValueError):
                aksi()
        self.login('admin')
        with self.assertRaises(ValueError):
            self.adopsi.ajukan('A003', '08123', 'Alamat', 'Alasan')
        self.adopsi.tambah_hewan(nama='Milo', jenis='Kucing', usia=2, kelamin='Jantan', kesehatan='Sehat', deskripsi='Aktif')
        self.assertIsNotNone(self.katalog.cari_id('A007'))
        self.adopsi.ubah_hewan('A007', nama='Milo Baru', jenis='Kucing', usia=2, kelamin='Jantan', kesehatan='Sehat', deskripsi='Aktif')
        self.assertEqual(self.katalog.cari_id('A007').nama, 'Milo Baru')
        self.adopsi.hapus_hewan('A007')
        self.assertIsNone(self.katalog.cari_id('A007'))

    def test_pengajuan_dan_status(self):
        """Pengajuan mengubah status tampilan ke Diproses dan mencegah duplikat."""
        p = self.ajukan()
        self.assertEqual(p.status, 'Menunggu')
        self.assertEqual(self.adopsi.detail_hewan('A003').status, 'Diproses')
        self.assertEqual([h.id for h in self.adopsi.daftar_hewan(kata='Luna', status='Diproses')], ['A003'])
        self.assertEqual(self.adopsi.daftar_hewan(kata='A003', status='Tersedia'), [])
        with self.assertRaises(ValueError):
            self.adopsi.ajukan('A003', '081', 'Alamat', 'Duplikat')
        self.login('siti')
        with self.assertRaises(ValueError):
            self.adopsi.ajukan('A003', '081', 'Alamat', 'Sudah dipesan')

    def test_validasi_pengajuan(self):
        """Input kosong serta hewan tidak tersedia harus ditolak."""
        self.login('budi')
        with self.assertRaises(ValueError):
            self.adopsi.ajukan('A003', '', 'Alamat', 'Alasan')
        with self.assertRaises(ValueError):
            self.adopsi.ajukan('A006', '081', 'Alamat', 'Alasan')

    def test_riwayat_pribadi(self):
        """Pengguna hanya melihat riwayat sendiri, admin melihat semua."""
        self.ajukan()
        self.login('siti')
        self.assertEqual(self.adopsi.daftar_pengajuan(), [])
        self.adopsi.ajukan('A002', '081', 'Alamat', 'Alasan')
        self.assertEqual(len(self.adopsi.daftar_pengajuan()), 1)
        self.login('admin')
        self.assertEqual(len(self.adopsi.daftar_pengajuan()), 2)

    def test_setujui_selesai_dan_muat_ulang(self):
        """Persetujuan dan serah terima mengubah status, tetap ada setelah restart."""
        p = self.ajukan()
        self.login('admin')
        self.adopsi.proses(p.id, 'Disetujui')
        self.assertEqual(self.adopsi.detail_hewan('A003').status, 'Diproses')
        self.adopsi.proses(p.id, 'Selesai')
        self.assertEqual(self.adopsi.detail_hewan('A003').status, 'Teradopsi')
        baru = LayananAdopsi(self.akun, Katalog(self.path / 'hewan.txt'), self.path / 'pengajuan.txt')
        self.assertEqual(baru.detail_hewan('A003').status, 'Teradopsi')
        self.login('budi')
        self.assertEqual(baru.daftar_pengajuan()[0].status, 'Selesai')

    def test_tolak_dan_ajukan_ulang(self):
        """Penolakan memerlukan alasan dan membuka kembali hewan."""
        p = self.ajukan()
        self.login('admin')
        with self.assertRaises(ValueError):
            self.adopsi.proses(p.id, 'Ditolak')
        self.adopsi.proses(p.id, 'Ditolak', 'Syarat belum lengkap')
        self.assertEqual(self.adopsi.detail_hewan('A003').status, 'Tersedia')
        self.login('siti')
        baru = self.adopsi.ajukan('A003', '081', 'Alamat', 'Alasan')
        self.assertNotEqual(p.id, baru.id)
        self.login('admin')
        self.assertEqual(len(LayananAdopsi(self.akun, self.katalog, self.path / 'pengajuan.txt').data), 2)

    def test_transisi_dan_referensi(self):
        """Tidak boleh melompati persetujuan, menghapus hewan bersejarah, atau ubah status manual."""
        p = self.ajukan()
        self.login('admin')
        with self.assertRaises(ValueError):
            self.adopsi.proses(p.id, 'Selesai')
        with self.assertRaises(ValueError):
            self.adopsi.hapus_hewan('A003')
        with self.assertRaises(ValueError):
            self.adopsi.ubah_hewan('A003', status='Teradopsi')

    def test_gagal_simpan(self):
        """Jika tulis gagal, data pengajuan dan status hewan tidak berubah."""
        self.login('budi')
        with patch('hewan.adopsi.simpan_data', side_effect=OSError('Gagal tulis')):
            with self.assertRaises(OSError):
                self.adopsi.ajukan('A003', '081', 'Alamat', 'Alasan')
        self.assertEqual(self.adopsi.daftar_pengajuan(), [])
        self.assertEqual(self.adopsi.detail_hewan('A003').status, 'Tersedia')

    def test_file_rusak(self):
        """Data teks rusak tidak diabaikan atau ditimpa."""

        file = self.path / "rusak.txt"

        with open(file, "w") as f:
            f.write("BARIS_RUSAK")

        with self.assertRaises(ValueError):
            LayananAkun(file)

        with self.assertRaises(ValueError):
            LayananAdopsi(
                self.akun,
                self.katalog,
                file
            )

        with open(file, "r") as f:
            self.assertEqual(
                f.read(),
                "BARIS_RUSAK"
            )


if __name__ == '__main__':
    unittest.main()
