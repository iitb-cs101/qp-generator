<div align="center">

<img src="assets/logo.png" alt="Question Paper Generator Logo" width="140" />

# Exam Paper and Answer Book Manager

**End-to-end paper exam workflow: generate personalized QR-coded question papers, bulk print, collate scanned answer books, insert missing pages, and fix upside-down scans.**

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue?logo=gnu&logoColor=white)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey)](#installation)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen?logo=git&logoColor=white)](https://github.com/iitb-cs101/qp-generator/pulls)

[![Contributors](https://img.shields.io/github/contributors/iitb-cs101/qp-generator?color=orange&logo=github)](https://github.com/iitb-cs101/qp-generator/graphs/contributors)
[![Repo Size](https://img.shields.io/github/repo-size/iitb-cs101/qp-generator?color=ff69b4&logo=git&logoColor=white)](https://github.com/iitb-cs101/qp-generator)
[![Last Commit](https://img.shields.io/github/last-commit/iitb-cs101/qp-generator?color=2ea44f&logo=github)](https://github.com/iitb-cs101/qp-generator/commits/main)
[![GitHub Issues](https://img.shields.io/github/issues/iitb-cs101/qp-generator?logo=github)](https://github.com/iitb-cs101/qp-generator/issues)

</div>

---

## Table of Contents

1. [What This Tool Does](#what-this-tool-does)
2. [Installation](#installation)
3. [Structure](#structure)
4. [Prepare Your Exam Folder](#prepare-your-exam-folder)
4. [How to Run](#how-to-run)


## What This Tool Does

This tool supports the complete paper-exam workflow:

1. **Generate question papers:** Takes one master PDF and a student seating list, and creates a personalized PDF for every student with their name, roll number, room, seat, and a unique QR code on every page.
2. **Bulk print:** Includes a Windows printing script to print all papers in room and seat order.
3. **Collate scanned answer books:** Reads the QR codes from bulk-scanned PDFs after the exam and reassembles each student's pages in order into a separate `<RollNo>.pdf`, while flagging missing, duplicate, or unreadable pages.
4. **Insert missing pages:** Lets you easily insert recovered or unidentified pages into incomplete student answer books.
5. **Fix rotated scans:** Automatically detects and corrects answer books that were scanned upside down.
6. **Verify page counts:** Lists page counts across all finalized answer books so you can double-check completeness.


## Installation

Ensure the following are installed on your computer:

1. **Python 3.8 or newer** and **`make`**.
2. **Required packages:** `pip install -r requirements.txt`
3. **Additional system tools (for scanning and rotation):**
   - **Ubuntu / Debian:** ```sudo apt-get install libzbar0 qpdf```
   - **macOS (Homebrew):** ```brew install zbar qpdf```
   - If you plan to use the rotation-fixing step, also ensure OpenCV is installed (`pip install opencv-python`).


## Structure

```
.
├── requirements.txt
├── bulk-printing.ps1
├── check-files.py
├── generate-qp.py
├── read-scanned-answerbooks.py
├── insert-missing.py
├── fixrotation.py
├── sample-files/
│   ├── config.yaml
│   ├── seating.csv
│   └── insertions.csv
└── exam/
    ├── config.yaml      # (copy from sample-files/ and edit)
    ├── Makefile
    ├── seating.csv      # (copy from sample-files/ and edit)
    ├── insertions.csv   # (copy from sample-files/ and edit)
    └── exam.pdf         # (to be provided by user)
```

---

## Prepare Your Exam Folder

All exam commands are run from inside the `exam/` folder. Before running anything, place these files into `exam/`:

| File | Where to Get It | Purpose |
| :--- | :--- | :--- |
| `exam/exam.pdf` | Your own master question paper PDF | The base exam PDF to personalize for each student |
| `exam/config.yaml` | Copy from `sample-files/config.yaml` | Settings and folder locations for your exam |
| `exam/seating.csv` | Copy and edit `sample-files/seating.csv` | List of students and their seating assignments |
| `exam/insertions.csv` | Copy and edit `sample-files/insertions.csv` | List of pdf files with the missing pages to be inserted |

### Preparing Your Master Question Paper (`exam/exam.pdf`)

- Place your master question paper PDF inside the `exam/` folder (default name: `exam.pdf`).
- **Page 1 student details:** Include the exact text labels **`Name`**, **`Roll No.`**, and **`Seat`** on the first page with blank space immediately to the right of each label. The tool automatically fills in each student's details next to those labels.
- **Margins for headers and QR codes:** Leave 1.5 in top margin on all the pages

### Preparing the Seating List (`exam/seating.csv`)

Each row represents one student. Use the following columns (see `sample-files/seating.csv` for a template):

```csv
Roll No.,Name,Room No.,Seat No.,Block
25B99999,Student-name,LA002-YELLOW,A11,Left
25B79999,Student-name,LA002-YELLOW,A21,Middle
```

### Reviewing Your Configuration (`exam/config.yaml`)

- Open `exam/config.yaml` and update any filenames, folders, or page counts to match your exam:
- **Question Paper Generation**
   - `student_data`: The filename of the CSV that contains the seating arrangement of the students.
   - `input_question_paper`: The input PDF (sample/master question paper)
   - `output_question_paper_dir`: The output folder for the generated PDFs
- **Collating Scanned Answer Books**
   - `raw_scan_folder`: Folder where the RAW scanned answer books are stored
   - `scanned_output_dir`: Folder where the processed scanned answer books will be stored
   - `expected_pages`: Number of pages in the question paper (for validation purposes)
- **Fixing Upside-Down Scans**
   - `rotation_input_dir`: Folder containing the PDFs to check for upside-down orientation
   - `rotation_output_dir`: Folder where orientation-corrected PDFs will be saved
- **Inserting Missing Pages**
   - `insert_missing_dir`: Folder containing the incomplete student PDFs, the PDF containing the missing pages, and `insertions.csv`
   - `insertions_csv`: Describs which pages to insert from where and at which position



## How to Run

Navigate to the exam folder: `cd exam`

### Generate Question Paper

* Run **`make qp`**. This will generate the following
  - **`qp/` folder:** One personalized PDF per student, named `<Room>-<Block>-<Seat>-<RollNo>.pdf` so files are ordered for easy exam-hall distribution.
  - **`qp.zip`:** A compressed archive of all generated question papers, convenient for copying to a printing machine.
  - **`qp/bulk-printing.ps1`:** A copy of the Windows bulk-printing script, ready to use if needed.


### Print Question Papers in Bulk

- Printing on a Windows computer with Adobe Acrobat installed
- Copy `qp/` folder onto the Windows machine.
- Open `bulk-printing.ps1` in a text editor and update:
   - The printer name (replace `iR-ADV 6855` with your printer's exact name).
   - The `$Directory` path so it points to your `qp` folder.
- Open PowerShell and run **`./bulk-printing.ps1`**
- It prints every PDF in alphabetical order (room, block, and seat), pausing 10 seconds between files.
- It deletes each PDF file immediately after sending it to the printer so you can tell where printing left off if interrupted. Always keep a backup copy (such as `qp.zip`) before running it.


### Collate RAW Scans per student

- After the exam, scan the collected answer books in batches as PDFs and copy all raw scan PDFs into your `raw_scan_folder` (default: `exam/exam-data/RAW-scans/`).
- From inside the `exam/` folder, run: 
  - **```make read-scanned```**
- Inside your `scanned_output_dir` (default: `exam/exam-data/final-scans/`), you will get the following:
  - `<RollNo>.pdf`: Complete answer books 
  - `fix/<RollNo>.pdf`: Incomplete answer books in: Any answer book missing one or more pages (fewer than `expected_pages`) is placed in the `fix/` subfolder so it is easy to spot and repair.
  - `failures/unidentified-documents.pdf`: Pages whose QR code could not be read or was invalid.
  - `failures/repeated-pages-documents.pdf`: Duplicate copies if the same student page was scanned more than once.
  - Images of unreadable QR corners to help you diagnose scan issues.
  - `logs/scan.log`: A full log (page numbers start from 0)


### Insert Missing Pages (If Needed)
- If any pages could not be collated, the student's answer book will be placed in `fix/` and the missing/failed pages are in `failures/unidentified-documents.pdf`
- Update `insertions.csv`
- Run: **`make insert-missing`**
- For each row, a new PDF named `<RollNo>-mod.pdf` is created in the same folder. Your original file is left untouched.
- Review each file

### Fix Upside-Down Scans (If Needed)
- If some answer books were fed into the scanner upside down, then the pages would be rotated.
- Run **`make fix-rotation`**
- Processed PDFs are saved in `rotation_output_dir` with `Output_` added to the start of each filename (e.g., `Output_25B99999.pdf`). Original files are not modified.
