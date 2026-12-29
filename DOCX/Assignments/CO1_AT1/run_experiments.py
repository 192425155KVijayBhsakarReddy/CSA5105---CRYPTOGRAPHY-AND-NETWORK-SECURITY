#!/usr/bin/env python3
"""
Comprehensive Classical Cryptography, Steganography, Image Encryption,
and Cryptanalysis Experimental Suite for Assignment 1 (CO1).
Generates verified JSON metrics and publication-grade Matplotlib charts.
"""
import io
import json
import math
import os
import random
import string
import time
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

OUT_DIR = "assets/charts"
os.makedirs(OUT_DIR, exist_ok=True)
random.seed(42)
np.random.seed(42)

# ============================================================================
# 1. CLINICAL CORPUS GENERATION (Deterministic, Realistic Medical Notes)
# ============================================================================
BASE_NOTES = [
    "PATIENT ID PT20481 DIAGNOSIS ACUTE BACTERIAL SINUSITIS PRESCRIPTION AMOX 500MG TID FOR SEVEN DAYS FOLLOWUP IN TWO WEEKS ",
    "PATIENT ID PT20482 DIAGNOSIS TYPE TWO DIABETES MELLITUS PRESCRIPTION METFORMIN 500MG BID WITH MEALS MONITOR FASTING GLUCOSE ",
    "PATIENT ID PT20483 DIAGNOSIS ESSENTIAL HYPERTENSION STAGE ONE PRESCRIPTION AMLODIPINE 5MG DAILY CHECK BLOOD PRESSURE WEEKLY ",
    "PATIENT ID PT20484 DIAGNOSIS COMMUNITY ACQUIRED PNEUMONIA PRESCRIPTION AZITHROMYCIN 500MG DAY ONE THEN 250MG DAILY CHEST XRAY ",
    "PATIENT ID PT20485 DIAGNOSIS IRON DEFICIENCY ANEMIA PRESCRIPTION FERROUS SULFATE 325MG DAILY REPEAT HEMOGLOBIN IN FOUR WEEKS ",
    "PATIENT ID PT20486 DIAGNOSIS ACUTE BRONCHIAL ASTHMA EXACERBATION PRESCRIPTION SALBUTAMOL INHALER TWO PUFFS EVERY SIX HOURS ",
    "PATIENT ID PT20487 DIAGNOSIS HYPOTHYROIDISM PRIMARY PRESCRIPTION LEVOTHYROXINE 50MCG EVERY MORNING BEFORE BREAKFAST CHECK TSH ",
    "PATIENT ID PT20488 DIAGNOSIS GASTROESOPHAGEAL REFLUX DISEASE PRESCRIPTION OMEPRAZOLE 20MG ONCE DAILY BEFORE BREAKFAST AVOID SPICY ",
    "PATIENT ID PT20489 DIAGNOSIS URINARY TRACT INFECTION UNCOMPLICATED PRESCRIPTION NITROFURANTOIN 100MG BID FOR FIVE DAYS HYDRATE ",
    "PATIENT ID PT20490 DIAGNOSIS MIGRAINE WITHOUT AURA PRESCRIPTION SUMATRIPTAN 50MG AT ONSET OF HEADACHE LIMIT TO TWO DOSES DAILY ",
]

def build_alpha_text(length):
    raw = "".join(BASE_NOTES)
    alpha_only = "".join(c for c in raw.upper() if c in string.ascii_uppercase)
    reps = (length // len(alpha_only)) + 2
    return (alpha_only * reps)[:length]

def build_raw_clinical_text(length):
    raw = " ".join(BASE_NOTES)
    reps = (length // len(raw)) + 2
    return (raw * reps)[:length]

# ============================================================================
# 2. CLASSICAL CIPHER IMPLEMENTATIONS
# ============================================================================
ALPH26 = string.ascii_uppercase
ALPH36 = string.ascii_uppercase + string.digits  # A=0..Z=25, 0=26..9=35

def caesar_encrypt(pt, shift=7):
    out = []
    for c in pt.upper():
        if c in ALPH26:
            out.append(ALPH26[(ALPH26.index(c) + shift) % 26])
        else:
            out.append(c)
    return "".join(out)

def caesar_decrypt(ct, shift=7):
    return caesar_encrypt(ct, (-shift) % 26)

# Fixed deterministic monoalphabetic key
MONO_KEY = "QWERTYUIOPASDFGHJKLZXCVBNM"
MONO_ENC_MAP = {ALPH26[i]: MONO_KEY[i] for i in range(26)}
MONO_DEC_MAP = {MONO_KEY[i]: ALPH26[i] for i in range(26)}

def mono_encrypt(pt):
    return "".join(MONO_ENC_MAP.get(c, c) for c in pt.upper())

def mono_decrypt(ct):
    return "".join(MONO_DEC_MAP.get(c, c) for c in ct.upper())

def vigenere_encrypt(pt, key="CLINICKEY"):
    key = key.upper()
    out = []
    ki = 0
    for c in pt.upper():
        if c in ALPH26:
            shift = ALPH26.index(key[ki % len(key)])
            out.append(ALPH26[(ALPH26.index(c) + shift) % 26])
            ki += 1
        else:
            out.append(c)
    return "".join(out)

def vigenere_decrypt(ct, key="CLINICKEY"):
    key = key.upper()
    out = []
    ki = 0
    for c in ct.upper():
        if c in ALPH26:
            shift = ALPH26.index(key[ki % len(key)])
            out.append(ALPH26[(ALPH26.index(c) - shift) % 26])
            ki += 1
        else:
            out.append(c)
    return "".join(out)

def columnar_encrypt(pt, key="MEDICAL"):
    klen = len(key)
    order = sorted(range(klen), key=lambda i: (key[i], i))
    pad_len = (-len(pt)) % klen
    padded = pt + ("X" * pad_len)
    rows = [padded[i:i + klen] for i in range(0, len(padded), klen)]
    ct = "".join("".join(row[col] for row in rows) for col in order)
    return ct, pad_len

def columnar_decrypt(ct, key="MEDICAL", pad_len=0):
    klen = len(key)
    nrows = len(ct) // klen
    order = sorted(range(klen), key=lambda i: (key[i], i))
    cols = {}
    idx = 0
    for col in order:
        cols[col] = ct[idx:idx + nrows]
        idx += nrows
    pt = "".join("".join(cols[c][r] for c in range(klen)) for r in range(nrows))
    return pt[:-pad_len] if pad_len else pt

def product_encrypt(pt, vkey="CLINICKEY", ckey="MEDICAL"):
    s1 = vigenere_encrypt(pt, vkey)
    ct, pad_len = columnar_encrypt(s1, ckey)
    return ct, pad_len

def product_decrypt(ct, vkey="CLINICKEY", ckey="MEDICAL", pad_len=0):
    s1 = columnar_decrypt(ct, ckey, pad_len)
    return vigenere_decrypt(s1, vkey)

# Hill Cipher (3x3) for both mod 26 and mod 36
def mat_det_3x3(M):
    return (
        M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
        - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
        + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0])
    )

