"""Tampilan terminal dan pemeriksaan hasil SPL - Kelompok 3."""

import math
import os
import shutil
import sys
import textwrap


def _lebar():
    return shutil.get_terminal_size((80, 24)).columns


def _warna(teks, kode):
    if (not sys.stdout.isatty() or "NO_COLOR" in os.environ
            or os.getenv("TERM") == "dumb"):
        return teks
    if os.name == "nt":
        import ctypes
        import msvcrt
        mode = ctypes.c_ulong()
        handle = ctypes.c_void_p(msvcrt.get_osfhandle(sys.stdout.fileno()))
        if not ctypes.windll.kernel32.GetConsoleMode(handle, ctypes.byref(mode)) or not mode.value & 4:
            return teks
    return f"\033[{kode}m{teks}\033[0m"


def judul_bagian(teks):
    print("\n" + _warna(teks, 36))
    print("-" * min(68, _lebar()))


def tampilkan_menu():
    judul_bagian("SPL NONHOMOGEN  |  Metode Numerik  |  Kelompok 3")
    print("Iterasi Jacobi dan Gauss-Seidel\n")
    print("  [1] Masukkan SPL (n x n)")
    print("  [2] Pilih contoh soal")
    print("  [0] Keluar")


def tampilkan_preset():
    judul_bagian("Contoh soal  |  Solusi eksak dalam urutan x1, x2, ...")
    print("  [1] 3x3  Dominan diagonal      (1, 2, -1)")
    print("  [2] 4x4  Empat variabel       (1, 2, -1, 1)")
    print("  [3] 3x3  Diagonal nol         (1, 2, 3)")
    print("  [4] 2x2  Non-dominan          (34/19, 35/19)")


def tampilkan_singular(rank_a, rank_gabung, pivot_gagal):
    judul_bagian("Matriks singular secara numerik")
    print(f"Rank A = {rank_a}   |   Rank [A b] = {rank_gabung}")
    if pivot_gagal:
        print("Pivot gagal mendapatkan diagonal tak nol.")
    if rank_gabung > rank_a:
        print("SPL tidak konsisten. Tidak ada solusi.")
    else:
        print("SPL memiliki tak hingga banyak solusi.")
    print("Tidak ada solusi unik. Iterasi dibatalkan.")


def tampilkan_metode():
    judul_bagian("Metode penyelesaian")
    print("  [1] Jacobi    [2] Gauss-Seidel    [3] Bandingkan keduanya")


def _angka(x):
    if x is None:
        return "-"
    if not math.isfinite(x):
        return "n/a"
    if abs(x) >= 1e5 or 0 < abs(x) < 1e-4:
        return f"{x:.5e}"
    return f"{x or 0:.6f}"


def _tabel(kepala, baris):
    lebar = [max(map(len, kolom)) for kolom in zip(kepala, *baris)]

    def cetak(row):
        print("  ".join(teks.rjust(w) if i else teks.ljust(w)
                        for i, (teks, w) in enumerate(zip(row, lebar))))

    cetak(kepala)
    print("  ".join("-" * w for w in lebar))
    for row in baris:
        cetak(row)


def tampilkan_spl(A, b, judul="Sistem persamaan linear"):
    judul_bagian(judul)
    for i, (row, rhs) in enumerate(zip(A, b), 1):
        suku = []
        for j, a in enumerate(row, 1):
            if not a:
                continue
            tanda = (" - " if a < 0 else " + ") if suku else ("-" if a < 0 else "")
            koef = "" if abs(a) == 1 else f"{abs(a):.12g}*"
            suku.append(f"{tanda}{koef}x{j}")
        persamaan = "".join(suku) or "0"
        print(textwrap.fill(f"({i})  {persamaan} = {rhs:.12g}", width=_lebar(),
                            subsequent_indent="     ", break_on_hyphens=False))


def _riwayat(data, n):
    if not data:
        return
    if len(data) > 30:
        print(f"{len(data) - 20} iterasi tengah diringkas.")
        data = data[:10] + [None] + data[-10:]
    # Ulangi kolom iterasi dan galat pada setiap kelompok variabel.
    kepala = ["Iter"] + [f"x{i+1}" for i in range(n)] + ["Mutlak", "Relatif (%)"]
    baris = []
    for r in data:
        if r is None:
            baris.append(["..."] * len(kepala))
            continue
        nilai = r["x"] + [r["galat_mutlak"], r["galat_relatif"]]
        baris.append([str(r["iterasi"])] + [_angka(v) for v in nilai])

    lebar = [max(map(len, kolom)) for kolom in zip(kepala, *baris)]
    ruang = _lebar() - lebar[0] - sum(lebar[-2:]) - 4
    awal = 1
    while awal <= n:
        akhir = awal + 1
        sisa = ruang - lebar[awal] - 2
        while akhir <= n and lebar[akhir] + 2 <= sisa:
            sisa -= lebar[akhir] + 2
            akhir += 1
        print()
        _tabel(kepala[:1] + kepala[awal:akhir] + kepala[-2:],
               [r[:1] + r[awal:akhir] + r[-2:] for r in baris])
        awal = akhir


