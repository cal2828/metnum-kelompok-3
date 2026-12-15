"""
Modul: gauss_seidel.py
Peran: Anggota 5 - Developer Metode Gauss-Seidel
"""

import math


def selesaikan_gauss_seidel(A, b, x0, tol=1e-4, max_iter=100):
    """Menyelesaikan SPL A * x = b menggunakan metode Iterasi Gauss-Seidel."""
    n = len(A)
    x = [float(val) for val in x0]
    riwayat = []

    for k in range(1, max_iter + 1):
        x_sebelumnya = list(x)

        for i in range(n):
            sigma_baru = 0.0
            for j in range(i):
                sigma_baru += A[i][j] * x[j]

            sigma_lama = 0.0
            for j in range(i + 1, n):
                sigma_lama += A[i][j] * x_sebelumnya[j]

            x[i] = (b[i] - sigma_baru - sigma_lama) / A[i][i]

        if any(math.isnan(val) or math.isinf(val) or abs(val) > 1e12 for val in x):
            return {
                "metode": "Iterasi Gauss-Seidel",
                "solusi": list(x),
                "konvergen": False,
                "status": "Divergen (nilai membesar tak hingga)",
                "jumlah_iterasi": k,
                "galat_akhir": float("inf"),
                "riwayat": riwayat,
            }

        galat_mutlak = max(abs(x[i] - x_sebelumnya[i]) for i in range(n))
        galat_relatif_list = []
        for i in range(n):
            if abs(x[i]) > 1e-15:
                galat_relatif_list.append(abs((x[i] - x_sebelumnya[i]) / x[i]) * 100.0)
        galat_relatif = max(galat_relatif_list) if galat_relatif_list else 0.0

        riwayat.append({
            "iterasi": k,
            "x": list(x),
            "galat_mutlak": galat_mutlak,
            "galat_relatif": galat_relatif,
        })

        if galat_mutlak <= tol:
            return {
                "metode": "Iterasi Gauss-Seidel",
                "solusi": list(x),
                "konvergen": True,
                "status": "Konvergen",
                "jumlah_iterasi": k,
                "galat_akhir": galat_mutlak,
                "riwayat": riwayat,
            }

    return {
        "metode": "Iterasi Gauss-Seidel",
        "solusi": list(x),
        "konvergen": False,
        "status": f"Maksimum iterasi ({max_iter}) tercapai sebelum konvergen",
        "jumlah_iterasi": max_iter,
        "galat_akhir": riwayat[-1]["galat_mutlak"] if riwayat else float("inf"),
        "riwayat": riwayat,
    }