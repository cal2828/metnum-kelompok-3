"""
gauss_seidel.py
Modul Iterasi Gauss-Seidel untuk menyelesaikan SPL  A x = b.

Fitur:
- Dinamis untuk SPL n x n (n variabel, n persamaan).
- Jumlah iterasi maksimum (max_iter) dan toleransi (epsilon) bisa diatur.
- Galat dihitung di setiap langkah:
    * galat absolut tiap variabel  : |x_i(k) - x_i(k-1)|
    * galat maksimum (norma tak hingga)
    * galat relatif (%)            : |x_i(k) - x_i(k-1)| / |x_i(k)| * 100
- Mendeteksi kondisi divergen:
    * nilai menjadi NaN / tak hingga / overflow
    * nilai melewati batas_divergen (default 1e10)
    * galat naik terus selama `batas_naik` iterasi berturut-turut
- Elemen diagonal nol dilaporkan sebagai GAGAL (pivoting dikerjakan matrix_utils.py).

Rumus Gauss-Seidel (memakai nilai terbaru begitu tersedia):
    x_i(k+1) = ( b_i - sum_{j<i} a_ij * x_j(k+1) - sum_{j>i} a_ij * x_j(k) ) / a_ii

Fungsi utama untuk diintegrasikan di main.py:
    hasil = gauss_seidel(A, b, x0, epsilon, max_iter)

Dictionary `hasil` berisi:
    "metode"   : "Gauss-Seidel"
    "status"   : "KONVERGEN" | "DIVERGEN" | "MAKS_ITERASI" | "GAGAL"
    "pesan"    : penjelasan status
    "solusi"   : list nilai x terakhir (None jika GAGAL)
    "iterasi"  : jumlah iterasi yang dijalankan
    "riwayat"  : list dict per langkah:
                 {"iterasi", "x", "galat_abs", "galat_maks", "galat_relatif"}
    "waktu"    : lama komputasi (detik), untuk perbandingan dengan Jacobi
"""

import math
import time

KONVERGEN = "KONVERGEN"
DIVERGEN = "DIVERGEN"
MAKS_ITERASI = "MAKS_ITERASI"
GAGAL = "GAGAL"


def _hasil(status, pesan, solusi, riwayat, mulai):
    return {
        "metode": "Gauss-Seidel",
        "status": status,
        "pesan": pesan,
        "solusi": solusi,
        "iterasi": len(riwayat),
        "riwayat": riwayat,
        "waktu": time.perf_counter() - mulai,
    }


def gauss_seidel(A, b, x0=None, epsilon=1e-6, max_iter=100,
                 batas_divergen=1e10, batas_naik=5):
    """Menjalankan iterasi Gauss-Seidel.

    Parameter:
        A              : matriks koefisien n x n (list of list / numpy array)
        b              : vektor konstanta panjang n
        x0             : tebakan awal (default: semua 0)
        epsilon        : toleransi galat; berhenti jika galat_maks < epsilon
        max_iter       : banyak iterasi maksimum (n kali iterasi)
        batas_divergen : |x_i| melebihi nilai ini dianggap divergen
        batas_naik     : galat naik berturut-turut sebanyak ini -> divergen
    """
    mulai = time.perf_counter()

    # --- Validasi bentuk data -------------------------------------------
    A = [[float(v) for v in baris] for baris in A]
    b = [float(v) for v in b]
    n = len(A)
    if n == 0 or any(len(baris) != n for baris in A):
        return _hasil(GAGAL, "Matriks A harus persegi (n x n).", None, [], mulai)
    if len(b) != n:
        return _hasil(GAGAL, f"Panjang vektor b harus {n}.", None, [], mulai)
    x = [0.0] * n if x0 is None else [float(v) for v in x0]
    if len(x) != n:
        return _hasil(GAGAL, f"Panjang tebakan awal x0 harus {n}.", None, [], mulai)
    if epsilon <= 0 or int(max_iter) < 1:
        return _hasil(GAGAL, "epsilon harus > 0 dan max_iter >= 1.", None, [], mulai)
    max_iter = int(max_iter)

    # --- Cek diagonal nol ---------------------------------------------------
    for i in range(n):
        if A[i][i] == 0:
            return _hasil(
                GAGAL,
                f"Elemen diagonal a[{i + 1}][{i + 1}] = 0, tidak bisa membagi. "
                "Lakukan tukar baris (pivoting) terlebih dahulu.",
                None, [], mulai)

    riwayat = []
    galat_sebelum = None
    jumlah_naik = 0

    for k in range(1, max_iter + 1):
        x_lama = x[:]
        try:
            for i in range(n):
                # x[j] untuk j < i sudah bernilai baru (ciri khas Gauss-Seidel)
                jumlah = sum(A[i][j] * x[j] for j in range(n) if j != i)
                x[i] = (b[i] - jumlah) / A[i][i]
        except OverflowError:
            return _hasil(DIVERGEN, f"Terjadi overflow pada iterasi ke-{k}.",
                          x_lama, riwayat, mulai)

        galat_abs = [abs(x[i] - x_lama[i]) for i in range(n)]
        galat_maks = max(galat_abs)
        galat_rel = max(
            (galat_abs[i] / abs(x[i]) * 100 if x[i] != 0 else
             (0.0 if galat_abs[i] == 0 else math.inf))
            for i in range(n))

        riwayat.append({
            "iterasi": k,
            "x": x[:],
            "galat_abs": galat_abs,
            "galat_maks": galat_maks,
            "galat_relatif": galat_rel,
        })

        # --- Cek divergen -------------------------------------------------
        if any(math.isnan(v) or math.isinf(v) for v in x):
            return _hasil(DIVERGEN, f"Nilai menjadi NaN/tak hingga pada iterasi ke-{k}.",
                          x[:], riwayat, mulai)
        if max(abs(v) for v in x) > batas_divergen:
            return _hasil(DIVERGEN,
                          f"Nilai |x| melebihi {batas_divergen:g} pada iterasi ke-{k}.",
                          x[:], riwayat, mulai)
        if galat_sebelum is not None and galat_maks > galat_sebelum:
            jumlah_naik += 1
            if jumlah_naik >= batas_naik:
                return _hasil(DIVERGEN,
                              f"Galat terus membesar selama {batas_naik} iterasi "
                              f"berturut-turut (sampai iterasi ke-{k}).",
                              x[:], riwayat, mulai)
        else:
            jumlah_naik = 0
        galat_sebelum = galat_maks

        # --- Cek konvergen ------------------------------------------------
        if galat_maks < epsilon:
            return _hasil(KONVERGEN,
                          f"Konvergen pada iterasi ke-{k} (galat {galat_maks:.3e} < {epsilon:g}).",
                          x[:], riwayat, mulai)

    return _hasil(MAKS_ITERASI,
                  f"Belum konvergen setelah {max_iter} iterasi "
                  f"(galat terakhir {riwayat[-1]['galat_maks']:.3e}).",
                  x[:], riwayat, mulai)


