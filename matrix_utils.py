"""
Modul: matrix_utils.py
Peran: Anggota 3 - Developer Logika Matriks
"""

import copy


def cek_dominan_diagonal(A):
    """Memeriksa apakah matriks A bersifat dominan diagonal secara ketat."""
    n = len(A)
    is_dominant = True
    detail_baris = []

    for i in range(n):
        diag = abs(A[i][i])
        jumlah_lain = sum(abs(A[i][j]) for j in range(n) if j != i)
        memenuhi = diag > jumlah_lain
        if not memenuhi:
            is_dominant = False
        detail_baris.append({
            "baris": i + 1,
            "diagonal": diag,
            "jumlah_non_diagonal": jumlah_lain,
            "memenuhi": memenuhi,
        })

    return is_dominant, detail_baris


def praproses_matriks(A, b, eps=1e-15):
    """
    Melakukan pertukaran baris (pivoting) jika terdapat elemen diagonal utama nol
    dan memeriksa kondisi dominan diagonal.
    """
    n = len(A)
    A_baru = copy.deepcopy(A)
    b_baru = copy.deepcopy(b)
    log_swap = []

    for i in range(n):
        if all(abs(A_baru[i][j]) < eps for j in range(n)):
            raise ValueError(f"Matriks singular: seluruh koefisien pada Persamaan ke-{i + 1} bernilai 0.")
    for j in range(n):
        if all(abs(A_baru[i][j]) < eps for i in range(n)):
            raise ValueError(f"Matriks singular: variabel x{j + 1} memiliki koefisien 0 di semua persamaan.")

    for i in range(n):
        if abs(A_baru[i][i]) < eps:
            kandidat = -1
            nilai_maks = 0.0

            for r in range(i + 1, n):
                if abs(A_baru[r][i]) > nilai_maks:
                    nilai_maks = abs(A_baru[r][i])
                    kandidat = r

            if kandidat == -1:
                for r in range(0, i):
                    if abs(A_baru[r][i]) > eps and abs(A_baru[i][r]) > eps:
                        if abs(A_baru[r][i]) > nilai_maks:
                            nilai_maks = abs(A_baru[r][i])
                            kandidat = r

            if kandidat == -1:
                raise ValueError(
                    f"Matriks singular: tidak ditemukan baris pengganti untuk elemen diagonal a[{i + 1}][{i + 1}] = 0."
                )

            A_baru[i], A_baru[kandidat] = A_baru[kandidat], A_baru[i]
            b_baru[i], b_baru[kandidat] = b_baru[kandidat], b_baru[i]
            log_swap.append(f"Baris {i + 1} <-> Baris {kandidat + 1}")

    is_dominant, detail_baris = cek_dominan_diagonal(A_baru)

    pesan_list = []
    if log_swap:
        status_pivoting = True
        pesan_list.append("Pivoting otomatis dilakukan: " + ", ".join(log_swap) + ".")
    else:
        status_pivoting = False
        pesan_list.append("Tidak diperlukan pivoting (semua elemen diagonal utama != 0).")

    if is_dominant:
        pesan_list.append("Matriks DOMINAN DIAGONAL ketat -> Dijamin konvergen.")
    else:
        baris_gagal = [str(d["baris"]) for d in detail_baris if not d["memenuhi"]]
        pesan_list.append(
            f"Peringatan: Matriks TIDAK dominan diagonal (pada baris {', '.join(baris_gagal)}). "
            "Iterasi tetap dijalankan, namun berpotensi tidak konvergen/divergen."
        )

    return A_baru, b_baru, status_pivoting, is_dominant, "\n".join(pesan_list)