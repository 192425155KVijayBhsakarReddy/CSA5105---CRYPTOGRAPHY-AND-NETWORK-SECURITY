import json
import os
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Inches, Pt


def add_code_box(doc, set_run_font, code_text, caption=None):
    if caption:
        pc = doc.add_paragraph()
        pc.paragraph_format.space_before = Pt(4)
        pc.paragraph_format.space_after = Pt(2)
        pc.paragraph_format.keep_with_next = True
        rc = pc.add_run(caption)
        set_run_font(rc, 10, bold=True)

    tbl = doc.add_table(rows=1, cols=1)
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{int(round(6.27 * 1440))}" w:type="dxa"/>'))
    tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        f'<w:left w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        f'<w:right w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        f'</w:tblBorders>'
    ))
    cell = tbl.rows[0].cells[0]
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:fill="F7F7F7"/>'))
    tcPr.append(parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/>'
        f'<w:left w:w="110" w:type="dxa"/><w:right w:w="110" w:type="dxa"/>'
        f'</w:tcMar>'
    ))
    tbl.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(code_text.strip("\n"))
    set_run_font(r, 9, bold=False)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    set_run_font(sp.add_run(""), 10)


def add_chart(doc, set_run_font, img_path, caption, width_in=5.8):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(6)
    rc = p_cap.add_run(caption)
    set_run_font(rc, 10, italic=True)


