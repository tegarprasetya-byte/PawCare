"""Autentikasi lokal PawCare dengan dua peran pengguna."""

import re

from dataclasses import dataclass
from .berkas import baca_data, simpan_data


KOLOM_AKUN = (
    "username",
    "nama",
    "role",
    "password"
)


@dataclass(frozen=True)
class Akun:
    """Model identitas akun."""

    username: str
    nama: str
    role: str


class LayananAkun:
    """Mengelola akun, registrasi, login dan hak akses."""

    def __init__(self, nama_file):
        """Memuat dan memvalidasi data akun dari file teks."""

        self.nama_file = nama_file
        self.data = baca_data(nama_file, KOLOM_AKUN)
        self.aktif = None

        nama_terpakai = set()

        for item in self.data:

            try:
                valid = (
                    isinstance(item["username"], str)

                    and re.fullmatch(
                        r"[a-z0-9_]{3,30}",
                        item["username"]
                    )

                    and item["username"] not in nama_terpakai

                    and isinstance(item["nama"], str)

                    and item["nama"].strip()

                    and item["role"] in (
                        "admin",
                        "pengguna"
                    )

                    and isinstance(item["password"], str)

                    and 8 <= len(item["password"]) <= 128
                )

            except (KeyError, TypeError, ValueError):
                valid = False

            if not valid:
                raise ValueError(
                    "Data akun rusak. Periksa file akun."
                )

            nama_terpakai.add(item["username"])

        if self.data and sum(
            item["role"] == "admin"
            for item in self.data
        ) != 1:

            raise ValueError(
                "File akun harus memiliki tepat satu admin."
            )

    @property
    def perlu_admin(self):
        """Memeriksa apakah data akun masih kosong."""

        return not self.data

    def _buat(self, username, nama, password, role):
        """Memvalidasi dan menyimpan akun baru."""

        username = username.strip().lower()
        nama = " ".join(nama.split())

        if not re.fullmatch(
            r"[a-z0-9_]{3,30}",
            username
        ):
            raise ValueError(
                "Username harus 3-30 karakter."
            )

        if not nama or len(nama) > 100:
            raise ValueError(
                "Nama wajib diisi, maksimal 100 karakter."
            )

        if not 8 <= len(password) <= 128:
            raise ValueError(
                "Password harus 8-128 karakter."
            )

        if role not in ("admin", "pengguna"):
            raise ValueError(
                "Role akun tidak valid."
            )

        if any(
            a["username"] == username
            for a in self.data
        ):
            raise ValueError(
                "Username sudah digunakan."
            )

        baru = {
            "username": username,
            "nama": nama,
            "role": role,
            "password": password
        }

        hasil = self.data + [baru]

        simpan_data(
            self.nama_file,
            hasil,
            KOLOM_AKUN
        )

        self.data = hasil

    def buat_akun_dummy(self):
        """Membuat akun admin dan pengguna secara otomatis."""

        if self.data:
            return

        hasil = []

        akun_dummy = (
            (
                "admin",
                "Administrator",
                "admin123",
                "admin"
            ),
            (
                "user",
                "Pengguna",
                "user1234",
                "pengguna"
            )
        )

        for username, nama, password, role in akun_dummy:

            hasil.append({
                "username": username,
                "nama": nama,
                "role": role,
                "password": password
            })

        simpan_data(
            self.nama_file,
            hasil,
            KOLOM_AKUN
        )

        self.data = hasil

    def setup_admin(self, username, nama, password):
        """Membuat akun admin pertama."""

        if not self.perlu_admin:
            raise ValueError(
                "Admin sudah dibuat."
            )

        self._buat(
            username,
            nama,
            password,
            "admin"
        )

    def registrasi(self, username, nama, password):
        """Mendaftarkan akun khusus pengguna."""

        if self.perlu_admin:
            raise ValueError(
                "Buat admin terlebih dahulu."
            )

        self._buat(
            username,
            nama,
            password,
            "pengguna"
        )

    def login(self, username, password, role=None):
        """Memvalidasi username, password dan pilihan role."""

        self.aktif = None
        username = username.strip().lower()

        for a in self.data:

            if a["username"] == username:

                if a["password"] == password:

                    if role is not None and a["role"] != role:
                        raise ValueError(
                            "Akun tidak sesuai dengan pilihan login."
                        )

                    self.aktif = Akun(
                        a["username"],
                        a["nama"],
                        a["role"]
                    )

                    return self.aktif

                break

        raise ValueError(
            "Username atau password salah."
        )

    def logout(self):
        """Menghapus sesi login."""

        self.aktif = None

    def wajib(self, role=None):
        """Memeriksa hak akses akun."""

        if self.aktif is None or (
            role and self.aktif.role != role
        ):
            raise ValueError(
                "Akses ditolak. Login dengan akun yang sesuai."
            )

        return self.aktif