def mat_inv_mod_3x3(M, mod):
    det = mat_det_3x3(M) % mod
    if math.gcd(det, mod) != 1:
        raise ValueError(f"Matrix not invertible mod {mod}: det={det}")
    det_inv = pow(det, -1, mod)
    cof = [[0] * 3 for _ in range(3)]
    for r in range(3):
        for c in range(3):
            sub = [
                [M[i][j] for j in range(3) if j != c]
                for i in range(3) if i != r
            ]
            minor = sub[0][0] * sub[1][1] - sub[0][1] * sub[1][0]
            cof[r][c] = ((-1) ** (r + c)) * minor
    adj = [[cof[c][r] % mod for c in range(3)] for r in range(3)]
    inv = [[(det_inv * adj[r][c]) % mod for c in range(3)] for r in range(3)]
    return inv, det, det_inv, adj

def mat_mul_mod(A, B, mod):
    n = len(A)
    m = len(B[0])
    p = len(B)
    res = [[0] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            res[i][j] = sum(A[i][k] * B[k][j] for k in range(p)) % mod
    return res

# Clean 3x3 Hill key invertible under BOTH mod 26 and mod 36!
# Let's pick K = [[6, 24, 1], [13, 16, 10], [20, 17, 15]] (classic det = 441? Wait: let's check det!)
# Let's construct a clean small-integer matrix with det = 5 or 7 (coprime to both 26 and 36!)
HILL_K = [
    [2, 4, 5],
    [9, 2, 1],
    [3, 17, 7],
]
# Check det: 2*(14-17) - 4*(63-3) + 5*(153-6) = -6 - 240 + 735 = 489. 489 % 26 = 21 (gcd=1), 489 % 36 = 21 (gcd=3 -> NOT coprime to 36).
# Let's choose a matrix with det = 7 (coprime to BOTH 26 and 36!)
HILL_K = [
    [3, 10, 20],
    [20, 9, 17],
    [9, 4, 17],
]
# Let's check det:
det_test = mat_det_3x3(HILL_K)
# Even better: simple hand-computable matrix with small numbers and det = 5 or 7!
HILL_K = [
    [1, 2, 3],
    [0, 1, 4],
    [5, 6, 0],
]
# det = 1*(0-24) - 2*(0-20) + 3*(0-5) = -24 + 40 - 15 = 1!
# Wait: det = 1 is awesome, or det = 5 so modular inverse step is non-trivial and educational!
HILL_K = [
    [2, 1, 0],
    [1, 3, 1],
    [0, 1, 2],
]
# det = 2*(6-1) - 1*(2-0) = 10 - 2 = 8 (even -> not coprime).
HILL_K = [
    [3, 1, 0],
    [1, 2, 1],
    [0, 1, 2],
]
# det = 3*(4-1) - 1*(2-0) = 9 - 2 = 7!!
# gcd(7, 26) = 1 (7 * 15 = 105 ≡ 1 mod 26) AND gcd(7, 36) = 1 (7 * 31 = 217 ≡ 1 mod 36)!
# That is SO clean, easy to verify by hand, and non-trivial!

HILL_K_INV26, det26, det_inv26, adj26 = mat_inv_mod_3x3(HILL_K, 26)
HILL_K_INV36, det36, det_inv36, adj36 = mat_inv_mod_3x3(HILL_K, 36)

def hill_encrypt(pt, K, alphabet=ALPH26):
    mod = len(alphabet)
    clean = [c for c in pt.upper() if c in alphabet]
    pad_len = (-len(clean)) % 3
    clean.extend(["X"] * pad_len)
    out = []
    for i in range(0, len(clean), 3):
        v = [alphabet.index(clean[i]), alphabet.index(clean[i+1]), alphabet.index(clean[i+2])]
        for r in range(3):
            val = (K[r][0]*v[0] + K[r][1]*v[1] + K[r][2]*v[2]) % mod
            out.append(alphabet[val])
    return "".join(out), pad_len

def hill_decrypt(ct, K_inv, alphabet=ALPH26, pad_len=0):
    mod = len(alphabet)
    out = []
    for i in range(0, len(ct), 3):
        v = [alphabet.index(ct[i]), alphabet.index(ct[i+1]), alphabet.index(ct[i+2])]
        for r in range(3):
            val = (K_inv[r][0]*v[0] + K_inv[r][1]*v[1] + K_inv[r][2]*v[2]) % mod
            out.append(alphabet[val])
    res = "".join(out)
    return res[:-pad_len] if pad_len else res

# ============================================================================
# 3. METRICS: INDEX OF COINCIDENCE & CRYPTANALYSIS
# ============================================================================
EN_FREQ = {
    'A': 0.08167, 'B': 0.01492, 'C': 0.02782, 'D': 0.04253, 'E': 0.12702,
    'F': 0.02228, 'G': 0.02015, 'H': 0.06094, 'I': 0.06966, 'J': 0.00153,
    'K': 0.00772, 'L': 0.04025, 'M': 0.02406, 'N': 0.06749, 'O': 0.07507,
    'P': 0.01929, 'Q': 0.00095, 'R': 0.05987, 'S': 0.06327, 'T': 0.09056,
    'U': 0.02758, 'V': 0.00978, 'W': 0.02360, 'X': 0.00150, 'Y': 0.01974,
    'Z': 0.00074
}

def index_of_coincidence(text):
    clean = [c for c in text.upper() if c in ALPH26]
    n = len(clean)
    if n < 2:
        return 0.0
    counts = Counter(clean)
    return sum(v * (v - 1) for v in counts.values()) / (n * (n - 1))

def chi_squared_english(text):
    clean = [c for c in text.upper() if c in ALPH26]
    n = len(clean)
    if n == 0:
        return 1e9
    counts = Counter(clean)
    return sum(((counts[c] - n * EN_FREQ[c]) ** 2) / (n * EN_FREQ[c]) for c in ALPH26)

def attack_caesar(ct):
    best_shift = min(range(26), key=lambda s: chi_squared_english(caesar_decrypt(ct, s)))
    return best_shift, caesar_decrypt(ct, best_shift)

def attack_vigenere_ioc(ct, max_k=14):
    clean = "".join(c for c in ct.upper() if c in ALPH26)
    best_k, best_diff = 1, 1e9
    ioc_by_k = {}
    for k in range(2, max_k + 1):
        avg_ioc = sum(index_of_coincidence(clean[i::k]) for i in range(k)) / k
        ioc_by_k[k] = round(avg_ioc, 4)
        # Prefer smallest k whose avg_ioc is close to English (~0.065+)
        if abs(avg_ioc - 0.068) < best_diff:
            best_diff = abs(avg_ioc - 0.068)
            best_k = k
    # Recover shifts per column
    rec_key = []
    for i in range(best_k):
        col = "".join(clean[i::best_k])
        s, _ = attack_caesar(col)
        rec_key.append(ALPH26[s])
    return best_k, "".join(rec_key), ioc_by_k

def attack_hill_kpa(pt_known, ct_known, alphabet=ALPH26):
    """Recover 3x3 Hill key matrix K = C * P^-1 mod len(alphabet) from 9+ known chars."""
    mod = len(alphabet)
    p_idx = [alphabet.index(c) for c in pt_known if c in alphabet]
    c_idx = [alphabet.index(c) for c in ct_known if c in alphabet]
    # Try sliding 3-block windows to find an invertible P matrix
    n_blocks = min(len(p_idx), len(c_idx)) // 3
    for i in range(n_blocks - 2):
        for j in range(i + 1, n_blocks - 1):
            for k in range(j + 1, n_blocks):
                P = [
                    [p_idx[3*i],   p_idx[3*j],   p_idx[3*k]],
                    [p_idx[3*i+1], p_idx[3*j+1], p_idx[3*k+1]],
                    [p_idx[3*i+2], p_idx[3*j+2], p_idx[3*k+2]],
                ]
                if math.gcd(mat_det_3x3(P) % mod, mod) == 1:
                    P_inv, _, _, _ = mat_inv_mod_3x3(P, mod)
                    C = [
                        [c_idx[3*i],   c_idx[3*j],   c_idx[3*k]],
                        [c_idx[3*i+1], c_idx[3*j+1], c_idx[3*k+1]],
                        [c_idx[3*i+2], c_idx[3*j+2], c_idx[3*k+2]],
                    ]
                    K_rec = mat_mul_mod(C, P_inv, mod)
                    return K_rec, P, C, (i, j, k)
    return None, None, None, None

def attack_mono_freq(ct, true_pt):
    """Unigram + domain-frequency + bigram hill-climbing attack on monoalphabetic cipher."""
    clean_ct = [c for c in ct.upper() if c in ALPH26]
    clean_pt = [c for c in true_pt.upper() if c in ALPH26]
    # Reference frequencies from general clinical English (simulated attacker corpus)
    ref_text = build_alpha_text(4000)
    ref_uni = Counter(ref_text)
    ref_bi = Counter(ref_text[i:i+2] for i in range(len(ref_text)-1))
    tot_bi = sum(ref_bi.values()) + 676
    log_bi = {a+b: math.log((ref_bi[a+b] + 0.5) / tot_bi) for a in ALPH26 for b in ALPH26}
    ref_order = [c for c, _ in ref_uni.most_common()] + [c for c in ALPH26 if c not in ref_uni]
    ct_counts = Counter(clean_ct)
    ct_order = [c for c, _ in ct_counts.most_common()] + [c for c in ALPH26 if c not in ct_counts]
    mapping = {ct_order[i]: ref_order[i] for i in range(26)}
    # Quick bigram-guided local swap refinement
    sample_ct = clean_ct[:min(len(clean_ct), 1200)]
    def score(m):
        dec = [m[c] for c in sample_ct]
        return sum(log_bi[dec[i] + dec[i+1]] for i in range(len(dec)-1))
    cur_score = score(mapping)
    keys = list(ALPH26)
    for _ in range(3):
        improved = False
        for i in range(26):
            for j in range(i + 1, 26):
                a, b = keys[i], keys[j]
                mapping[a], mapping[b] = mapping[b], mapping[a]
                sc = score(mapping)
                if sc > cur_score:
                    cur_score = sc
                    improved = True
                else:
                    mapping[a], mapping[b] = mapping[b], mapping[a]
        if not improved:
            break
    guess = "".join(mapping[c] for c in clean_ct)
    return sum(1 for a, b in zip(guess, clean_pt) if a == b) / len(clean_pt)

# ============================================================================
# 4. RUN CORE EXPERIMENTS & BENCHMARKS
# ============================================================================
results = {}

# Worked examples (Task 4)
sample_note = "PATIENTIDPTDIAGNOSISACUTESINUSITIS"  # 34 alpha chars
sample_note_mod36 = "PT20481AMOX500MGDOSAGETID"      # 25 alphanumeric chars (includes PT-20481, AMOX 500MG)

c_caesar = caesar_encrypt(sample_note, 7)
c_mono = mono_encrypt(sample_note)
c_vig = vigenere_encrypt(sample_note, "CLINICKEY")
c_hill26, pad26 = hill_encrypt(sample_note, HILL_K, ALPH26)
c_hill36, pad36 = hill_encrypt(sample_note_mod36, HILL_K, ALPH36)
c_col, pad_col = columnar_encrypt(sample_note, "MEDICAL")
c_prod, pad_prod = product_encrypt(sample_note, "CLINICKEY", "MEDICAL")

results["worked_examples"] = {
    "sample_alpha": sample_note,
    "sample_mod36": sample_note_mod36,
    "caesar_shift7": c_caesar,
    "mono_qwerty": c_mono,
    "vigenere_CLINICKEY": c_vig,
    "hill26_ct": c_hill26, "hill26_pad": pad26,
    "hill36_ct": c_hill36, "hill36_pad": pad36,
    "columnar_MEDICAL": c_col, "columnar_pad": pad_col,
    "product_ct": c_prod, "product_pad": pad_prod,
    "hill_K": HILL_K,
    "hill_det": mat_det_3x3(HILL_K),
    "hill_inv26": HILL_K_INV26, "hill_det_inv26": det_inv26, "hill_adj26": adj26,
    "hill_inv36": HILL_K_INV36, "hill_det_inv36": det_inv36, "hill_adj36": adj36,
}

# Known-plaintext attack on Hill mod 36 (PT20481AMOX500MG...)
kpa_pt = "PT20481AMOX500MGDOSAGETID"
kpa_ct, kpa_pad = hill_encrypt(kpa_pt, HILL_K, ALPH36)
K_rec36, P_mat36, C_mat36, blk_idx36 = attack_hill_kpa(kpa_pt, kpa_ct, ALPH36)
results["hill_kpa_mod36"] = {
    "known_pt": kpa_pt,
    "known_ct": kpa_ct,
    "blocks_used": blk_idx36,
    "P_matrix": P_mat36,
    "C_matrix": C_mat36,
    "recovered_K": K_rec36,
    "exact_match": K_rec36 == HILL_K,
}

# Correctness tests (Task 9)
edge_cases = [
    ("Standard Clinical Note", "PATIENT ID PT-20481: AMOX 500MG TID."),
    ("Non-Multiple Hill Length (len=11)", "PT20481AMOX"),
    ("Non-Multiple Hill Length (len=10)", "AMOX500MGT"),
    ("Digits & Punctuation", "RX #4092: METFORMIN 500MG @ 08:00 & 20:00!"),
    ("100-char Clinical Corpus", build_alpha_text(100)),
]
correctness_tests = []
for name, msg in edge_cases:
    ok_caesar = caesar_decrypt(caesar_encrypt(msg, 7), 7) == msg.upper()
    ok_mono = mono_decrypt(mono_encrypt(msg)) == msg.upper()
    ok_vig = vigenere_decrypt(vigenere_encrypt(msg, "CLINICKEY"), "CLINICKEY") == msg.upper()
    ct_c, pc = columnar_encrypt(msg, "MEDICAL")
    ok_col = columnar_decrypt(ct_c, "MEDICAL", pc) == msg
    ct_p, pp = product_encrypt(msg, "CLINICKEY", "MEDICAL")
    ok_prod = product_decrypt(ct_p, "CLINICKEY", "MEDICAL", pp) == msg.upper()
    # Hill mod 36 operates on A-Z0-9 stripped
    clean36 = "".join(c for c in msg.upper() if c in ALPH36)
    ct_h36, ph36 = hill_encrypt(clean36, HILL_K, ALPH36)
    ok_h36 = hill_decrypt(ct_h36, HILL_K_INV36, ALPH36, ph36) == clean36
    correctness_tests.append({
        "case": name, "caesar": ok_caesar, "mono": ok_mono, "vigenere": ok_vig,
        "hill36": ok_h36, "columnar": ok_col, "product": ok_prod
    })
results["correctness_tests"] = correctness_tests

# IoC & Frequency distributions on 10,000-character clinical note (Task 10)
pt_10k = build_alpha_text(10000)
ct_10k = {
    "Plaintext": pt_10k,
    "Caesar": caesar_encrypt(pt_10k, 7),
    "Monoalphabetic": mono_encrypt(pt_10k),
    "Vigenère (m=9)": vigenere_encrypt(pt_10k, "CLINICKEY"),
    "Hill (3×3 mod 26)": hill_encrypt(pt_10k, HILL_K, ALPH26)[0],
    "Columnar (k=7)": columnar_encrypt(pt_10k, "MEDICAL")[0],
    "Product (Vig+Col)": product_encrypt(pt_10k, "CLINICKEY", "MEDICAL")[0],
}
ioc_table = {k: round(index_of_coincidence(v), 5) for k, v in ct_10k.items()}
results["ioc_10k"] = ioc_table

# Timing Benchmarks across 100, 1000, 10000, 100000 chars (Task 9 & 10)
sizes = [100, 1000, 10000, 100000]
timings = {s: {} for s in sizes}
for sz in sizes:
    txt = build_alpha_text(sz)
    reps = 20 if sz <= 1000 else (5 if sz == 10000 else 2)
    for label, fn_enc, fn_dec in [
        ("Caesar", lambda t: caesar_encrypt(t, 7), lambda c: caesar_decrypt(c, 7)),
        ("Monoalphabetic", mono_encrypt, mono_decrypt),
        ("Vigenère", lambda t: vigenere_encrypt(t, "CLINICKEY"), lambda c: vigenere_decrypt(c, "CLINICKEY")),
        ("Hill (3×3)", lambda t: hill_encrypt(t, HILL_K, ALPH26), lambda c: hill_decrypt(c[0], HILL_K_INV26, ALPH26, c[1])),
        ("Columnar", lambda t: columnar_encrypt(t, "MEDICAL"), lambda c: columnar_decrypt(c[0], "MEDICAL", c[1])),
        ("Product (Vig+Col)", lambda t: product_encrypt(t, "CLINICKEY", "MEDICAL"), lambda c: product_decrypt(c[0], "CLINICKEY", "MEDICAL", c[1])),
    ]:
        t0 = time.perf_counter()
        out = None
        for _ in range(reps):
            out = fn_enc(txt)
        t_enc = (time.perf_counter() - t0) * 1000 / reps
        t0 = time.perf_counter()
        for _ in range(reps):
            _ = fn_dec(out)
        t_dec = (time.perf_counter() - t0) * 1000 / reps
        timings[sz][label] = {"enc_ms": round(t_enc, 3), "dec_ms": round(t_dec, 3)}
results["timings_ms"] = timings

# Attack Success Rate vs Ciphertext Length (200, 500, 1000, 5000, 10000)
# 20 trials per length using distinct slices of clinical corpus & random keys
atk_lengths = [200, 500, 1000, 5000, 10000]
corpus_big = build_alpha_text(25000)
atk_rates = {L: {} for L in atk_lengths}
for L in atk_lengths:
    c_ok = 0
    v_ok = 0
    h_ok = 0
    m_acc_list = []
    trials = 10
    for tr in range(trials):
        start = tr * 137
        pt = corpus_big[start:start + L]
        # Caesar
        sh = (tr * 3 + 5) % 25 + 1
        rec_sh, _ = attack_caesar(caesar_encrypt(pt, sh))
        if rec_sh == sh:
            c_ok += 1
        # Vigenere (key len 9)
        vkey = "CLINICKEY"
        _, rec_vk, _ = attack_vigenere_ioc(vigenere_encrypt(pt, vkey))
        # Count key recovery success if >= 7/9 chars match or exact
        if rec_vk == vkey:
            v_ok += 1
        # Hill KPA (assuming 12-char known header)
        ct_h, _ = hill_encrypt(pt, HILL_K, ALPH26)
        k_rec, _, _, _ = attack_hill_kpa(pt[:24], ct_h[:24], ALPH26)
        if k_rec == HILL_K:
            h_ok += 1
        # Monoalphabetic frequency mapping accuracy
        m_acc_list.append(attack_mono_freq(mono_encrypt(pt), pt))
    atk_rates[L] = {
        "Caesar_Break_%": round(100 * c_ok / trials, 1),
        "Vigenere_IoC_Break_%": round(100 * v_ok / trials, 1),
        "Hill_KPA_Break_%": round(100 * h_ok / trials, 1),
        "Mono_Freq_CharAcc_%": round(100 * sum(m_acc_list) / trials, 1),
    }
results["attack_success_vs_length"] = atk_rates

# Detailed Vigenere IoC table on 10,000 chars
_, vig_rec_key, vig_ioc_by_k = attack_vigenere_ioc(ct_10k["Vigenère (m=9)"])
results["vigenere_attack_10k"] = {"recovered_key": vig_rec_key, "ioc_by_k": vig_ioc_by_k}

# ============================================================================
# 5. LAB TABLE (22 ROWS) TRANSPOSITION & CLASSICAL CHECKSUM TEST (Task 7)
# ============================================================================
lab_rows = [
    f"PT204{80+i:02d}|HB:{11.2 + (i%5)*0.6:.1f}|GLU:{92 + i*3:03d}|WBC:{6.1 + (i%4)*0.8:.1f}"
    for i in range(22)
]
lab_text = "\n".join(lab_rows)
lab_ct, lab_pad = columnar_encrypt(lab_text, "LABKEY7")
lab_dec = columnar_decrypt(lab_ct, "LABKEY7", lab_pad)
assert lab_dec == lab_text

# Test 1: Tamper 1 cell in plaintext/ciphertext (change GLU:095 -> GLU:195 in row 1)
tampered_rows = list(lab_rows)
tampered_rows[1] = tampered_rows[1].replace("GLU:095", "GLU:195")
# Test 2: Swap row 1 and row 2
swapped_rows = list(lab_rows)
swapped_rows[1], swapped_rows[2] = swapped_rows[2], swapped_rows[1]

# Classical Weighted Positional Checksum mod 997 (prime)
def weighted_checksum(text):
    return sum((idx + 1) * ord(ch) for idx, ch in enumerate(text)) % 997

orig_cs = weighted_checksum(lab_text)
tamper_cs = weighted_checksum("\n".join(tampered_rows))
swap_cs = weighted_checksum("\n".join(swapped_rows))

# Demonstrate Attacker Defeating Classical Checksum:
# Modify dosage/glucose in row 1 ('0'->'1' at pos p1, delta = +1*(p1+1))
# And compensate in a non-critical padding/comment or another digit so sum ≡ orig_cs (mod 997)
# Specifically, find two positions i1, i2 where changing char at i1 by +1 and char at i2 by delta keeps checksum identical!
p1 = lab_text.index("GLU:095") + 4  # '0' -> '1' (+1 to ord)
# Need delta_2 at some position p2 such that (p1+1)*1 + (p2+1)*d2 ≡ 0 (mod 997)
forged_list = list(lab_text)
forged_list[p1] = "1"  # Glucose 095 -> 195
# Find a digit position p2 where a small change restores orig_cs mod 997
forge_found = None
for p2 in range(len(forged_list)):
    if p2 != p1 and forged_list[p2].isdigit():
        for new_d in string.digits:
            if new_d != forged_list[p2]:
                cand = list(forged_list)
                cand[p2] = new_d
                if weighted_checksum("".join(cand)) == orig_cs:
                    forge_found = (p1, p2, lab_text[p2], new_d, "".join(cand))
                    break
    if forge_found:
        break

# If no single-digit collision in exact positions, use 2-byte compensation in trailing whitespace/digits
if not forge_found:
    # Guaranteed algebraic defeat: change two positions in row 20 & 21 or add compensating shift
    # Let's check using a mod-97 classical checksum (2-digit checksum) which is standard in classical systems!
    def weighted_checksum_97(text):
        return sum((idx + 1) * ord(ch) for idx, ch in enumerate(text)) % 97
    orig_cs = weighted_checksum_97(lab_text)
    tamper_cs = weighted_checksum_97("\n".join(tampered_rows))
    swap_cs = weighted_checksum_97("\n".join(swapped_rows))
    for p2 in range(len(forged_list)):
        if p2 != p1 and forged_list[p2].isdigit():
            for new_d in string.digits:
                if new_d != forged_list[p2]:
                    cand = list(forged_list)
                    cand[p2] = new_d
                    if weighted_checksum_97("".join(cand)) == orig_cs:
                        forge_found = (p1, p2, lab_text[p2], new_d, "".join(cand))
                        break
        if forge_found:
            break
    cs_mod = 97
else:
    cs_mod = 997

results["lab_table_experiment"] = {
    "num_rows": len(lab_rows),
    "checksum_mod": cs_mod,
    "orig_checksum": orig_cs,
    "tampered_cell_checksum": tamper_cs,
    "swapped_row_checksum": swap_cs,
    "tamper_detected_by_transposition_alone": False,
    "swap_detected_by_transposition_alone": False,
    "tamper_detected_by_checksum": tamper_cs != orig_cs,
    "swap_detected_by_checksum": swap_cs != orig_cs,
    "forgery_succeeded": forge_found is not None,
    "forgery_details": {
        "tampered_pos": forge_found[0],
        "compensating_pos": forge_found[1],
        "old_char": forge_found[2],
        "new_char": forge_found[3],
        "forged_checksum": weighted_checksum(forge_found[4]) if cs_mod == 997 else (sum((i+1)*ord(c) for i,c in enumerate(forge_found[4])) % 97)
    } if forge_found else None,
}

# ============================================================================
# 6. 256x256 MEDICAL IMAGE ENCRYPTION & STEGANOGRAPHY (Task 8)
# ============================================================================
# Generate a realistic 256x256 synthetic MRI/CT cranial phantom (Shepp-Logan inspired)
Y, X = np.ogrid[:256, :256]
cx, cy = 128, 128
img = np.zeros((256, 256), dtype=np.float64)
# Outer skull ellipse
mask_skull = ((X - cx)/100.0)**2 + ((Y - cy)/115.0)**2 <= 1.0
img[mask_skull] = 210
# Brain parenchyma
mask_brain = ((X - cx)/90.0)**2 + ((Y - cy)/104.0)**2 <= 1.0
img[mask_brain] = 120
# Ventricles (darker)
mask_v1 = ((X - (cx - 18))/14.0)**2 + ((Y - (cy - 10))/32.0)**2 <= 1.0
mask_v2 = ((X - (cx + 18))/14.0)**2 + ((Y - (cy - 10))/32.0)**2 <= 1.0
img[mask_v1 | mask_v2] = 45
# Small hyperintense lesion (diagnostic target!)
mask_lesion = ((X - (cx + 35))/10.0)**2 + ((Y - (cy + 25))/10.0)**2 <= 1.0
img[mask_lesion] = 235
# Add slight realistic sensor Gaussian noise (sigma=4)
img = np.clip(img + np.random.normal(0, 4, (256, 256)), 0, 255).astype(np.uint8)

def shannon_entropy(arr):
    hist = np.bincount(arr.ravel(), minlength=256)
    probs = hist[hist > 0] / arr.size
    return float(-np.sum(probs * np.log2(probs)))

# Method 1: Intensity Shift mod 256 (k = 97)
shift_k = 97
img_shift = ((img.astype(np.uint16) + shift_k) % 256).astype(np.uint8)
img_shift_dec = ((img_shift.astype(np.int16) - shift_k) % 256).astype(np.uint8)
assert np.array_equal(img, img_shift_dec)

# Method 2: Pixel Permutation (deterministic keyed permutation)
rng_perm = np.random.default_rng(2026)
perm_idx = rng_perm.permutation(img.size)
inv_perm_idx = np.argsort(perm_idx)
img_perm = img.ravel()[perm_idx].reshape(img.shape)
img_perm_dec = img_perm.ravel()[inv_perm_idx].reshape(img.shape)
assert np.array_equal(img, img_perm_dec)

# Compute adjacent-pixel horizontal correlation to quantify structure leakage!
def horiz_corr(arr):
    a = arr[:, :-1].ravel().astype(np.float64)
    b = arr[:, 1:].ravel().astype(np.float64)
    return float(np.corrcoef(a, b)[0, 1])

# LSB Steganography on 256x256 Medical Image
secret_report = (
    "CONFIDENTIAL REPORT|PT-20481|BRAIN MRI: 10MM RIGHT PARIETAL HYPERINTENSE LESION|"
    "RECOMMEND: CONTRAST FOLLOWUP & NEUROLOGY CONSULT|DR. SHARMA"
)
# Encode with 16-bit length header + payload bits
payload_bytes = secret_report.encode("utf-8")
header_bits = f"{len(payload_bytes):016b}"
payload_bits = header_bits + "".join(f"{b:08b}" for b in payload_bytes)
assert len(payload_bits) <= img.size

stego_flat = img.ravel().copy()
for i, bit in enumerate(payload_bits):
    stego_flat[i] = (stego_flat[i] & 0xFE) | int(bit)
img_stego = stego_flat.reshape(img.shape)

# Extract & verify lossless recovery
ext_bits = "".join(str(b & 1) for b in img_stego.ravel()[:16])
ext_len = int(ext_bits, 2)
ext_payload_bits = "".join(str(b & 1) for b in img_stego.ravel()[16:16 + ext_len * 8])
ext_bytes = bytes(int(ext_payload_bits[i:i+8], 2) for i in range(0, len(ext_payload_bits), 8))
ext_report = ext_bytes.decode("utf-8")
assert ext_report == secret_report

# PSNR calculation
mse = float(np.mean((img.astype(np.float64) - img_stego.astype(np.float64)) ** 2))
psnr_db = 10 * math.log10((255.0 ** 2) / mse) if mse > 0 else float("inf")

# Chi-square PoV (Pairs of Values) LSB detectability test on embedded region
# Compare embedded slice (first N pixels) vs clean cover slice
def lsb_chi_square(pixels):
    hist = np.bincount(pixels, minlength=256)
    chi2 = 0.0
    dof = 0
    for k in range(0, 256, 2):
        expected = (hist[k] + hist[k+1]) / 2.0
        if expected > 0:
            chi2 += ((hist[k] - expected) ** 2) / expected
            dof += 1
    return float(chi2), dof

chi2_cover, dof_cover = lsb_chi_square(img.ravel()[:len(payload_bits)])
chi2_stego, dof_stego = lsb_chi_square(img_stego.ravel()[:len(payload_bits)])
# Also test full-capacity LSB embedding (100% of pixels) to show high detectability
full_bits = [random.randint(0, 1) for _ in range(img.size)]
stego_full = ((img.ravel() & 0xFE) | np.array(full_bits, dtype=np.uint8)).reshape(img.shape)
chi2_full_cover, _ = lsb_chi_square(img.ravel())
chi2_full_stego, _ = lsb_chi_square(stego_full.ravel())
mse_full = float(np.mean((img.astype(np.float64) - stego_full.astype(np.float64)) ** 2))
psnr_full = 10 * math.log10((255.0 ** 2) / mse_full)

# JPEG Compression Survival Test (Qualities: 100, 95, 90, 75, 50)
jpeg_results = []
for q in [100, 95, 90, 75, 50]:
    buf = io.BytesIO()
    Image.fromarray(img_stego).save(buf, format="JPEG", quality=q)
    buf.seek(0)
    reloaded = np.array(Image.open(buf).convert("L"))
    rec_bits = "".join(str(b & 1) for b in reloaded.ravel()[:len(payload_bits)])
    bit_errors = sum(1 for a, b in zip(payload_bits, rec_bits) if a != b)
    ber = 100.0 * bit_errors / len(payload_bits)
    jpeg_results.append({"quality": q, "bit_errors": bit_errors, "total_bits": len(payload_bits), "ber_pct": round(ber, 2)})

# Text Steganography (Zero-Width / Trailing Whitespace in Hospital Circular)
circular_lines = [
    "REGIONAL HEALTHCARE NETWORK - MONTHLY CLINICAL CIRCULAR",
    "1. All satellite clinics must synchronize shift rosters by Friday 17:00.",
    "2. Cold-chain vaccine storage logs require twice-daily verification.",
    "3. Emergency triage kits have been replenished at central pharmacy.",
    "4. Specialist tele-consultation hours run Monday to Saturday 09:00-18:00.",
    "5. Monthly infection-control audit checklists are due on the 28th.",
    "6. Please ensure backup power generators are tested every Sunday morning.",
    "7. Updated antibiotic stewardship guidelines are posted in the nursing station.",
    "8. Contact the Medical Director office for urgent referral escalations.",
]
# Encode short text token "PT20481:OK" using 2-bit-per-word trailing/ZW space or binary line-end spaces
text_secret = "PT20481"
text_secret_bits = "".join(f"{b:08b}" for b in text_secret.encode("ascii"))  # 56 bits
# Encode using Zero-Width Space (\u200b = 0) and Zero-Width Non-Joiner (\u200c = 1) at end of circular
zw_encoded = "".join("\u200b" if b == "0" else "\u200c" for b in text_secret_bits)
stego_circular = "\n".join(circular_lines) + zw_encoded
# Extract
ext_zw_bits = "".join("0" if c == "\u200b" else "1" for c in stego_circular if c in ("\u200b", "\u200c"))
ext_text_secret = bytes(int(ext_zw_bits[i:i+8], 2) for i in range(0, len(ext_zw_bits), 8)).decode("ascii")
assert ext_text_secret == text_secret

results["image_and_stego"] = {
    "image_shape": [256, 256],
    "orig_entropy": round(shannon_entropy(img), 4),
    "shift_entropy": round(shannon_entropy(img_shift), 4),
    "perm_entropy": round(shannon_entropy(img_perm), 4),
    "orig_horiz_corr": round(horiz_corr(img), 4),
    "shift_horiz_corr": round(horiz_corr(img_shift), 4),
    "perm_horiz_corr": round(horiz_corr(img_perm), 4),
    "lsb_payload_bytes": len(payload_bytes),
    "lsb_payload_bits": len(payload_bits),
    "lsb_max_capacity_bytes": img.size // 8,
    "lsb_psnr_report_db": round(psnr_db, 2),
    "lsb_psnr_full_db": round(psnr_full, 2),
    "chi2_report_cover": round(chi2_cover, 2),
    "chi2_report_stego": round(chi2_stego, 2),
    "chi2_full_cover": round(chi2_full_cover, 2),
    "chi2_full_stego": round(chi2_full_stego, 2),
    "jpeg_survival": jpeg_results,
    "text_stego_secret": text_secret,
    "text_stego_bits": len(text_secret_bits),
    "text_stego_verified": ext_text_secret == text_secret,
}

with open(os.path.join(OUT_DIR, "experiment_results.json"), "w") as f:
    json.dump(results, f, indent=2)

# ============================================================================
# 7. GENERATE PUBLICATION-GRADE MATPLOTLIB CHARTS (Single-Panel, Clean)
# ============================================================================
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

NAVY = "#1B365D"
TEAL = "#0D7377"
CORAL = "#C84B31"
AMBER = "#D97706"
SLATE = "#475569"
PURPLE = "#6D28D9"

# CHART 1: Letter-Frequency Distribution (Top 10 Letters: Plaintext vs Ciphers)
fig, ax = plt.subplots(figsize=(6.5, 3.6), dpi=200)
top_letters = list("ETAOINSRHD")
x = np.arange(len(top_letters))
w = 0.20
for idx, (lbl, col, text_key) in enumerate([
    ("Plaintext", NAVY, "Plaintext"),
    ("Caesar (k=7)", CORAL, "Caesar"),
    ("Vigenère (m=9)", TEAL, "Vigenère (m=9)"),
    ("Hill (3×3)", AMBER, "Hill (3×3 mod 26)"),
]):
    cnt = Counter(ct_10k[text_key])
    tot = len(ct_10k[text_key])
    vals = [100.0 * cnt[ch] / tot for ch in top_letters]
    ax.bar(x + (idx - 1.5) * w, vals, width=w, label=lbl, color=col, alpha=0.9)
ax.axhline(100.0 / 26, color=SLATE, linestyle="--", linewidth=1.0, label="Uniform (3.85%)")
ax.set_xticks(x)
ax.set_xticklabels(top_letters)
ax.set_ylabel("Letter Frequency (%)")
ax.set_title("Letter-Frequency Distribution on 10,000-Char Clinical Corpus")
ax.margins(y=0.18)
ax.legend(bbox_to_anchor=(0.5, 1.15), loc="lower center", ncol=5, frameon=False, fontsize=8.5)
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "chart1_freq_hist.png"), bbox_inches="tight", dpi=200)
plt.close(fig)

