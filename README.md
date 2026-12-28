## Bihar Electoral Rolls 2020

[![License: MIT](https://img.shields.io/badge/code-MIT-green)](LICENSE)

> **Point-in-time scrape.** The code records how the data were collected in July--August 2020. It is not maintained and is not expected to run against today's site.

The index covers primary electoral-roll PDFs from the Chief Electoral Officer, Bihar at `http://ele.bihar.gov.in/pdfsearch/` (publication date 2020-02-07): 72,723 parts (one PDF per polling-station part) across all 243 assembly constituencies, 284 GiB in total, uploaded 2020-07-20 to 2020-08-06. This repository holds the scripts and an index of every file. The PDFs are in a Google Cloud Storage bucket, not on Dataverse; because the rolls carry personal information, access is restricted to research use. Part of the [Indian electoral rolls](https://github.com/in-rolls/electoral_rolls) collection.

### Data

| File | Where | Rows | What |
|---|---|---|---|
| `FinalRoll_ACNo_<AC>PartNo_<Part>.pdf` | `gs://in-electoral-rolls-2020/bihar/` | 72,723 files | the rolls, 109 KB to 6.7 MB each (median 4.2 MB) |
| [`metadata_and_log_files/bihar.csv`](metadata_and_log_files/bihar.csv) | this repository | 72,723 | **use this one**: one row per PDF, with constituency and polling-station names, bucket path, size, upload time |
| [`metadata_and_log_files/metadata.csv`](metadata_and_log_files/metadata.csv) | this repository | 72,723 | the two dropdown labels per part, as read from the site; the name columns of `bihar.csv` |
| [`metadata_and_log_files/list.txt`](metadata_and_log_files/list.txt) | this repository | 72,204 | bucket listing after the first download pass |
| [`metadata_and_log_files/list2.txt`](metadata_and_log_files/list2.txt) | this repository | 72,723 | bucket listing after the patch pass |
| [`metadata_and_log_files/list3.txt`](metadata_and_log_files/list3.txt) | this repository | 72,723 | `gsutil ls -al` of the final bucket, plus a total line |

`list2.txt` retains every file in `list.txt` and adds 519 parts. The saved [patch script](scripts/bihar_patch.py) lists 517 of those parts. The other two are parts 320 and 321 of constituency 243. The listings do not show which process uploaded each file.

**Columns** of `bihar.csv`:

| Column | Notes |
|---|---|
| `ac_no` | Assembly constituency number, 1--243, parsed from the filename. |
| `part_no` | Part number within the constituency, 1--408, parsed from the filename. `(ac_no, part_no)` is unique. |
| `assembly_segment` | Constituency label from the site's dropdown, in Hindi, e.g. `1 - वाल्मीकिनगर`. |
| `part_number` | Part label from the site's dropdown: number and polling-station name, e.g. `1 - उत्क्रमित मध्य विद्यालय, ठाढ़ी`. |
| `pdf_path` | Bucket path with the GCS generation suffix, e.g. `gs://in-electoral-rolls-2020/bihar/FinalRoll_ACNo_1PartNo_1.pdf#1596200269282980`. Drop everything from `#` to get the object name. |
| `filesize` | Bytes. |
| `timestamp` | Upload time to the bucket, UTC. |

`bihar.csv` was built by sorting the bucket listing by `(ac_no, part_no)` and joining `metadata.csv` to it row by row, not on a key. The [index builder](scripts/bihar_index.py) now matches those numbers to the leading numbers of `assembly_segment` and `part_number`. It rejects duplicate or unmatched keys and reproduces all 72,723 rows of the original CSV.

### How the data were collected

1. [`scripts/scrape-dry-run-getmeta.ipynb`](scripts/scrape-dry-run-getmeta.ipynb) drives the site in headless Chrome (Selenium), walks both dropdowns and saves every constituency/part label to `metadata.csv`. This is the reference list of what should exist.
2. [`scripts/bihar.py`](scripts/bihar.py) walks the same dropdowns, selects the primary roll, screenshots the CAPTCHA, solves it through anti-captcha, submits, and uploads each constituency's downloads to the bucket. Arguments `[constituency index] [part index]` resume a crashed run.
3. [`scripts/bihar_check.ipynb`](scripts/bihar_check.ipynb) checks part numbers in the final listing against the dry-run counts. [`scripts/bihar_patch.py`](scripts/bihar_patch.py) records the parts targeted for another download.
4. [`scripts/bihar_to_csv.ipynb`](scripts/bihar_to_csv.ipynb) parses `list3.txt` and joins the labels to produce `bihar.csv`.

### Getting the PDFs

Request access through the procedure described in [in-rolls/electoral_rolls](https://github.com/in-rolls/electoral_rolls#how-do-i-get-the-electoral-roll-pdfs) (a form plus IRB approval). Once granted, you get read access to the bucket for a month. The bucket is requester-pays and in the Archive storage class, so reads are billed to a Google Cloud project of yours:

```bash
gsutil -u your-billing-project ls gs://in-electoral-rolls-2020/bihar/
gsutil -u your-billing-project cp gs://in-electoral-rolls-2020/bihar/FinalRoll_ACNo_1PartNo_1.pdf .
```

### Citation

See [CITATION.cff](CITATION.cff).

### License

Code is MIT. The rolls are published by the Chief Electoral Officer, Bihar; the bucket copy is restricted to research use.