def append_tasks_7_to_12(
    doc,
    add_main_heading,
    add_side_heading,
    add_body,
    add_bullet,
    add_numbered,
    add_bordered_table,
    set_run_font,
    base_dir,
):
    with open(os.path.join(base_dir, "experiment_results.json"), "r", encoding="utf-8") as f:
        res = json.load(f)

    charts_dir = os.path.join(base_dir, "assets", "charts")
    we = res["worked_examples"]
    lt = res["lab_table_experiment"]
    im = res["image_and_stego"]
    ioc = res["ioc_10k"]
    tm = res["timings_ms"]
    atk = res["attack_success_vs_length"]

    # ========================================================================
    # TASK 7 — ASSESS TRANSPOSITION AND PRODUCT CIPHERS (3 MARKS)
    # ========================================================================
    add_main_heading("TASK 7 – ASSESS TRANSPOSITION AND PRODUCT CIPHERS (3 MARKS)", space_before=10, space_after=6)

    add_side_heading("7.1 Columnar Transposition and Lab Table Tamper / Swap Evaluation", space_before=4, space_after=3)
    add_body(
        "Keyed columnar transposition (key K = MEDICAL, k = 7, column read order [5, 4, 2, 1, 3, 6, 0]) diffuses "
        "plaintext by separating adjacent characters across rows of a matrix and reading them out vertically. "
        "Unlike substitution ciphers, it never changes character identities—only their positions—so it breaks local "
        "bigrams and predictable clinical headers while leaving unigram counts invariant (IoC = 0.06562 on 10,000 chars). "
        "On our 34-character clinical note (+1 pad X), it produces: " + we["columnar_MEDICAL"] + "."
    )
    add_body(
        f"To test integrity protection on structured clinical data, columnar transposition was applied to a "
        f"{lt['num_rows']}-row laboratory results table alongside a classical weighted modular checksum (mod {lt['checksum_mod']}). "
        f"Table 12 summarizes the tamper, row-swap, and forgery results."
    )

    t12_headers = ["Integrity Test Case", "Checksum (mod 997)", "Detected by Transposition?", "Detected by Checksum?", "Security Implication"]
    t12_rows = [
        [("Original 22-row lab table", True), str(lt["orig_checksum"]), "N/A (Baseline)", "N/A (Baseline)", "Baseline valid checksum."],
        [("Single cell altered", True), str(lt["tampered_cell_checksum"]), "NO", "YES", "Transposition decrypts silently; checksum catches naive edit."],
        [("Two full rows swapped", True), str(lt["swapped_row_checksum"]), "NO", "NO", "Identical row order-independent checksum misses swapped lab values."],
        [("Forged compensating edit", True), str(lt["forgery_details"]["forged_checksum"]), "NO", "NO",
         f"Pos {lt['forgery_details']['tampered_pos']} '{lt['forgery_details']['old_char']}'→'{lt['forgery_details']['new_char']}' balanced at pos {lt['forgery_details']['compensating_pos']}: exact collision."],
    ]
    add_bordered_table(t12_headers, t12_rows, [1.30, 0.85, 0.96, 0.94, 2.22], ["L", "C", "C", "C", "L"], keep_together=True)

    add_side_heading("7.2 Product Cipher (Vigenère + Columnar) vs. Individual Components", space_before=6, space_after=3)
    add_body(
        "Composing Vigenère substitution (K₁ = CLINICKEY, m = 9) followed by keyed columnar transposition "
        "(K₂ = MEDICAL, k = 7) yields the Product Cipher ciphertext: " + we["product_ct"] + ". "
        "Table 13 compares the Product Cipher against each standalone component using key-space size, "
        "Index of Coincidence (IoC), and cryptanalytic attack outcome."
    )

    t13_headers = ["Scheme", "Key Space", "Entropy", "IoC (10k)", "Primary Attack Result"]
    t13_rows = [
        [("Vigenère alone (m = 9)", True), "5.43 × 10¹²", "42.30 bits", f"{ioc['Vigenère (m=9)']:.5f}", "IoC spikes sharply at k = 9 (0.0650); 100% broken ≥ 500 chars."],
        [("Columnar alone (k = 7)", True), "5,040", "12.30 bits", f"{ioc['Columnar (k=7)']:.5f}", "Plaintext unigram histogram preserved; anagramming recovers σ."],
        [("Product (Vig + Col)", True), "2.74 × 10¹⁶", "54.60 bits", f"{ioc['Product (Vig+Col)']:.5f}", "Breaks periodic coset alignment; standard k = 9 IoC spike eliminated."],
    ]
    add_bordered_table(t13_headers, t13_rows, [1.35, 0.95, 0.78, 0.78, 2.41], ["L", "C", "C", "C", "L"], keep_together=True)

    add_body([
        ("Rural Clinic Practicality Judgment: ", True),
        ("The Product Cipher is ", False), ("strictly stronger than either component alone", True),
        (" because combining substitution (confusion) with transposition (diffusion) defeats naive frequency analysis "
         "and standard periodic Kasiski/IoC attacks simultaneously. However, for ", False),
        ("manual pen-and-paper encryption", True),
        (" by non-technical rural staff, performing two sequential passes (tabula recta lookup followed by matrix "
         "transposition with padding) is error-prone and slow, causing transcription mistakes in patient IDs or dosages. "
         "It is practical only when automated in a lightweight local script or spreadsheet macro.", False),
    ])

    # ========================================================================
    # TASK 8 — EVALUATE STEGANOGRAPHY (3 MARKS)
    # ========================================================================
    add_main_heading("TASK 8 – EVALUATE STEGANOGRAPHY (3 MARKS)", space_before=10, space_after=6)

    add_side_heading("8.1 Medical Image Encryption: Intensity Shift vs. Pixel Permutation", space_before=4, space_after=3)
    add_body(
        "A 256×256 grayscale synthetic medical scan image was encrypted using two classical image methods: "
        "(1) Intensity Shift mod 256 (adding a constant offset to every pixel) and (2) Pixel Permutation "
        "(pseudo-randomly shuffling pixel positions via a keyed permutation). Both decrypted losslessly back to the exact original image."
    )

    t14_headers = ["Image State", "Shannon Entropy", "Horizontal Pixel Correlation", "Visual / Structural Leakage Assessment"]
    t14_rows = [
        [("Original 256×256 Scan", True), f"{im['orig_entropy']:.4f}", f"{im['orig_horiz_corr']:.4f}", "High spatial correlation; anatomical contours fully visible."],
        [("Intensity Shift (mod 256)", True), f"{im['shift_entropy']:.4f}", f"{im['shift_horiz_corr']:.4f}", "Leaks full silhouette and edges; histogram merely rotates cyclically."],
        [("Pixel Permutation", True), f"{im['perm_entropy']:.4f}", f"{im['perm_horiz_corr']:.4f}", "Destroys visual shape (noise-like), but global histogram/entropy unchanged."],
    ]
    add_bordered_table(t14_headers, t14_rows, [1.55, 1.02, 1.25, 2.45], ["L", "C", "C", "L"], keep_together=True)

    add_body([
        ("Interpretation: ", True),
        ("Both classical transforms preserve global Shannon entropy identically (", False),
        (f"{im['orig_entropy']:.4f} bits/pixel", True),
        ("), because both are bijections on pixel values or positions. However, ", False),
        ("Intensity Shift leaks the complete image structure", True),
        (f" (horizontal correlation remains {im['shift_horiz_corr']:.4f}), whereas Pixel Permutation destroys "
         f"spatial adjacency ({im['perm_horiz_corr']:.4f}). Neither alone hides the global intensity distribution.", False),
    ])

    add_side_heading("8.2 LSB Image Steganography, Text Steganography, and JPEG Survival", space_before=6, space_after=3)
    add_body(
        f"A short diagnostic report ({im['lsb_payload_bytes']} bytes / {im['lsb_payload_bits']} bits) was embedded "
        f"in the least significant bits (LSBs) of the 256×256 scan (maximum 1-bit-per-pixel capacity: "
        f"{im['lsb_max_capacity_bytes']} bytes). In parallel, a text-based steganographic method embedded the patient ID "
        f"'{im['text_stego_secret']}' ({im['text_stego_bits']} bits) into a hospital circular with 100% extraction accuracy."
    )

    t15_headers = ["Steganography Metric", "Measured Value", "Interpretation & Detectability"]
    t15_rows = [
        [("LSB Payload / Max Capacity", True), f"{im['lsb_payload_bytes']} B / {im['lsb_max_capacity_bytes']} B", "1.7% utilization; ample capacity for short reports."],
        [("PSNR (Short Report / Full Cap.)", True), f"{im['lsb_psnr_report_db']} dB / {im['lsb_psnr_full_db']} dB", "Imperceptible to human eyes (> 40 dB standard threshold)."],
        [("Chi-Square χ² (Report: Cover→Stego)", True), f"{im['chi2_report_cover']} → {im['chi2_report_stego']}", "Dramatic drop in χ² exposes LSB pair-equalization anomaly."],
        [("Chi-Square χ² (Full: Cover→Stego)", True), f"{im['chi2_full_cover']} → {im['chi2_full_stego']}", "Near-complete statistical detectability under automated steganalysis."],
        [("Text Circular Steganography", True), f"{im['text_stego_secret']} ({im['text_stego_bits']} bits)", "Verified exact extraction; fragile to reformatting or copy-paste edits."],
    ]
    add_bordered_table(t15_headers, t15_rows, [2.05, 1.55, 2.67], ["L", "C", "L"], keep_together=True)

    add_chart(
        doc, set_run_font,
        os.path.join(charts_dir, "chart5_jpeg_survival.png"),
        "Figure 1: LSB Steganography Bit Error Rate (BER %) under Lossy JPEG Compression (Q = 100 down to 50).",
        width_in=5.5
    )

    t16_headers = ["JPEG Quality", "Bit Errors", "Total Bits", "Bit Error Rate (BER %)", "Payload Usable?"]
    t16_rows = [
        [("Lossless PNG", True), "0", str(im["lsb_payload_bits"]), "0.00%", "YES (Exact)"],
    ] + [
        [(f"JPEG Q = {row['quality']}", True), str(row["bit_errors"]), str(row["total_bits"]), f"{row['ber_pct']:.2f}%", "NO (Corrupted)"]
        for row in im["jpeg_survival"]
    ]
    add_bordered_table(t16_headers, t16_rows, [1.20, 0.90, 0.90, 1.35, 1.92], ["C", "C", "C", "C", "C"], keep_together=True)

    add_side_heading("8.3 Comparison: Steganography vs. Encryption & Clinical Risk Verdict", space_before=6, space_after=3)
    t17_headers = ["Criterion", "Encryption (Classical / Product)", "LSB Image Steganography"]
    t17_rows = [
        [("Primary Goal", True), "Hide meaning (confidentiality) even when transmission is visible.", "Hide existence of a secret message inside a cover medium."],
        [("Capacity", True), "Arbitrary message length; minimal size overhead.", "Strictly bounded by cover image pixels (8,192 B for 256×256 @ 1 bpp)."],
        [("Imperceptibility", True), "Ciphertext looks obviously encrypted to observers.", "Very high visually (PSNR 51–69 dB)."],
        [("Robustness", True), "Survives lossless re-encoding/transport intact.", "Fails under lossy JPEG compression (7%–51% BER)."],
        [("Detectability", True), "Presence of encryption is self-evident.", "Statistically detectable via χ² steganalysis (212 → 32)."],
    ]
    add_bordered_table(t17_headers, t17_rows, [1.20, 2.53, 2.54], ["L", "L", "L"], keep_together=True)

    add_body([
        ("Clinical Risk & Encrypt-Then-Embed Verdict: ", True),
        ("In diagnostic medical imaging, modifying LSB pixel intensities directly alters raw scan data. Although ±1 "
         "gray-level changes appear invisible to the human eye (PSNR > 51 dB), they violate DICOM integrity standards "
         "and can distort automated AI/CAD lesion detectors or subtle microcalcification thresholds. ", False),
        ("Steganography is NEVER a substitute for encryption", True),
        (": once detected by χ² analysis, an unencrypted payload is exposed immediately. Where covert metadata transport "
         "is genuinely required, an ", False), ("Encrypt-Then-Embed", True),
        (" pipeline over ", False), ("lossless PNG/DICOM formats only", True),
        (" is mandatory—encrypting the report first (so detection yields only ciphertext) and prohibiting lossy JPEG transcoding.", False),
    ])

    # ========================================================================
    # TASK 9 — IMPLEMENT AND TEST (4 MARKS)
    # ========================================================================
    add_main_heading("TASK 9 – IMPLEMENT AND TEST (4 MARKS)", space_before=10, space_after=6)

    add_side_heading("9.1 Implementation Overview and Key Python 3 Excerpts", space_before=4, space_after=3)
    add_body(
        "All classical ciphers (Caesar, Monoalphabetic, Vigenère, Columnar Transposition, Product Cipher, and 3×3 Hill "
        "mod 26/36), cryptanalysis tools (chi-squared brute force, frequency/bigram hill-climbing, Kasiski/IoC, Hill KPA), "
        "image encryption, and LSB/text steganography were implemented in Python 3 inside run_experiments.py (908 lines, "
        "deterministic seed = 42). Representative core implementation excerpts are shown below."
    )

    add_code_box(
        doc, set_run_font,
        '''def vigenere_encrypt(pt, key="CLINICKEY"):
    key, out, ki = key.upper(), [], 0
    for c in pt.upper():
        if c in ALPH26:
            shift = ALPH26.index(key[ki % len(key)])
            out.append(ALPH26[(ALPH26.index(c) + shift) % 26])
            ki += 1
        else:
            out.append(c)
    return "".join(out)

def product_encrypt(pt, vkey="CLINICKEY", ckey="MEDICAL"):
    s1 = vigenere_encrypt(pt, vkey)
    return columnar_encrypt(s1, ckey)  # returns (ciphertext, pad_len)''',
        caption="Listing 1: Vigenère and Product Cipher (Vigenère + Columnar) Core Functions"
    )

    add_code_box(
        doc, set_run_font,
        '''def mat_inv_mod_3x3(M, mod):
    det = mat_det_3x3(M) % mod
    if math.gcd(det, mod) != 1:
        raise ValueError(f"Matrix not invertible mod {mod}: det={det}")
    det_inv = pow(det, -1, mod)
    cof = [[((-1)**(r+c)) * (
        sub[0][0]*sub[1][1] - sub[0][1]*sub[1][0]
    ) for c in range(3) for sub in [[
        [M[i][j] for j in range(3) if j != c] for i in range(3) if i != r
    ]]] for r in range(3)]
    return [[(det_inv * cof[c][r]) % mod for c in range(3)] for r in range(3)]''',
        caption="Listing 2: Modular 3×3 Matrix Inversion Supporting Hill Cipher (mod 26 & mod 36)"
    )

    add_side_heading("9.2 Correctness and Edge-Case Test Results", space_before=6, space_after=3)
    add_body(
        "Every scheme was validated for exact round-trip invertibility: decrypt(encrypt(m)) == m across standard "
        "clinical notes, alphanumeric IDs/dosages (PT-20481, AMOX 500MG), punctuation, and non-multiple block lengths "
        "for the 3×3 Hill cipher (lengths 10 and 11). Table 18 confirms 100% pass rates across all 30 test assertions."
    )

    t18_headers = ["Test Case", "Caesar", "Mono", "Vigenère", "Hill (mod 36)", "Columnar", "Product"]
    t18_rows = [
        [
            (row["case"], True),
            "PASS" if row["caesar"] else "FAIL",
            "PASS" if row["mono"] else "FAIL",
            "PASS" if row["vigenere"] else "FAIL",
            "PASS" if row["hill36"] else "FAIL",
            "PASS" if row["columnar"] else "FAIL",
            "PASS" if row["product"] else "FAIL",
        ]
        for row in res["correctness_tests"]
    ]
    add_bordered_table(
        t18_headers, t18_rows,
        [2.07, 0.65, 0.62, 0.72, 0.85, 0.72, 0.64],
        ["L", "C", "C", "C", "C", "C", "C"],
        keep_together=True
    )

    add_side_heading("9.3 Reproducible Testing Procedure", space_before=6, space_after=3)
    add_numbered("1.", "Environment Setup: ", "Python 3.10+ with numpy, pillow, and matplotlib installed.")
    add_numbered("2.", "Deterministic Seed: ", "random.seed(42) and np.random.seed(42) ensure identical synthetic corpora and attack trials across runs.")
    add_numbered("3.", "Execution Command: ", "Run python run_experiments.py inside the CO1_AT1 folder; it outputs experiment_results.json and regenerates chart1–chart5 in assets/charts/.")
    add_numbered("4.", "Benchmark Sizes: ", "Identical deterministic clinical corpora of 100, 1,000, 10,000, and 100,000 characters are timed across all six schemes using time.perf_counter().", is_last=True)

    # ========================================================================
    # TASK 10 — RECORD AND INTERPRET EXPERIMENTAL EVIDENCE (3 MARKS)
    # ========================================================================
    add_main_heading("TASK 10 – RECORD AND INTERPRET EXPERIMENTAL EVIDENCE (3 MARKS)", space_before=10, space_after=6)

    add_side_heading("10.1 Letter-Frequency Distribution and Index of Coincidence", space_before=4, space_after=3)
    add_chart(
        doc, set_run_font,
        os.path.join(charts_dir, "chart1_freq_hist.png"),
        "Figure 2: Letter-Frequency Distribution on 10,000-Character Clinical Corpus (Plaintext vs. Classical Ciphers).",
        width_in=5.6
    )
    add_chart(
        doc, set_run_font,
        os.path.join(charts_dir, "chart2_ioc.png"),
        "Figure 3: Index of Coincidence (IoC) per Scheme (N = 10,000) vs. English (0.066) and Random Uniform (0.0385).",
        width_in=5.6
    )

    t19_headers = ["Scheme (N = 10,000)", "Measured IoC", "Distance from English (0.066)", "Interpretation Tied to Tasks 5 & 6"]
    t19_rows = [
        [("Plaintext", True), f"{ioc['Plaintext']:.5f}", "0.00034", "Baseline clinical English letter distribution."],
        [("Caesar / Mono", True), f"{ioc['Caesar']:.5f}", "0.00034", "1-to-1 maps preserve unigram peaks → broken despite 26! keys."],
        [("Columnar (k = 7)", True), f"{ioc['Columnar (k=7)']:.5f}", "0.00038", "Positional shift only → trivially fingerprinted as transposition."],
        [("Vigenère (m = 9)", True), f"{ioc['Vigenère (m=9)']:.5f}", "0.02385", "Flattens overall IoC, yet periodic cosets leak m = 9 (IoC = 0.0650)."],
        [("Hill (3×3 mod 26)", True), f"{ioc['Hill (3×3 mod 26)']:.5f}", "0.02578", "Best statistical flatness, yet linear structure collapses to KPA."],
        [("Product (Vig + Col)", True), f"{ioc['Product (Vig+Col)']:.5f}", "0.02385", "Flat unigrams plus diffused positions defeat single-layer IoC."],
    ]
    add_bordered_table(t19_headers, t19_rows, [1.38, 0.90, 1.32, 2.67], ["L", "C", "C", "L"], keep_together=True)

    add_side_heading("10.2 Encryption / Decryption Timing Across Message Sizes", space_before=6, space_after=3)
    add_chart(
        doc, set_run_font,
        os.path.join(charts_dir, "chart3_timing.png"),
        "Figure 4: Encryption and Decryption Runtime (ms) vs. Message Length (100 to 100,000 Characters).",
        width_in=5.6
    )

    t20_headers = ["Scheme", "100 chars (Enc/Dec)", "1,000 chars (Enc/Dec)", "10,000 chars (Enc/Dec)", "100,000 chars (Enc/Dec)"]
    t20_rows = [
        [
            (s, True),
            f"{tm['100'][s]['enc_ms']:.3f} / {tm['100'][s]['dec_ms']:.3f} ms",
            f"{tm['1000'][s]['enc_ms']:.3f} / {tm['1000'][s]['dec_ms']:.3f} ms",
            f"{tm['10000'][s]['enc_ms']:.3f} / {tm['10000'][s]['dec_ms']:.3f} ms",
            f"{tm['100000'][s]['enc_ms']:.3f} / {tm['100000'][s]['dec_ms']:.3f} ms",
        ]
        for s in ["Caesar", "Monoalphabetic", "Vigenère", "Hill (3×3)", "Columnar", "Product (Vig+Col)"]
    ]
    add_bordered_table(t20_headers, t20_rows, [1.27, 1.25, 1.25, 1.25, 1.25], ["L", "C", "C", "C", "C"], keep_together=True)

    add_side_heading("10.3 Attack Success Rate vs. Ciphertext Length", space_before=6, space_after=3)
    add_chart(
        doc, set_run_font,
        os.path.join(charts_dir, "chart4_attack_success.png"),
        "Figure 5: Automated Cryptanalytic Attack Success / Character Recovery Rate (%) vs. Ciphertext Length.",
        width_in=5.6
    )

    t21_headers = ["Ciphertext Length", "Caesar Break %", "Mono Char Acc. %", "Vigenère IoC Break %", "Hill KPA Break %"]
    t21_rows = [
        [
            (f"{sz} chars", True),
            f"{atk[sz]['Caesar_Break_%']:.1f}%",
            f"{atk[sz]['Mono_Freq_CharAcc_%']:.1f}%",
            f"{atk[sz]['Vigenere_IoC_Break_%']:.1f}%",
            f"{atk[sz]['Hill_KPA_Break_%']:.1f}%",
        ]
        for sz in ["200", "500", "1000", "5000", "10000"]
    ]
    add_bordered_table(t21_headers, t21_rows, [1.27, 1.25, 1.25, 1.25, 1.25], ["C", "C", "C", "C", "C"], keep_together=True)

    add_body([
        ("Analytical Synthesis: ", True),
        ("All classical schemes scale linearly O(n) and complete even 100,000-character clinical batches in under 22 ms "
         "(Figure 4), confirming performance is never a bottleneck. The decisive finding is cryptographic: ", False),
        ("statistical flattening (Hill IoC = 0.04022, Vigenère IoC = 0.04215) does not prevent automated recovery", True),
        (". Hill's flat 90.0% KPA break rate across all lengths (Figure 5) proves algebraic linearity is fatal once a "
         "fixed header is known; Vigenère leaps from 20.0% at 200 chars to 100.0% at ≥ 500 chars; and Monoalphabetic "
         "reaches 100.0% at ≥ 1,000 chars despite 26! ≈ 4.03 × 10²⁶ keys—directly validating our Task 5 thesis.", False),
    ])

    # ========================================================================
    # TASK 11 — RECOMMEND AND DEFEND THE FINAL DESIGN (4 MARKS)
    # ========================================================================
    add_main_heading("TASK 11 – RECOMMEND AND DEFEND THE FINAL DESIGN (4 MARKS)", space_before=10, space_after=6)

    add_side_heading("11.1 Recommended CO1 Strategy", space_before=4, space_after=3)
    add_body([
        ("Within the strict CO1 classical constraint, the recommended baseline strategy is a ", False),
        ("Layered Defense-in-Depth Architecture", True),
        (" combining: (1) ", False), ("Product Cipher (Vigenère + Columnar Transposition)", True),
        (" for payload confidentiality (key space 2.74 × 10¹⁶, 54.60 bits, destroying both unigram spikes and simple "
         "periodic IoC), (2) ", False), ("Bell-LaPadula MAC with 6 clinical compartments", True),
        (" enforced alongside Weak Tranquility, Trusted Subject sanitization gateways, and audited Break-Glass overrides, "
         "and (3) ", False), ("out-of-band integrity verification", True),
        (" (dual-channel voice/SMS confirmation for high-risk prescriptions and dosage totals) to compensate for classical "
         "checksum forgery demonstrated in Task 7.", False),
    ])

    add_side_heading("11.2 Honest Verdict, Residual Risks & What Real Deployment Needs", space_before=6, space_after=3)
    add_bullet("Why Classical Alternatives Were Rejected: ",
               "Caesar (4.64 bits) and Columnar alone (12.30 bits) fall to instant search; Monoalphabetic collapses to "
               "frequency analysis (99.6%–100% at ≥ 500 chars); standalone Vigenère falls to IoC (100% at ≥ 500 chars); "
               "and Hill collapses to KPA (90% flat rate with 9–12 known header characters).")
    add_bullet("Candid Verdict on Classical Ciphers in Healthcare: ",
               "Classical ciphers are NOT acceptable for protecting real patient data in production healthcare. "
               "They provide zero authenticated encryption, zero digital signatures, zero non-repudiation, and break "
               "rapidly under modern computing against known-plaintext or ciphertext-only collection.")
    add_bullet("Requirements for Real-World Deployment: ",
               "TLS 1.3 for transport, AES-256-GCM (AEAD) for confidentiality + tamper detection, RSA-PSS / Ed25519 digital "
               "signatures for physician authentication and non-repudiation, hardware-backed keys/PKI, and strict compliance "
               "with healthcare privacy laws (e.g., HIPAA / India DPDP Act 2023).")
    add_bullet("25-Clinic Key Distribution & Rural Usability: ",
               "Sharing one static key across 25 clinics creates a single point of failure. Rural sites require "
               "unique per-clinic keybooks distributed via sealed physical courier, simple automated local encryption scripts "
               "(no manual pen-and-paper double-pass ciphering), and clear laminated Break-Glass emergency checklists.", is_last=True)

    # ========================================================================
    # TASK 12 — DAY-4 DESIGN CHALLENGE (8 MARKS)
    # ========================================================================
    add_main_heading("TASK 12 – DAY-4 DESIGN CHALLENGE: RE-EVALUATE AND ADAPT (8 MARKS)", space_before=10, space_after=6)

    add_side_heading("12.A Impact Analysis (2 Marks)", space_before=4, space_after=3)
    add_bullet("Threat Model Shift (External → Insider): ",
               "An external eavesdropper lacked message templates and site access. The insider possesses both legitimate "
               "clinic visibility (predictable headers: 'PATIENT ID', 'DIAGNOSIS:', 'PRESCRIPTION:') and months of "
               "harvested ciphertexts encrypted under the same reused key.")
    add_bullet("Failed Earlier Assumptions: ",
               "(1) Key secrecy across all 25 sites is broken if the insider accesses or infers site keys; "
               "(2) Static key reuse turns months of traffic into one giant attack corpus; "
               "(3) Header predictability gives the attacker abundant known-plaintext (KPA) cribs.")
    add_bullet("Why High-Volume Known-Format Messages Change Risk Ranking: ",
               "Confidentiality attacks (Eavesdropping / Known-Plaintext Key Recovery) jump dramatically from Rank 4 "
               "to co-equal Priority 1 alongside Prescription Modification—because recovering the key immediately enables "
               "both mass disclosure of HIV/oncology records AND silent forgery of prescriptions (Masquerade + Tampering).", is_last=True)

    add_side_heading("12.B Evaluation of the Original Design (2 Marks)", space_before=6, space_after=3)
    add_bullet("Failure Under Known-Plaintext & Repeated-Key Attacks: ",
               "Because hundreds of messages reuse the same Vigenère key (m = 9) and start with identical templates "
               "('PATIENT ID', 'DIAGNOSIS:'), ciphertext-minus-plaintext subtraction directly exposes the repeating key "
               "in a single message (O(m) operations). Even our Hill 3×3 mod 36 cipher falls instantly (90.0% break rate "
               "from 9–12 known characters: K = C·P⁻¹ mod 36). Only the columnar layer momentarily slows extraction—once "
               "header cribs are aligned across hundreds of equal-format records, σ is recovered via multiple anagramming.")
    add_bullet("Where Bell-LaPadula Still Holds vs. Fails: ",
               "BLP still enforces logical clearance boundaries inside the central hospital server (e.g., preventing a "
               "billing clerk from querying Secret psychiatric files directly). However, BLP is completely irrelevant against "
               "an insider who already holds the shared transport key or reads raw network ciphertexts outside the database.", is_last=True)

    add_side_heading("12.C Adaptation or Redesign (2 Marks)", space_before=6, space_after=3)
    add_body([
        ("Decision: REDESIGN (within CO1 classical constraints). ", True),
        ("Retaining a static network-wide Product Cipher fails completely under insider key reuse and predictable headers. "
         "Table 22 details the redesigned architecture and its quantitative impact on key space and attack effort.", False),
    ])

    t22_headers = ["Redesign Control", "Change Made", "Impact on Key Space / Attack Effort"]
    t22_rows = [
        [("Per-Clinic Unique Keys", True), "25 independent key pairs (Vigenère + Columnar), replacing 1 shared key.", "Compromising 1 clinic no longer exposes the other 24; multiplies global key space by 25×."],
        [("Per-Session Key Rotation", True), "Rotate Vigenère key (m ≥ 16) daily or every 10 messages using pre-shared sealed pads.", "Caps ciphertext volume per key below the 500-char IoC threshold (Figure 5)."],
        [("Header Removal & Random Padding", True), "Strip fixed headers ('PATIENT ID', 'DIAGNOSIS:') and prepend random-length padding prefixes.", "Neutralizes predictable-crib KPA and misaligns periodic Vigenère cosets."],
        [("Encrypt-Then-Embed (Lossless PNG Only)", True), "Encrypt short reports with the rotated Product Cipher BEFORE LSB embedding; ban JPEG.", "Detection via χ² reveals only ciphertext; lossless PNG keeps BER = 0.00% vs. 44–51% in JPEG."],
    ]
    add_bordered_table(t22_headers, t22_rows, [1.55, 2.30, 2.42], ["L", "L", "L"], keep_together=True)

    add_side_heading("12.D Evidence-Based Defence (2 Marks)", space_before=6, space_after=3)
    add_body(
        "The redesigned architecture is defended on four evidence-based pillars: "
        "(1) Key-Space & Statistical Mathematics: Increasing Vigenère period to m = 16 with k = 7 columnar transposition "
        "raises per-session key space to 26¹⁶ × 7! ≈ 2.20 × 10²⁶ (87.5 bits) per clinic, while rotating every ≤ 10 messages "
        "starves IoC attacks of statistical mass (our Task 10 data proves IoC fails 80% of the time at ≤ 200 chars). "
        "(2) Insider Containment: Unique per-clinic keys isolate blast radius to 1/25th of the network, and stripping fixed "
        "headers eliminates instant KPA key extraction. "
        "(3) Usability & Key-Management Cost: Generating 25 sealed daily keybooks adds real administrative overhead, so "
        "automation via minimal offline scripts is mandatory for rural staff—manual operation would fail. "
        "(4) Honest Final Boundary: Even redesigned, NO classical cipher can ever mathematically guarantee authenticated "
        "encryption, non-repudiation, zero-leakage covert-channel immunity, or protection against a persistent insider "
        "with a modern computer. Real patient-record deployment MUST migrate to AES-256-GCM, TLS 1.3, and Ed25519/RSA-PSS PKI."
    )

    # ========================================================================
    # FINAL MARK DISTRIBUTION SUMMARY (50 MARKS)
    # ========================================================================
    add_main_heading("MARK DISTRIBUTION SUMMARY (TOTAL: 50 MARKS)", space_before=10, space_after=4)
    md_headers = ["Task", "Topic", "Marks", "Status"]
    md_rows = [
        [("Task 1", True), "Evaluate Threats, Attacks and Risks", "4", "Completed"],
        [("Task 2", True), "Map and Judge Security Goals", "3", "Completed"],
        [("Task 3", True), "Apply and Critique the Bell-LaPadula Model", "5", "Completed"],
        [("Task 4", True), "Design the Cryptographic Strategies (5 Schemes)", "4", "Completed"],
        [("Task 5", True), "Mathematical Analysis of the Schemes", "5", "Completed"],
        [("Task 6", True), "Evaluate Cryptanalytic Resistance", "4", "Completed"],
        [("Task 7", True), "Assess Transposition and Product Ciphers", "3", "Completed"],
        [("Task 8", True), "Evaluate Steganography (Image & Text)", "3", "Completed"],
        [("Task 9", True), "Implement and Test (Python 3 Suite)", "4", "Completed"],
        [("Task 10", True), "Record and Interpret Experimental Evidence", "3", "Completed"],
        [("Task 11", True), "Recommend and Defend the Final Design", "4", "Completed"],
        [("Task 12", True), "Day-4 Design Challenge (A, B, C, D)", "8", "Completed"],
        [("TOTAL", True), "Full Assignment 1 (CO1_AT1)", ("50", True), ("Complete", True)],
    ]
    add_bordered_table(md_headers, md_rows, [0.95, 3.62, 0.75, 0.95], ["C", "L", "C", "C"], keep_together=True)