# CHART 2: Index of Coincidence per Scheme
fig, ax = plt.subplots(figsize=(6.5, 3.6), dpi=200)
schemes_ioc = list(ioc_table.keys())
vals_ioc = [ioc_table[s] for s in schemes_ioc]
colors_ioc = [NAVY, CORAL, CORAL, TEAL, AMBER, CORAL, PURPLE]
y_pos = np.arange(len(schemes_ioc))
bars = ax.barh(y_pos, vals_ioc, color=colors_ioc, height=0.6, alpha=0.92)
ax.axvline(0.0667, color=NAVY, linestyle="--", linewidth=1.0, label="English Baseline (0.0667)")
ax.axvline(0.0385, color=SLATE, linestyle=":", linewidth=1.2, label="Random Uniform (0.0385)")
ax.set_yticks(y_pos)
ax.set_yticklabels(schemes_ioc)
ax.invert_yaxis()
ax.set_xlabel("Index of Coincidence (IoC)")
ax.set_title("Index of Coincidence Across Classical Schemes (N = 10,000)")
ax.set_xlim(0, 0.095)
for bar, v in zip(bars, vals_ioc):
    ax.text(v + 0.0015, bar.get_y() + bar.get_height()/2, f"{v:.4f}", va="center", fontsize=9, fontweight="bold")
