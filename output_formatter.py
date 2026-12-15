"""
Modul: output_formatter.py
Peran: Anggota 6 - Developer UI/Output Terminal
"""


def _format_angka(val):
    """Memformat angka float agar rapi dan aman terhadap nilai ekstrem/inf."""
    if val is None:
        return "-"
    if abs(val) >= 1e7 or (0 < abs(val) < 1e-4):
        return f"{val:12.4e}"
    return f"{val:12.6f}"


def tampilkan_spl(A, b, judul="MODEL PERSAMAAN LINEAR"):
    """Menampilkan SPL berukuran n x n dalam bentuk persamaan matematis yang mudah dibaca."""
    n = len(A)
    print("\n" + "-" * 65)
    print(judul)
    print("-" * 65)
    for i in range(n):
        suku = []
        for j in range(n):
            koef = A[i][j]
            if j == 0:
                suku.append(f"{koef:.4g}*x{j + 1}")
            else:
                tanda = "+" if koef >= 0 else "-"
                suku.append(f" {tanda} {abs(koef):.4g}*x{j + 1}")
        print(f"  Persamaan {i + 1}: " + "".join(suku) + f" = {b[i]:.4g}")


def uji_substitusi_balik(A, b, solusi):
    """Menghitung A * x dan membandingkannya dengan vektor konstanta b."""
    n = len(A)
    print("\n  [Uji Substitusi Balik: A * x vs b]")
    for i in range(n):
        hasil_ruas_kiri = sum(A[i][j] * solusi[j] for j in range(n))
        selisih = abs(hasil_ruas_kiri - b[i])
        print(
            f"    Persamaan {i + 1}: A*x = {hasil_ruas_kiri:12.6f} | "
            f"b[{i + 1}] = {b[i]:12.6f} | Residual = {selisih:.2e}"
        )


def tampilkan_hasil_metode(hasil, A, b):
    """Menampilkan tabel riwayat iterasi, solusi akhir, dan uji substitusi balik."""
    metode = hasil["metode"]
    riwayat = hasil["riwayat"]
    solusi = hasil["solusi"]
    n = len(solusi)

    print("\n" + "=" * 75)
    print(f"HASIL KOMPUTASI: {metode.upper()}")
    print("=" * 75)
    print(f"Status          : {hasil['status']}")
    print(f"Jumlah Iterasi  : {hasil['jumlah_iterasi']}")
    print(f"Galat Akhir     : {_format_angka(hasil['galat_akhir']).strip()}")

    if riwayat:
        header_vars = "".join(f"{'x' + str(i + 1):>13}" for i in range(n))
        header = f"{'Iter':>5} |{header_vars} | {'Galat Mutlak':>13} | {'Galat Rel(%)':>13}"
        garis = "-" * len(header)

        print("\n" + garis)
        print(header)
        print(garis)

        if len(riwayat) > 30:
            baris_tampil = riwayat[:15] + [None] + riwayat[-10:]
        else:
            baris_tampil = riwayat

        for item in baris_tampil:
            if item is None:
                print(f"{'...':>5} | {'... (iterasi tengah diringkas) ...':^{13 * n}} | {'...':>13} | {'...':>13}")
                continue
            vals_str = "".join(f"{_format_angka(val):>13}" for val in item["x"])
            gm_str = f"{_format_angka(item['galat_mutlak']):>13}"
            gr_str = f"{item['galat_relatif']:12.4f}%"
            print(f"{item['iterasi']:>5} |{vals_str} | {gm_str} | {gr_str}")

        print(garis)

    if hasil["konvergen"]:
        print("\n  [Solusi Akhir yang Ditemukan]")
        for i, val in enumerate(solusi):
            print(f"    x{i + 1} = {val:.6f}")
        uji_substitusi_balik(A, b, solusi)
    else:
        print("\n  [!] Solusi konvergen tidak tercapai. Periksa syarat dominan diagonal atau naikkan batas iterasi.")


def tampilkan_perbandingan(hasil_jacobi, hasil_gs):
    """Menampilkan tabel ringkasan perbandingan performa Jacobi vs Gauss-Seidel."""
    print("\n" + "=" * 75)
    print("RINGKASAN PERBANDINGAN: ITERASI JACOBI VS ITERASI GAUSS-SEIDEL")
    print("=" * 75)
    print(f"{'Parameter':<25} | {'Iterasi Jacobi':<22} | {'Iterasi Gauss-Seidel':<22}")
    print("-" * 75)
    print(f"{'Status Konvergensi':<25} | {hasil_jacobi['status'][:22]:<22} | {hasil_gs['status'][:22]:<22}")
    print(f"{'Jumlah Iterasi':<25} | {hasil_jacobi['jumlah_iterasi']:<22} | {hasil_gs['jumlah_iterasi']:<22}")
    print(
        f"{'Galat Mutlak Akhir':<25} | "
        f"{_format_angka(hasil_jacobi['galat_akhir']).strip():<22} | "
        f"{_format_angka(hasil_gs['galat_akhir']).strip():<22}"
    )

    if hasil_jacobi["konvergen"] and hasil_gs["konvergen"]:
        n = len(hasil_jacobi["solusi"])
        print("-" * 75)
        for i in range(n):
            print(
                f"{'Nilai x' + str(i + 1):<25} | "
                f"{hasil_jacobi['solusi'][i]:<22.6f} | "
                f"{hasil_gs['solusi'][i]:<22.6f}"
            )
        print("-" * 75)
        it_j = hasil_jacobi["jumlah_iterasi"]
        it_gs = hasil_gs["jumlah_iterasi"]
        if it_gs < it_j:
            selisih = it_j - it_gs
            persen = (selisih / it_j) * 100
            print(
                f"Kesimpulan: Gauss-Seidel lebih cepat {selisih} iterasi ({persen:.1f}% lebih efisien) "
                "dibandingkan Jacobi."
            )
        elif it_j < it_gs:
            print(f"Kesimpulan: Jacobi lebih cepat {it_gs - it_j} iterasi dibandingkan Gauss-Seidel.")
        else:
            print("Kesimpulan: Kedua metode mencapai konvergensi dalam jumlah iterasi yang sama.")
    print("=" * 75)