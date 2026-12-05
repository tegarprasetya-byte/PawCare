"""Pengujian katalog, validasi, searching, sorting dan file handling."""

import os  # Mengelola lokasi file.
import tempfile  # Membuat direktori sementara.
import unittest  # Framework unit testing bawaan Python.

from hewan.model import Hewan
from hewan.layanan import (
    Katalog,
    KUNCI_URUT,
    binary_search_id,
    hitung_multi_status,
    hitung_status,
    merge_sort
)


class TestKatalog(unittest.TestCase):
    """Kumpulan pengujian otomatis pada katalog dan layanan data."""

    def setUp(self):
        """Menyiapkan folder sementara dan katalog baru."""

        self.folder = tempfile.TemporaryDirectory()

        self.file = os.path.join(
            self.folder.name,
            "tes.txt"
        )

        self.katalog = Katalog(self.file)

    def tearDown(self):
        """Membersihkan folder sementara setelah pengujian."""

        self.folder.cleanup()

    def data_valid(self, **tambahan):
        """Membuat data hewan valid dengan atribut tambahan."""

        data = dict(
            nama="Milo",
            jenis="Kucing",
            usia=2,
            kelamin="Jantan",
            kesehatan="Sehat",
            deskripsi="Aktif"
        )

        data.update(tambahan)

        return data

    def test_dummy_terisi(self):
        """Memastikan terdapat enam data dummy awal."""

        self.assertEqual(
            len(self.katalog.data),
            6
        )

    def test_tambah_id_unik(self):
        """Memastikan penambahan data menghasilkan ID berikutnya."""

        hewan = self.katalog.tambah(
            **self.data_valid()
        )

        self.assertEqual(hewan.id, "A007")

        self.assertEqual(
            len(self.katalog.data),
            7
        )

    def test_usia_tidak_valid(self):
        """Memastikan usia tidak valid menghasilkan ValueError."""

        with self.assertRaises(ValueError):
            self.katalog.tambah(
                **self.data_valid(usia=99)
            )

        with self.assertRaises(ValueError):
            self.katalog.tambah(
                **self.data_valid(usia="abc")
            )

    def test_nama_kosong(self):
        """Memastikan input nama kosong ditolak."""

        with self.assertRaises(ValueError):
            self.katalog.tambah(
                **self.data_valid(nama="   ")
            )

    def test_nama_tanpa_huruf(self):
        """Memastikan nama tanpa huruf ditolak."""

        with self.assertRaises(ValueError):
            self.katalog.tambah(
                **self.data_valid(nama="12345")
            )

        with self.assertRaises(ValueError):
            self.katalog.tambah(
                **self.data_valid(nama="!@#$")
            )

    def test_kesehatan_tanpa_huruf(self):
        """Memastikan kondisi kesehatan tanpa huruf ditolak."""

        with self.assertRaises(ValueError):
            self.katalog.tambah(
                **self.data_valid(kesehatan="12345")
            )

        with self.assertRaises(ValueError):
            self.katalog.tambah(
                **self.data_valid(kesehatan="!@#$")
            )

    def test_nama_dan_kesehatan_valid(self):
        """Memastikan kombinasi huruf dan angka diterima."""

        hewan = self.katalog.tambah(
            **self.data_valid(
                nama="Milo123",
                kesehatan="Luka 2 cm"
            )
        )

        self.assertEqual(
            hewan.nama,
            "Milo123"
        )

        self.assertEqual(
            hewan.kesehatan,
            "Luka 2 cm"
        )

    def test_model_nama_tanpa_huruf(self):
        """Memastikan nama tanpa huruf pada file ditolak."""

        baris = "A008|12345|Kucing|2|Jantan|Sehat|Aktif|Tersedia"

        with self.assertRaises(ValueError):
            Hewan.dari_baris(baris)

    def test_model_kesehatan_tanpa_huruf(self):
        """Memastikan kesehatan tanpa huruf pada file ditolak."""

        baris = "A008|Milo|Kucing|2|Jantan|12345|Aktif|Tersedia"

        with self.assertRaises(ValueError):
            Hewan.dari_baris(baris)

    def test_ubah(self):
        """Memastikan perubahan atribut hewan tersimpan."""

        self.katalog.ubah(
            "A001",
            **self.data_valid(nama="Mochi Baru")
        )

        self.assertEqual(
            self.katalog.cari_id("A001").nama,
            "Mochi Baru"
        )

    def test_hapus(self):
        """Memastikan data hewan berhasil dihapus."""

        self.katalog.hapus("A002")

        self.assertIsNone(
            self.katalog.cari_id("A002")
        )

    def test_binary_search(self):
        """Memastikan Binary Search menemukan ID yang sesuai."""

        self.assertEqual(
            binary_search_id(
                self.katalog.data,
                "A003"
            ),
            2
        )

        self.assertEqual(
            binary_search_id(
                self.katalog.data,
                "A999"
            ),
            -1
        )

        self.assertEqual(
            binary_search_id(
                self.katalog.data,
                "XYZ"
            ),
            -1
        )

    def test_merge_sort_usia(self):
        """Memastikan Merge Sort mengurutkan usia dengan benar."""

        hasil_naik = merge_sort(
            self.katalog.data,
            KUNCI_URUT["Usia"]
        )

        usia_naik = [
            h.usia for h in hasil_naik
        ]

        self.assertEqual(
            usia_naik,
            sorted(usia_naik)
        )

        hasil_turun = merge_sort(
            self.katalog.data,
            KUNCI_URUT["Usia"],
            menurun=True
        )

        usia_turun = [
            h.usia for h in hasil_turun
        ]

        self.assertEqual(
            usia_turun,
            sorted(usia_turun, reverse=True)
        )

    def test_hitung_status_rekursif(self):
        """Memastikan perhitungan status secara rekursif benar."""

        self.assertEqual(
            hitung_status(
                self.katalog.data,
                "Tersedia"
            ),
            4
        )

        self.assertEqual(
            hitung_status(
                self.katalog.data,
                "Diproses"
            ),
            1
        )

    def test_hitung_multi_status_args(self):
        """Memastikan fungsi args menghitung beberapa status."""

        self.assertEqual(
            hitung_multi_status(
                self.katalog.data,
                "Tersedia",
                "Diproses"
            ),
            5
        )

        self.assertEqual(
            hitung_multi_status(
                self.katalog.data
            ),
            6
        )

    def test_simpan_dan_muat_file(self):
        """Memastikan data tetap tersedia setelah file dimuat ulang."""

        self.katalog.tambah(
            **self.data_valid()
        )

        katalog_baru = Katalog(self.file)

        self.assertEqual(
            len(katalog_baru.data),
            7
        )

    def test_muat_file_korup_dan_acak(self):
        """Memastikan baris rusak dilewati dan data tetap terurut."""

        file_tes = os.path.join(
            self.folder.name,
            "acak.txt"
        )

        with open(file_tes, "w") as f:

            f.write(
                "A005|Rocky|Anjing|5|Jantan|Sehat|Aktif|Tersedia\n"
            )

            f.write(
                "BARIS_RUSAK|TidakValid\n"
            )

            f.write(
                "A001|Mochi|Kucing|-3|Betina|Sehat|Usia minus|Tersedia\n"
            )

            f.write(
                "A002|Bruno|Anjing|3|Jantan|Sehat|Jinak|Tersedia\n"
            )

        katalog_tes = Katalog(file_tes)

        self.assertEqual(
            [h.id for h in katalog_tes.data],
            ["A002", "A005"]
        )

        self.assertIsNotNone(
            katalog_tes.cari_id("A005")
        )

    def test_filter_dan_cari(self):
        """Memastikan filter dan pencarian nama maupun ID berjalan."""

        hasil_nama = self.katalog.daftar_tampil(
            kata="lu",
            jenis="Kucing"
        )

        self.assertEqual(
            [h.nama for h in hasil_nama],
            ["Luna"]
        )

        hasil_id = self.katalog.daftar_tampil(
            kata="a003"
        )

        self.assertEqual(
            [h.nama for h in hasil_id],
            ["Luna"]
        )


if __name__ == "__main__":
    unittest.main()