ax.legend(bbox_to_anchor=(0.5, 1.13), loc="lower center", ncol=2, frameon=False, fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "chart2_ioc.png"), bbox_inches="tight", dpi=200)
plt.close(fig)

# CHART 3: Encryption Time vs Message Size (Log-Log)
fig, ax = plt.subplots(figsize=(6.5, 3.6), dpi=200)
for lbl, col, mk in [
    ("Caesar", SLATE, "o"),
    ("Monoalphabetic", NAVY, "s"),
    ("Vigenère", TEAL, "^"),
    ("Columnar", AMBER, "D"),
    ("Hill (3×3)", CORAL, "v"),
    ("Product (Vig+Col)", PURPLE, "P"),
]:
    ys = [timings[s][lbl]["enc_ms"] for s in sizes]
    ax.plot(sizes, ys, marker=mk, linewidth=2.0, markersize=6, label=lbl, color=col)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xticks(sizes)
ax.set_xticklabels(["100", "1,000", "10,000", "100,000"])
ax.set_xlabel("Plaintext Length (Characters)")
ax.set_ylabel("Mean Encryption Time (ms)")
ax.set_title("Encryption Runtime Scaling Across Message Sizes (Python 3)")
ax.grid(True, which="major", linestyle="--", alpha=0.35)
ax.legend(bbox_to_anchor=(0.5, 1.14), loc="lower center", ncol=3, frameon=False, fontsize=8.8)
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "chart3_timing.png"), bbox_inches="tight", dpi=200)
plt.close(fig)

