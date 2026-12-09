# AIF-C01 Practice Studio

## Deploy to GitHub Pages

The repository includes `.github/workflows/deploy-pages.yml`. It runs manually only; pushing changes does not publish them.

1. Commit and push the website folder and workflow to the repository's default branch. Keep the PDFs ignored.
2. In the GitHub repository, select **Settings → Pages → Build and deployment → Source → GitHub Actions**.
3. Open **Actions → Deploy practice website to GitHub Pages → Run workflow**, select the default branch, and run it when ready to publish.
4. The workflow checks both question banks and practice flows, then publishes only `practice-exam/dist`. Find the live URL in the deployment job or **Settings → Pages**.

To publish later updates, push them and run the workflow again. No build or PDF upload is required. Browser progress on localhost does not transfer to the hosted address. Standard GitHub Pages hosting makes the website publicly accessible; it does not add a sign-in screen.

585 questions imported from the English PDF: 547 auto-scored choice questions and 38 visual questions with source images and self-assessment. Includes practice and timed mock exams, exact multiple-answer scoring, bookmarks, flags, missed-question retry, and browser-local progress.

## Run locally

From this directory:

```sh
python3 -m http.server 8765 --directory dist --bind 127.0.0.1
```

Open http://127.0.0.1:8765. Run `node check.cjs` to validate data, assets, and core practice flows. No build or dependency installation is needed.

Progress is stored on the current browser and origin. Source answer keys are reproduced without independent verification. Mock exam percentages are practice accuracy, not AWS scaled scores. Visual questions are available in practice mode and excluded from timed mocks.

The import script is `../scripts/extract_questions.py` and requires PyMuPDF. It repairs an out-of-order Q453 heading in the original PDF.

## Languages

Use the header language selector for English or Simplified Chinese. All 585 questions are aligned by question ID; switching languages preserves the current session, answers, bookmarks, flags, and history. The selected language is remembered in the current browser. Original visual diagrams are preserved as printed in each PDF; some diagrams in the Chinese PDF contain English.

Chinese import: `../scripts/extract_chinese.py` (PyMuPDF). It repairs omitted OCR option labels and uses visually checked boundaries for five image-only solution headings. All 547 choice answer keys and option letters are checked against the English bank. Changes were made locally only.