def cetak_riwayat(hasil, desimal=6):
    """Pencetak tabel sederhana (untuk uji mandiri; versi rapi ada di output_formatter.py)."""
    riwayat = hasil["riwayat"]
    if riwayat:
        n = len(riwayat[0]["x"])
        lebar = desimal + 8
        judul = f"{'k':>4} | " + " | ".join(f"{'x' + str(i + 1):>{lebar}}" for i in range(n))
        judul += f" | {'galat maks':>{lebar}} | {'galat rel (%)':>{lebar}}"
        print(judul)
        print("-" * len(judul))
        for r in riwayat:
            baris = f"{r['iterasi']:>4} | " + " | ".join(f"{v:>{lebar}.{desimal}f}" for v in r["x"])
            baris += f" | {r['galat_maks']:>{lebar}.{desimal}e} | {r['galat_relatif']:>{lebar}.{desimal}f}"
            print(baris)
    print(f"\nStatus : {hasil['status']}")
    print(f"Pesan  : {hasil['pesan']}")
    if hasil["solusi"] is not None:
        print("Solusi : " + ", ".join(f"x{i + 1} = {v:.{desimal}f}"
                                       for i, v in enumerate(hasil["solusi"])))
    print(f"Waktu  : {hasil['waktu'] * 1000:.4f} ms")


# ---------------------------------------------------------------------------
# Uji mandiri: jalankan  `py gauss_seidel.py`
# (Input lengkap & validasi resmi dikerjakan input_handler.py)
# ---------------------------------------------------------------------------
def _input_angka(prompt, tipe=float, default=None):
    while True:
        teks = input(prompt).strip()
        if teks == "" and default is not None:
            return default
        try:
            return tipe(teks.replace(",", "."))
        except ValueError:
            print("  Input harus berupa angka, coba lagi.")


if __name__ == "__main__":
    print("=== ITERASI GAUSS-SEIDEL ===")
    pakai_contoh = input("Pakai contoh materi (4x-y+z=7; 4x-8y+z=-21; -2x+y+5z=15)? [y/n]: ")
    if pakai_contoh.strip().lower() in ("", "y", "ya"):
        A = [[4, -1, 1], [4, -8, 1], [-2, 1, 5]]
        b = [7, -21, 15]
    else:
        n = _input_angka("Banyak variabel n: ", int)
        A, b = [], []
        for i in range(n):
            A.append([_input_angka(f"  a[{i + 1}][{j + 1}] = ") for j in range(n)])
            b.append(_input_angka(f"  b[{i + 1}] = "))
    n = len(A)
    x0 = [_input_angka(f"Tebakan awal x{i + 1} (default 0): ", default=0.0) for i in range(n)]
    epsilon = _input_angka("Toleransi epsilon (default 0.000001): ", default=1e-6)
    max_iter = _input_angka("Banyak iterasi maksimum (default 100): ", int, default=100)

    print()
    cetak_riwayat(gauss_seidel(A, b, x0, epsilon, max_iter))