def _substitusi(A, b, x):
    for row, rhs in zip(A, b):
        kiri = sum(a * v for a, v in zip(row, x))
        yield kiri, rhs, abs(kiri - rhs)


def uji_substitusi_balik(A, b, solusi):
    print("\nSubstitusi balik pada SPL awal")
    nilai = list(_substitusi(A, b, solusi))
    _tabel(["Pers.", "Ax", "b", "|Ax - b|"],
           [[str(i), *map(_angka, row)] for i, row in enumerate(nilai, 1)])
    print("Residual maksimum =", _angka(max(r for _, _, r in nilai)))


def _hasil_tampilan(h):
    """Samakan format keluaran kedua solver tanpa mengubah riwayat aslinya."""
    if "konvergen" in h:
        return h
    riwayat = [dict(r, galat_mutlak=r["galat_maks"]) for r in h["riwayat"]]
    return {
        **h,
        "konvergen": h["status"] == "KONVERGEN",
        "jumlah_iterasi": h["iterasi"],
        "galat_akhir": riwayat[-1]["galat_mutlak"] if riwayat else None,
        "riwayat": riwayat,
    }


def _status(h):
    if h["status"] == "GAGAL":
        return "Gagal"
    if h["konvergen"]:
        return "Konvergen"
    return "Divergen" if h["status"].upper().startswith("DIVERGEN") else "Tidak konvergen"


def _relatif(h):
    if h["riwayat"] and h["riwayat"][-1]["iterasi"] == h["jumlah_iterasi"]:
        return h["riwayat"][-1]["galat_relatif"]
    return None


def tampilkan_hasil_metode(hasil, A, b):
    hasil = _hasil_tampilan(hasil)
    judul_bagian(hasil["metode"])
    status = _status(hasil)
    kode = {"Konvergen": 32, "Divergen": 31, "Gagal": 31, "Tidak konvergen": 33}
    print(_warna(status, kode[status]), "| Jumlah iterasi =", hasil["jumlah_iterasi"])
    if not hasil["konvergen"]:
        print(hasil.get("pesan", hasil["status"]))
    if status == "Gagal":
        return
    if status == "Divergen" and len(hasil["riwayat"]) < hasil["jumlah_iterasi"]:
        print("Langkah pemicu divergensi tidak tercatat dalam tabel.")
    print("Galat antariterasi maksimum dari semua komponen (n/a jika tak terdefinisi)")
    _riwayat(hasil["riwayat"], len(hasil["solusi"]))
    if status == "Divergen":
        print("Iterasi dihentikan. Tidak ada solusi yang dapat dilaporkan.")
        return
    print("\nGalat mutlak akhir =", _angka(hasil["galat_akhir"]))
    print("Galat relatif akhir (%) =", _angka(_relatif(hasil)))
    print("\nSolusi hampiran" if hasil["konvergen"] else "\nHampiran terakhir (belum konvergen)")
    for i, x in enumerate(hasil["solusi"], 1):
        print(f"  x{i} = {x:.12g}")
    uji_substitusi_balik(A, b, hasil["solusi"])


def tampilkan_perbandingan(hasil_jacobi, hasil_gs, A=None, b=None):
    judul_bagian("Perbandingan metode")
    hasil_jacobi = _hasil_tampilan(hasil_jacobi)
    hasil_gs = _hasil_tampilan(hasil_gs)
    hasil = [hasil_jacobi, hasil_gs]

    def galat(h, nilai):
        return "-" if _status(h) == "Divergen" else _angka(nilai)

    baris = [
        ["Status", *map(_status, hasil)],
        ["Iterasi", *[str(h["jumlah_iterasi"]) for h in hasil]],
        ["Galat mutlak", *[galat(h, h["galat_akhir"]) for h in hasil]],
        ["Galat relatif (%)", *[galat(h, _relatif(h)) for h in hasil]],
    ]
    if A is not None and b is not None:
        baris.append(["Maks |Ax - b|", *[
            _angka(max(r for _, _, r in _substitusi(A, b, h["solusi"])))
            if _status(h) not in ("Divergen", "Gagal") else "-" for h in hasil]])
    sukses = [h for h in hasil if h["konvergen"]]
    if sukses:
        for i in range(len(sukses[0]["solusi"])):
            baris.append([f"x{i+1}", *[_angka(h["solusi"][i]) if h["konvergen"] else "-"
                                      for h in hasil]])
    _tabel(["Ukuran", "Jacobi", "Gauss-Seidel"], baris)
    if not sukses:
        pesan = "Kedua metode belum mencapai toleransi."
    elif len(sukses) == 1:
        pesan = f"Hanya {sukses[0]['metode']} yang mencapai toleransi."
    else:
        selisih = hasil_jacobi["jumlah_iterasi"] - hasil_gs["jumlah_iterasi"]
        if selisih:
            nama = "Gauss-Seidel" if selisih > 0 else "Jacobi"
            pesan = f"{nama} memerlukan {abs(selisih)} iterasi lebih sedikit."
        else:
            pesan = "Kedua metode konvergen dalam jumlah iterasi yang sama."
    print("\nKesimpulan:", pesan)
