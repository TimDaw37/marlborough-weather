# Pre-Publish Verification Checklist

Before pushing this repository to GitHub (and before submitting the manuscript to *WANHM* or emailing the CEDA bug report), work through these quick checks:

## 1. Author & repo details

These are now filled in (Tim Daw, Sarsen.org; repository `marlborough-weather` under TimDaw37). The local folder name is unchanged (`wiltshire-weather-bhl`).

- [x] `LICENSE` copyright: Tim Daw, Sarsen.org.
- [x] `CITATION.cff`: family-names Daw, given-names Tim, affiliation Sarsen.org; `repository-code` https://github.com/TimDaw37/marlborough-weather; `url` https://timdaw37.github.io/marlborough-weather/.
- [x] `README.md` and the report appendix give the GitHub and GitHub Pages URLs.

## 2. Visual & Interactive Verification
- [x] `docs/index.html` works in the browser (checked 1 December 2026).
  1. **Hero and WANHM 1954–1978** (the page opens by naming the archives, then WANHM as the key source not previously brought together; the 25-report table with summary and scan links, then the monthly heatmap; toggle Temp / Rain / Sun; click cells such as Jan 1963, Oct 1960, Jul 1976)
  2. **Evidence: 160-year climate (1865–2025)** (hover points/bars, toggle the **30-Yr WMO Normal**, try the preset era buttons and custom years; pick a **Trend view** a–e and tick *Same view for HadCET*)
  3. **Evidence: Preston 1865–1873** (switch between the 10-species composite and individual species)
  4. **Evidence: MIDAS audit & rural neighbours** (test the one-click CSV download buttons)
  5. **Contents** at the foot of the page: every public file is linked (check the count against `git ls-files` before publishing).
- [ ] Spot-check the figures in `charts/` (`fig1`, `fig2`, `fig5`–`fig9`), the sample checks in `VERIFY_SAMPLES.md`, and the full manuscript `WANHM_Weather_Records_Report.md`.
- [x] WANHM wording decided (1 December 2026): the verbatim transcription stays local (only `articles/wanham_weather_reports_1954_1978.md` is in `.gitignore`); the public file is `articles/wanham_weather_1954_1978_summaries.md` (own-words summaries, at most one quotation under 25 words per year, page scan links, numeric figures). The public data files carry numbers and short labels only; the JSON has no narrative text.
- [ ] Review `CEDA_MIDAS_00891_Marlborough_Bug_Report.md` before emailing `support@ceda.ac.uk`.

## 3. Publish to GitHub & Enable GitHub Pages
Run from the local repository root (`wiltshire-weather-bhl`). Create the empty GitHub repository `TimDaw37/marlborough-weather` first if it does not already exist, then:

```powershell
git status
git add .
git commit -m "Initial release: Marlborough weather archive (1865-2025)"
git remote add origin https://github.com/TimDaw37/marlborough-weather.git
git push -u origin main
```

Then in GitHub → **Settings → Pages**:
- **Source:** `Deploy from a branch`
- **Branch:** `main` → Folder: `/docs` → **Save**

The interactive climate explorer will be live at `https://timdaw37.github.io/marlborough-weather/` within about a minute.
