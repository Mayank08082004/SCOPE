# SCOPE Springer Nature (Cluster Computing) Submission Package Guide

This directory contains the complete, verified, standalone manuscript package for **SCOPE**, prepared according to the official Springer Nature guidelines for submission to ***Cluster Computing: The Journal of Networks, Software Tools and Applications*** (Q1 / SCIE, ISSN: 1573-7543, Journal ID: 10586).

---

## 1. Submission Overview & Metadata

- **Journal:** *Cluster Computing: The Journal of Networks, Software Tools and Applications*
- **Publisher:** Springer Nature
- **Journal ISSN:** 1573-7543
- **Journal ID:** 10586
- **Journal Portal:** [https://link.springer.com/journal/10586](https://link.springer.com/journal/10586)
- **Editor-in-Chief:** Prof. Yaser Jararweh
- **Manuscript Title:** *SCOPE: A Strategic Centrality-Driven Framework for Adaptive Peer-to-Peer Network Evolution*
- **Article Type:** Original Research Paper
- **Keywords:** Distributed Overlay Networks, Decentralized Topology Formation, Autonomous P2P Systems, Containerized Emulation, Complex Adaptive Systems, Game Theory
- **Corresponding Author:** Mayank Chauhan (`mayank.chauhan23@spit.ac.in`), Sardar Patel Institute of Technology, Mumbai, India.

---

## 2. Package Contents

| File / Folder | Purpose & Description |
| :--- | :--- |
| **`main.tex`** | Single master LaTeX document. Formatted using official `sn-jnl.cls` with `\documentclass[pdflatex,sn-mathphys-num]{sn-jnl}`. Contains title, authors, affiliations, abstract, keywords, all 6 main sections, 6 mandatory declarations, 2 appendices, and bibliography call. |
| **`sn-bibliography.bib`** | Clean BibTeX file with verified references, foundational network science papers, and DOIs. Zero placeholders. |
| **`sn-jnl.cls`** | Official Springer Nature LaTeX class file. |
| **`bst/`** | Official Springer Nature BibTeX style directory (`sn-mathphys-num.bst`, `sn-basic.bst`, etc.). |
| **`figures/`** | Complete collection of high-resolution diagram graphics (`Fig1.jpg`, `Fig2.png`, `Fig3.png`, `Fig4.png`) and vector/PNG metric plots (`fig1` through `fig6` in both `.pdf` and `.png`). |
| **`cover_letter.tex`** | Formal LaTeX cover letter tailored for Editor-in-Chief Prof. Yaser Jararweh. |
| **`COVER_LETTER.md`** | Plain-text copy of the cover letter ready for copy-pasting into Editorial Manager. |
| **`SCOPE_Springer_Cluster_Computing_Submission.zip`** | Self-contained, upload-ready zip archive for 1-click upload to Overleaf or Springer Nature Editorial Manager. |

---

## 3. How to Open and Compile in Overleaf

1. Go to [Overleaf](https://www.overleaf.com/).
2. Click **New Project** $\to$ **Upload Project**.
3. Select and upload **`SCOPE_Springer_Cluster_Computing_Submission.zip`** from this directory.
4. Set the compiler to **pdfLaTeX** (default in Overleaf).
5. Open `main.tex` and click **Recompile**. The paper will compile cleanly into a publication-ready PDF.

---

## 4. How to Submit on Springer Editorial Manager

1. Navigate to the Cluster Computing submission portal: [Springer Nature Editorial Manager for Cluster Computing](https://www.editorialmanager.com/clus/).
2. Log in with your Springer / Editorial Manager account.
3. Click **Submit New Manuscript**.
4. In **Select Article Type**, choose **"Original Research"**.
5. When prompted to upload files:
   - Upload `main.tex` as **Manuscript**.
   - Upload `sn-bibliography.bib` as **BibTeX File / Supplementary File**.
   - Upload `sn-jnl.cls` and all `.bst` files as **Style Files / Supplementary Files**.
   - Upload all files from `figures/` as **Figure Files** (e.g., Figure 1, Figure 2, etc.).
   - Upload `cover_letter.pdf` or copy-paste the contents of `COVER_LETTER.md` into the **Cover Letter** field.
6. Enter the metadata (Title, Abstract, Keywords, Authors, Affiliations, ORCID).
7. Copy the suggested reviewers from `COVER_LETTER.md` into the **Suggest Reviewers** section.
8. Build and approve the submission PDF preview.
