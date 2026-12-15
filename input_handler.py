"""
Modul: input_handler.py
Peran: Anggota 2 - Developer Input & Validasi
"""


def _input_int_positif(prompt, minimal=1, default=None):
    """Membaca bilangan bulat positif dengan batas minimal dan nilai default opsional."""
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            return default
        try:
            nilai = int(raw)
            if nilai < minimal:
                print(f"  [!] Input harus bilangan bulat >= {minimal}. Silakan coba lagi.")
                continue
            return nilai
        except ValueError:
            print("  [!] Input tidak valid! Masukkan bilangan bulat (angka tanpa huruf/simbol).")


def _input_float(prompt, default=None, harus_positif=False):
    """Membaca bilangan riil (float) dengan validasi error dan nilai default opsional."""
    while True:
        raw = input(prompt).strip().replace(",", ".")
        if raw == "" and default is not None:
            return default
        try:
            nilai = float(raw)
            if harus_positif and nilai <= 0:
                print("  [!] Nilai harus lebih besar dari 0. Silakan coba lagi.")
                continue
            return nilai
        except ValueError:
            print("  [!] Input tidak valid! Masukkan angka yang benar (contoh: 10, -2.5, 0.0001).")


def input_spl_dinamis():
    """
    Meminta pengguna memasukkan dimensi n, matriks koefisien A (n x n),
    vektor konstanta b (n x 1) yang non-homogen, tebakan awal x0,
    toleransi galat (tol), dan batas maksimum iterasi (max_iter).
    """
    print("\n" + "=" * 65)
    print("INPUT SISTEM PERSAMAAN LINEAR (SPL) NON-HOMOGEN DINAMIS")
    print("=" * 65)

    n = _input_int_positif("Masukkan jumlah persamaan / variabel (n >= 2): ", minimal=2)

    while True:
        A = []
        b = []
        print(f"\nMasukkan koefisien untuk {n} persamaan linear (a_i1*x1 + ... + a_in*xn = b_i):")
        for i in range(n):
            print(f"\n--- Persamaan ke-{i + 1} ---")
            baris = []
            for j in range(n):
                koef = _input_float(f"  Koefisien a[{i + 1}][{j + 1}] (untuk x{j + 1}): ")
                baris.append(koef)
            konstanta = _input_float(f"  Konstanta ruas kanan b[{i + 1}]: ")
            A.append(baris)
            b.append(konstanta)

        # Validasi syarat soal: SPL harus non-homogen (vektor b tidak boleh semua nol)
        if all(abs(val) == 0.0 for val in b):
            print("\n  [!] PERINGATAN: Semua nilai konstanta b = 0 (SPL Homogen).")
            print("  [!] Sesuai ketentuan soal, masukkan SPL NON-HOMOGEN (minimal satu b_i != 0).")
            continue
        break

    print("\n--- Parameter Metode Iterasi ---")
    print("Catatan: Tekan [Enter] langsung jika ingin menggunakan nilai default.")

    use_default_x0 = input("Gunakan tebakan awal x^(0) = [0, 0, ..., 0]? (Y/n) [default: Y]: ").strip().lower()
    if use_default_x0 in ("", "y", "ya"):
        x0 = [0.0 for _ in range(n)]
    else:
        x0 = []
        for i in range(n):
            val = _input_float(f"  Tebakan awal x{i + 1}^(0) [default: 0]: ", default=0.0)
            x0.append(val)

    tol = _input_float("Batas toleransi galat epsilon [default: 0.0001]: ", default=0.0001, harus_positif=True)
    max_iter = _input_int_positif("Batas maksimum iterasi [default: 100]: ", minimal=1, default=100)

    return n, A, b, x0, tol, max_iter