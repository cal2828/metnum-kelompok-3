"""
Modul: main.py
Peran: Anggota 1 - Project Lead & Integrator
"""

import numpy as np

from input_handler import input_spl_dinamis
from matrix_utils import pivot_otomatis, STATUS_PIVOT_BERHASIL, STATUS_GAGAL_SINGULAR
from jacobi import selesaikan_jacobi
from gauss_seidel import gauss_seidel
from output_formatter import (
    judul_bagian, tampilkan_menu, tampilkan_preset, tampilkan_metode,
    tampilkan_spl, tampilkan_singular,
    tampilkan_hasil_metode,
    tampilkan_perbandingan,
)


def pilih_preset_demo():
    """Menyediakan contoh soal siap pakai untuk pengujian cepat atau demonstrasi kelas."""
    tampilkan_preset()

    while True:
        pilih = input("Pilih nomor contoh soal (1-4): ").strip()
        if pilih == "1":
            A = [
                [10.0, -1.0, 2.0],
                [-1.0, 11.0, -1.0],
                [2.0, -1.0, 10.0],
            ]
            b = [6.0, 22.0, -10.0]
            return 3, A, b, [0.0, 0.0, 0.0], 1e-4, 100
        elif pilih == "2":
            A = [
                [10.0, -1.0, 2.0, 0.0],
                [-1.0, 11.0, -1.0, 3.0],
                [2.0, -1.0, 10.0, -1.0],
                [0.0, 3.0, -1.0, 8.0],
            ]
            b = [6.0, 25.0, -11.0, 15.0]
            return 4, A, b, [0.0, 0.0, 0.0, 0.0], 1e-4, 100
        elif pilih == "3":
            A = [
                [0.0, 5.0, 1.0],
                [4.0, 1.0, -1.0],
                [1.0, -1.0, 6.0],
            ]
            b = [13.0, 3.0, 17.0]
            return 3, A, b, [0.0, 0.0, 0.0], 1e-4, 100
        elif pilih == "4":
            A = [
                [1.0, 5.0],
                [4.0, 1.0],
            ]
            b = [11.0, 9.0]
            return 2, A, b, [0.0, 0.0], 1e-4, 25
        else:
            print("  [!] Pilihan tidak valid. Masukkan angka 1 sampai 4.")


def proses_penyelesaian(n, A, b, x0, tol, max_iter):
    """Menjalankan pra-pemrosesan matriks, pemilihan metode, dan menampilkan hasil."""
    tampilkan_spl(A, b, judul=f"MODEL SPL NON-HOMOGEN ({n} PERSAMAAN, {n} VARIABEL)")

    judul_bagian("Analisis matriks")
    try:
        # Sesuaikan ambang pivot untuk sistem berskala kecil.
        skala = max(abs(a) for row in A for a in row)
        ambang = min(1e-9, np.finfo(float).eps * skala)
        A_siap, b_siap, status_pivoting, is_dominant = pivot_otomatis(A, b, tol=ambang)
    except ValueError as err:
        print(f"  [ERROR MATRIKS] {err}")
        return

    if not is_dominant:
        # Skala setiap kolom agar besarnya b tidak mendominasi uji rank.
        gabung = np.column_stack((A, b)).astype(float)
        skala_kolom = np.max(np.abs(gabung), axis=0)
        gabung /= np.where(skala_kolom > 0, skala_kolom, 1)
        try:
            rank = np.linalg.matrix_rank(gabung[:, :-1])
            if rank < n:
                tampilkan_singular(rank, np.linalg.matrix_rank(gabung),
                                   status_pivoting == STATUS_GAGAL_SINGULAR)
                return
        except np.linalg.LinAlgError:
            print("Rank matriks tidak dapat dihitung. Iterasi dibatalkan.")
            return

    if status_pivoting == STATUS_GAGAL_SINGULAR:
        print("Pivot gagal mendapatkan diagonal tak nol. Iterasi dibatalkan.")
        return
    if is_dominant:
        print("Matriks yang digunakan dominan diagonal ketat.")
    else:
        print("Dominansi diagonal ketat tidak terpenuhi. Konvergensi tidak dijamin.")
    if status_pivoting == STATUS_PIVOT_BERHASIL:
        tampilkan_spl(A_siap, b_siap, judul="MODEL SPL SETELAH AUTO-PIVOTING BARIS")

    print(f"Toleransi mutlak = {tol:g}   |   Batas iterasi = {max_iter}")
    tampilkan_metode()

    while True:
        metode_pilih = input("Masukkan pilihan metode (1/2/3) [default: 3]: ").strip()
        if metode_pilih in ("", "1", "2", "3"):
            if metode_pilih == "":
                metode_pilih = "3"
            break
        print("  [!] Pilihan tidak valid. Masukkan 1, 2, atau 3.")

    if metode_pilih == "1":
        hasil_j = selesaikan_jacobi(A_siap, b_siap, x0, epsilon=tol, max_iter=max_iter)
        tampilkan_hasil_metode(hasil_j, A, b)
    elif metode_pilih == "2":
        hasil_gs = gauss_seidel(A_siap, b_siap, x0, epsilon=tol, max_iter=max_iter)
        tampilkan_hasil_metode(hasil_gs, A, b)
    else:
        hasil_j = selesaikan_jacobi(A_siap, b_siap, x0, epsilon=tol, max_iter=max_iter)
        hasil_gs = gauss_seidel(A_siap, b_siap, x0, epsilon=tol, max_iter=max_iter)
        tampilkan_hasil_metode(hasil_j, A, b)
        tampilkan_hasil_metode(hasil_gs, A, b)
        tampilkan_perbandingan(hasil_j, hasil_gs, A, b)


def main():
    """Loop utama aplikasi."""
    while True:
        tampilkan_menu()
        menu = input("\nPilih menu (0/1/2): ").strip()
        if menu == "0":
            print("\nTerima kasih! Program selesai dijalankan.")
            break
        elif menu == "1":
            n, A, b, x0, tol, max_iter = input_spl_dinamis()
            proses_penyelesaian(n, A, b, x0, tol, max_iter)
        elif menu == "2":
            n, A, b, x0, tol, max_iter = pilih_preset_demo()
            proses_penyelesaian(n, A, b, x0, tol, max_iter)
        else:
            print("  [!] Menu tidak tersedia. Silakan pilih 0, 1, atau 2.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nProgram dihentikan.")
