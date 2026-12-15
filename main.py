"""
Modul: main.py
Peran: Anggota 1 - Project Lead & Integrator
"""

from input_handler import input_spl_dinamis
from matrix_utils import praproses_matriks
from jacobi import selesaikan_jacobi
from gauss_seidel import selesaikan_gauss_seidel
from output_formatter import (
    tampilkan_spl,
    tampilkan_hasil_metode,
    tampilkan_perbandingan,
)


def pilih_preset_demo():
    """Menyediakan contoh soal siap pakai untuk pengujian cepat atau demonstrasi kelas."""
    print("\n--- PILIH CONTOH SOAL UJI (PRESET DEMO) ---")
    print("  [1] SPL 3x3 Dominan Diagonal (Solusi eksak: x1=1, x2=2, x3=-1)")
    print("  [2] SPL 4x4 Dinamis (Solusi eksak: x1=1, x2=2, x3=-1, x4=1)")
    print("  [3] SPL 3x3 dengan Elemen Diagonal Nol (Uji Auto-Pivoting, solusi: x1=1, x2=2, x3=3)")
    print("  [4] SPL 2x2 Non-Dominan Diagonal (Uji Deteksi Divergen)")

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

    print("\n" + "-" * 65)
    print("ANALISIS & PRA-PEMROSESAN MATRIKS")
    print("-" * 65)
    try:
        A_siap, b_siap, status_pivoting, is_dominant, pesan = praproses_matriks(A, b)
    except ValueError as err:
        print(f"  [ERROR MATRIKS] {err}")
        return

    print(f"  {pesan}")
    if status_pivoting:
        tampilkan_spl(A_siap, b_siap, judul="MODEL SPL SETELAH AUTO-PIVOTING BARIS")

    print("\n--- PILIH METODE PENYELESAIAN ---")
    print("  [1] Iterasi Jacobi saja")
    print("  [2] Iterasi Gauss-Seidel saja")
    print("  [3] Keduanya (Bandingkan Jacobi vs Gauss-Seidel)")

    while True:
        metode_pilih = input("Masukkan pilihan metode (1/2/3) [default: 3]: ").strip()
        if metode_pilih in ("", "1", "2", "3"):
            if metode_pilih == "":
                metode_pilih = "3"
            break
        print("  [!] Pilihan tidak valid. Masukkan 1, 2, atau 3.")

    if metode_pilih == "1":
        hasil_j = selesaikan_jacobi(A_siap, b_siap, x0, tol=tol, max_iter=max_iter)
        tampilkan_hasil_metode(hasil_j, A_siap, b_siap)
    elif metode_pilih == "2":
        hasil_gs = selesaikan_gauss_seidel(A_siap, b_siap, x0, tol=tol, max_iter=max_iter)
        tampilkan_hasil_metode(hasil_gs, A_siap, b_siap)
    else:
        hasil_j = selesaikan_jacobi(A_siap, b_siap, x0, tol=tol, max_iter=max_iter)
        hasil_gs = selesaikan_gauss_seidel(A_siap, b_siap, x0, tol=tol, max_iter=max_iter)
        tampilkan_hasil_metode(hasil_j, A_siap, b_siap)
        tampilkan_hasil_metode(hasil_gs, A_siap, b_siap)
        tampilkan_perbandingan(hasil_j, hasil_gs)


def main():
    """Loop utama aplikasi."""
    while True:
        print("\n" + "=" * 65)
        print("  PROGRAM PENYELESAIAN SPL NON-HOMOGEN DINAMIS (n x n)")
        print("  Metode Iterasi Jacobi & Iterasi Gauss-Seidel - Kelompok 3")
        print("=" * 65)
        print("  [1] Input SPL Non-Homogen Secara Dinamis (n x n)")
        print("  [2] Gunakan Contoh Soal Uji (Preset Demo)")
        print("  [0] Keluar Program")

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
    main()