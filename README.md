Israel published thousands of invented Hebrew payslips and bank letters, but not the answers. Here are the answers for 48 of those pages.

The pages are by Israel's National Digital Agency, not by Specimeta. The answer keys are ours.

# Answer keys for 48 Hebrew synthetic payslips and bank letters

The agency published its payslips (תלושי שכר) and account confirmations (אישורי ניהול חשבון) in 2024, so that software can be tested and trained without anybody's real papers. They are pictures without the answers. This dataset adds the answers to 48 of them, a map of each layout with English for its labels, and a program that marks a reader's result.

- **The pages:** 30 pages of 24 payslips in five layouts, and 18 bank letters of one page each in three layouts.
- **All 48 pages have a key:** what each field says, as printed, without its place on the page; amounts, dates, months and counts also as a value. Left out are the parts that are [printed the same on every page](#printed-the-same-on-every-page), some dates, amounts and whole tables among them.
- **The 30 payslip pages also have a label file** with name, value and place. It covers 2,006 of their 3,454 printed values, a little over half.
- **AI models wrote the answers and checked each other. No person has checked them yet, so take a score as provisional:** [how the answers were read](#how-the-answers-were-read).
- **These pages test reading, not arithmetic.** Most of their printed totals do not add up: [sums on the pages](#sums-on-the-pages).

To see what it looks like, open `data/payslip_b/0023-m1.jpg` and its key, `open/payslip_b/0023-m1.json`.

Useful for: Hebrew OCR, extracting data from payslips and bank documents, testing a vision model on right-to-left forms, checking an import into payroll or lending software.

**Source of the pages:** National Digital Agency (Israel), data.gov.il, sets [paycheck](https://data.gov.il/he/datasets/synthetic/paycheck) and [bankconfirmation](https://data.gov.il/he/datasets/synthetic/bankconfirmation). The pages are as the agency published them. The [terms of the portal](https://data.gov.il/he/terms-of-use) apply to them: use, also commercial, with the source named; the data may not be distorted or shown in a misleading way. This is not a product of the government, and the government has not reviewed or approved it. The rest of the two sets, thousands of pages, is at the links and is not copied here.

**Rights of others:** the portal's terms do not cover rights of third parties. The agency says that its payslips follow templates of leading Israeli payroll makers, and some pages print names of real banks and funds. Payslip D prints a payroll firm's copyright line. We do not speak for any of these firms.

**ID numbers:** the people are invented. Their ID numbers pass the check digit, so by chance one can be a real person's number; do not look them up. In Specimeta's own documents the numbers, as a rule, fail it on purpose.

## Start

```
python3 load_example.py                        lists every value of every labeled page
python3 check/specimeta_check.py specimeta     checks the label files
python3 score.py answers.csv                   marks a result; here a perfect one
```

Python 3.8 or later, nothing to install.

## What is here

| | |
|---|---|
| `specimeta/<page>/` | 30 payslip pages in the Specimeta format: `document.pdf` and `labels.json` with name, value, unit and place of each field |
| `open/<layout>/` | all 48 pages: the agency's PDF and beside it the full key, empty boxes too |
| `answers.csv` | all keys in one table: page, field, print, common name, unit, and whether we are unsure |
| `open/sums.json` | which sums printed on each page agree and which do not |
| `data/` | the 48 pages as pictures, with one table row each (`metadata.jsonl`) |
| `maps/` | for each layout every label as printed, its meaning in English, its place, the name of the field |
| `score.py`, `test_score.py` | the marking program and its test |
| `check/` | the check program for the label files, their form (Specimeta format 1.4) and the names used on these pages |
| `check_pages.py` | finds these pages in packages you took from the portal yourself; it works on your disk |
| `pages.csv` | the pages: package, file name, fingerprint (SHA-256) of the agency's file |
| `sealed_fingerprint.txt` | fingerprints of a list of 48 further pages, whose answers are not published yet, and of those answers |

Eight layouts: payslips A, B, D, E and G, bank letters A, B and E. The letters are the agency's own. Payslips A and G have two pages. The pages were drawn by a fixed rule and seed; of layouts E and G only the first part of a package was at hand.

## The label files

```
{"id": "f30", "role": "answer", "page": 1, "text": "6,213.75", "name": "payslip.net_payable", "value": 621375, "unit": "agorot", "box": [...]}
```

Money is a whole number of agorot (100 to the shekel). A box is left, top, right, bottom in points; on these pages one point is one pixel of the picture. A name means the same in every layout.

They hold 2,006 of the 3,454 printed values of those 30 pages. A value is left out when the format has no name for it yet or when its place on the page was not found beyond doubt; each one is listed in the file under `about.not_in_fields` with the reason. The page number and page count of payslip D, 12 values on its six pages, are left out of both figures: in this format a page number is wording, so the label files show it without a field name or a value. `open/` and `answers.csv` have all 12. So far the format has names for only a few of the values on a bank letter, so those 18 pages have the full key in `open/` and no label file.

`check/specimeta_check.py` refuses a file when two fields have one id, a box leaves its page, a name is not on the list or an amount is not what its print says. It recomputes a sum on three of the 30 pages only, the first pages of payslip A. On the others the printed sum does not hold, or there is none. So a figure changed in the print and in the value alike is noticed only if it belongs to one of those three sums.

## Marking a result

Write a CSV with the columns `file,field,printed` and run `python3 score.py result.csv`. It counts what is right, wrong, missed and invented, for figures and words apart; `--details out.csv` names every line that is wrong, missed or invented, and those that are right but written differently. If you read only some of the pages, add `--only-read`: pages of which your file has no line at all are then left out. Without it, everything printed on them counts as missed. A key gives each field as printed: minus signs, commas and leading zeros too. An empty box is in the key as empty, so a value read there counts as invented.

## Sums on the pages

We recomputed the printed sums of 96 pages: these 48 and the 48 whose answers are not published yet. A reader that is right reports the printed figures, whether they add up or not.

| Layout | Pay less deductions gives the printed net or payable amount | The lines of a table give their printed total |
|---|---|---|
| Payslip A | 6 of 6 | 0 of 54 tables |
| Payslip B | 0 of 12 | 0 of 26 |
| Payslip D | 0 of 12 | 0 of 41 |
| Payslip E | 0 of 12 | 0 of 24 |
| Payslip G | 0 of 6 | 0 of 35 |

The 24 tables of payslip E do not include one that does add up: four payments that give their printed total, 5133.43. It belongs to the template and is the same on every page. Nor is a list of payslip G counted, the tax units month by month; it gives its printed total on 1 of the 6.

An empty cell counts as nothing. A table is left out when its total or all its lines are empty. In 7 of the 36 payslips that print both dates, the employment starts after the month paid for. None of the 12 IBANs of bank letter B fits its check digits.

## Printed the same on every page

Some parts of the agency's template do not change from page to page, whatever the month and the person. The parts listed here are not in our answers and have no field name, so leave them out of a result for `score.py`. A reader that returns them has not invented them.

- Payslip A: the date 07/2021 beside the employee's name; on page 2 the table of absences and the notices, which speak of July 2021.
- Payslip E: the four payments dated 08/20 with their total, 5133.43; the block נתוני עזר, auxiliary data; the lines תפוצה and קוד ב.לאומי.
- Payslip G: two lines under the employee's address, `00 - ללא` and `4015300 3942`; on page 2 the minimum wage and the notice to the employee.
- Payslip D: the copyright line in the right margin.

The maps name them, under `fixed_on_every_page_read` or in the notes.

## More in this format

Specimeta makes invented Israeli documents in this same format, payslips among them. Their sums hold, unless somebody orders a planted mistake. A program that loads the label files here loads those too. A [free sample](https://specimeta.com/sample/) goes to companies after a short check and a signed agreement. https://specimeta.com

## How the answers were read

An AI model (Claude Opus 5.6) read every field from enlarged crops. A text-recognition program (Tesseract) and a model of another firm, which had not seen the answers, then read the pages as well, these 48 and the 48 whose answers are not published yet. The two models differed in 22 of 9,629 fields, all words. Claude looked at each of them again, enlarged, and kept its own reading every time. One field is marked `unsure` and is not scored: the second word of the employer's town on page 2 of payslip A, 0432-m1, printed over by the next line. A model of a third firm then compared our answers for these 48 pages with the pictures. We had put 16 mistakes into its copy to test it: it found all 16 and no mistake of ours. No person has checked the keys yet. Please report an error if you find one.

A box in a label file was measured on the page itself. The boxes in the maps come from one page of each layout and are approximate on the others.

## בעברית

<div dir="rtl" lang="he">

את המסמכים האלה יצר מערך הדיגיטל הלאומי ב־2024, לא Specimeta. מפתחות התשובות הם שלנו.

כאן יש 48 עמודים של תלושי שכר ואישורי ניהול חשבון, כולם סינתטיים, ולכל עמוד מפתח תשובות: מה כתוב בכל שדה, מה הערך שלו, ותרגום לאנגלית של כל כותרת ותווית. החומר מתאים לבדיקת OCR בעברית, לחילוץ נתונים מתלוש שכר או ממסמך בנק, ולבדיקת קליטת נתונים במערכות שכר ואשראי בלי מסמכים של אנשים אמיתיים. העמודים מובאים כפי שהמערך פרסם אותם בפורטל data.gov.il. זה לא מוצר ממשלתי, והממשלה לא בדקה ולא אישרה אותו. את התשובות קראו מודלים של AI, ואדם עדיין לא עבר על העמודים. מפתחות התשובות ברישיון CC BY 4.0, ועל העמודים חלים תנאי השימוש של הפורטל.

</div>

## License

Our part, the keys, maps and texts: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use them for anything, commercial use too, and name the source: "Answer keys: Specimeta, https://specimeta.com". The programs (`*.py`) and `check/labels.schema.json`: MIT, see `LICENSE-PROGRAMS`. Every other file of ours, `check/names.json` and the tables too: CC BY 4.0. The pages are not under our license: they belong to the publisher and stand under the [terms of the portal](https://data.gov.il/he/terms-of-use), whose list gives them as "Other (Open)"; name the National Digital Agency (Israel), data.gov.il, as their source. Specimeta is operated by Lawrence Corporate Translations Ltd, Israel.
