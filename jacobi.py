import numpy as np

BATAS_DIVERGEN = 1e12


def iterasi_jacobi(d, R, b, x_lama):
    return (b - R @ x_lama) / d


def hitung_galat(x_baru, x_lama):
    selisih = np.abs(x_baru - x_lama)
    galat_mutlak = float(np.max(selisih))

    galat_relatif = 0.0
    for i in range(len(selisih)):
        if selisih[i] == 0:
            continue
        if abs(x_baru[i]) <= 1e-15:
            nilai = float("inf")
        else:
            nilai = selisih[i] / abs(x_baru[i]) * 100.0
        galat_relatif = max(galat_relatif, nilai)
    return galat_mutlak, float(galat_relatif)


def susun_hasil(solusi, konvergen, status, jumlah_iterasi, galat_akhir, riwayat):
    return {
        "metode": "Iterasi Jacobi",
        "solusi": solusi,
        "konvergen": konvergen,
        "status": status,
        "jumlah_iterasi": jumlah_iterasi,
        "galat_akhir": galat_akhir,
        "riwayat": riwayat,
    }


def selesaikan_jacobi(A, b, x0, epsilon=1e-4, max_iter=100):
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float)
    x_lama = np.asarray(x0, dtype=float)

    d = np.diagonal(A).copy()
    R = A - np.diag(d)

    riwayat = []

    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        for k in range(1, max_iter + 1):
            x_baru = iterasi_jacobi(d, R, b, x_lama)

            terbatas = bool(np.all(np.isfinite(x_baru)))
            if terbatas:
                galat_mutlak, galat_relatif = hitung_galat(x_baru, x_lama)
            else:
                galat_mutlak, galat_relatif = float("inf"), float("inf")

            riwayat.append({
                "iterasi": k,
                "x": x_baru.tolist(),
                "galat_mutlak": galat_mutlak,
                "galat_relatif": galat_relatif,
            })

            if not terbatas or np.max(np.abs(x_baru)) > BATAS_DIVERGEN:
                status = f"Divergen (nilai NaN, tak hingga, atau melewati {BATAS_DIVERGEN:.0e})"
                return susun_hasil(x_lama.tolist(), False, status, k, float("inf"), riwayat)

            if galat_mutlak <= epsilon:
                return susun_hasil(x_baru.tolist(), True, "Konvergen", k, galat_mutlak, riwayat)

            x_lama = x_baru

    galat_akhir = riwayat[-1]["galat_mutlak"] if riwayat else float("inf")
    status = f"Maksimum iterasi ({max_iter}) tercapai sebelum konvergen"
    return susun_hasil(x_lama.tolist(), False, status, max_iter, galat_akhir, riwayat)
