"""Penyimpanan teks berpemisah pipa dengan penulisan atomik."""

import csv
import io
import os
import tempfile


def tulis_aman(nama_file, isi):
    """Menulis data ke file sementara sebelum mengganti file utama."""

    tujuan = os.path.abspath(nama_file)

    fd, sementara = tempfile.mkstemp(
        dir=os.path.dirname(tujuan)
    )

    os.close(fd)

    try:
        with open(sementara, "w", newline="") as file:
            file.write(isi)

        os.replace(sementara, tujuan)

    finally:
        if os.path.exists(sementara):
            os.remove(sementara)


def baca_data(nama_file, kolom):
    """Membaca data teks dengan pemisah pipa."""

    data = []

    try:
        with open(nama_file, "r", newline="") as file:

            pembaca = csv.reader(
                file,
                delimiter="|",
                strict=True
            )

            for baris in pembaca:

                if not baris:
                    continue

                if len(baris) != len(kolom):
                    raise ValueError(
                        "Jumlah kolom tidak sesuai."
                    )

                data.append(dict(zip(kolom, baris)))

    except FileNotFoundError:
        return []

    except (ValueError, OSError, csv.Error) as error:
        raise ValueError(
            f"File {os.path.basename(nama_file)} "
            f"gagal dibaca: {error}"
        ) from error

    return data


def simpan_data(nama_file, data, kolom):
    """Menyimpan data tabular dengan pemisah pipa."""

    buffer = io.StringIO(newline="")

    penulis = csv.writer(
        buffer,
        delimiter="|"
    )

    for item in data:
        penulis.writerow([item[k] for k in kolom])

    tulis_aman(nama_file, buffer.getvalue())