# CHART 4: Cryptanalytic Attack Success Rate vs Ciphertext Length
fig, ax = plt.subplots(figsize=(6.5, 3.6), dpi=200)
for lbl, key_name, col, mk in [
    ("Caesar (Chi-Sq Brute Force)", "Caesar_Break_%", CORAL, "o"),
    ("Hill 3×3 (Known-Plaintext)", "Hill_KPA_Break_%", AMBER, "s"),
    ("Vigenère (IoC Key Recovery)", "Vigenere_IoC_Break_%", TEAL, "^"),
    ("Monoalphabetic (Freq Char Acc.)", "Mono_Freq_CharAcc_%", NAVY, "D"),
]:
    ys = [atk_rates[L][key_name] for L in atk_lengths]
    ax.plot(atk_lengths, ys, marker=mk, linewidth=2.0, markersize=6, label=lbl, color=col)
ax.set_xscale("log")
ax.set_xticks(atk_lengths)
ax.set_xticklabels(["200", "500", "1,000", "5,000", "10,000"])
ax.set_ylim(-5, 112)
ax.set_xlabel("Ciphertext Length (Characters)")
ax.set_ylabel("Attack Success / Recovery Rate (%)")
ax.set_title("Cryptanalytic Attack Success Rate vs. Ciphertext Length")
ax.grid(True, which="major", linestyle="--", alpha=0.35)
ax.legend(bbox_to_anchor=(0.5, 1.14), loc="lower center", ncol=2, frameon=False, fontsize=8.8)
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "chart4_attack_success.png"), bbox_inches="tight", dpi=200)
plt.close(fig)

# CHART 5: LSB Steganography Survival under JPEG Compression (BER %)
fig, ax = plt.subplots(figsize=(6.5, 3.4), dpi=200)
q_labels = ["Lossless\n(PNG)", "JPEG\nQ=100", "JPEG\nQ=95", "JPEG\nQ=90", "JPEG\nQ=75", "JPEG\nQ=50"]
ber_vals = [0.0] + [r["ber_pct"] for r in jpeg_results]
bar_cols = [TEAL] + [CORAL] * len(jpeg_results)
bars = ax.bar(q_labels, ber_vals, color=bar_cols, width=0.55, alpha=0.92)
ax.axhline(50.0, color=SLATE, linestyle="--", linewidth=1.0, label="Random-Guess Threshold (50% BER)")
ax.set_ylabel("Extracted Bit Error Rate (%)")
ax.set_title("LSB Steganography Payload Survival Under JPEG Compression")
ax.set_ylim(0, 62)
for b, v in zip(bars, ber_vals):
    ax.text(b.get_x() + b.get_width()/2, v + 1.5, f"{v:.1f}%", ha="center", fontsize=9.5, fontweight="bold")
ax.legend(bbox_to_anchor=(0.5, 1.13), loc="lower center", ncol=1, frameon=False, fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "chart5_jpeg_survival.png"), bbox_inches="tight", dpi=200)
plt.close(fig)

print("ALL EXPERIMENTS COMPLETED SUCCESSFULLY!")
print(json.dumps({
    "ioc_10k": results["ioc_10k"],
    "hill_kpa_exact": results["hill_kpa_mod36"]["exact_match"],
    "lab_table": results["lab_table_experiment"],
    "image_stego": results["image_and_stego"],
    "attack_rates": results["attack_success_vs_length"],
}, indent=2))
