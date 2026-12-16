# 🌷 CAREWISE Educators

**A simple app for women educators to record, track and understand the challenges they face at work.**
Built for women teachers in schools and junior colleges, and women faculty in colleges and universities.
It supports **UN SDG 5 (Gender Equality), SDG 8 (Decent Work), SDG 4 (Quality Education),
SDG 3 (Good Health) and SDG 10 (Reduced Inequalities)**.

![Home screen](docs/screenshot-home.png)

| Page | What it does |
|---|---|
| 🏠 Home | Key numbers, how to use the app in 3 steps, and a warning when serious challenges stay open too long. |
| 📝 Log a challenge | A 2-minute form: type of challenge (10 areas, 46 specific issues), severity, description, who it was reported to, stress level, work hours. You can stay anonymous. No names are stored. |
| 🔄 Track & update | Search and filter records, then move each one through **Open → In Progress → Escalated → Resolved / Closed - Unresolved**, with action taken, outcome notes and satisfaction. High/critical cases open for more than 30 days are flagged. |
| 📊 Dashboard | 6 key numbers, plain-language insights and 9 interactive charts: challenges by type, status mix, monthly trend, severity heatmap, days to resolve, resolution rate by reporting channel, stress by role, top districts and institution types. Filter by date, state, institution and type. |
| 📁 Data & export | Download everything as CSV or Excel (for Excel / Power BI), upload your own CSV or Excel, or reset to the sample data. |
| 🆘 Help & resources | Helplines (112, 181, NCW 14490, Tele-MANAS 14416, Cyber crime 1930), POSH Act / ICC rights and tips for getting a challenge resolved. |

The app starts with **1,000 synthetic (made-up) challenge records** from 380 imaginary educators across
8 states (Jan 2025 to Nov 2026), so the dashboard has data from the first minute.

![Dashboard](docs/screenshot-dashboard.png)

---

## 📁 What is in this folder

```
CAREWISE-Educators/
├── app.py                  ← the main app
├── run_on_windows.bat      ← double-click to run on Windows (recommended)
├── requirements.txt        ← Python packages the app needs
├── .python-version         ← Python version for cloud hosting
├── .streamlit/config.toml  ← colours and settings
├── modules/                ← app code (lists, data storage, charts, synthetic data generator)
├── sample_data/
│   ├── CAREWISE_Educator_Challenges_1000.csv   ← the 1,000-row synthetic dataset
│   └── CAREWISE_Educator_Challenges_1000.xlsx  ← same data for Excel / Power BI (+ data dictionary sheet)
├── data/                   ← your saved records (challenges.csv is created on first run)
└── docs/                   ← screenshots
```

---

## PART A: Unzip the folder (Windows)

1. Find **CAREWISE-Educators.zip** in your **Downloads** folder.
2. **Right-click** it and choose **Extract All…**, then click **Extract**.
3. Move the extracted **CAREWISE-Educators** folder somewhere simple, such as **Documents**.
   ⚠️ Do not run the app from inside the ZIP. Always extract first.

## PART B: Run it on your Windows computer

**One-time setup: install Python**
1. Go to **https://www.python.org/downloads/** and download **Python 3.12** (3.10 to 3.13 also work).
2. Run the installer. On the **first screen, tick "Add python.exe to PATH"**, then click **Install Now**.
3. Restart your computer.

**Every time you want to use the app**
1. Open the **CAREWISE-Educators** folder.
2. **Double-click `run_on_windows.bat`.** A black window opens and shows 4 steps:
   - [1/4] finds Python and checks the version,
   - [2/4] creates a private `.venv` folder for the app's packages (first time only),
   - [3/4] installs the packages (first time takes 2 to 5 minutes, needs internet),
   - [4/4] starts the app.
3. Your browser opens at **http://localhost:8501**. If it does not, type that address into Chrome or Edge.
4. **Keep the black window open** while you use the app. Close it when you are done.

If Windows shows "Windows protected your PC", click **More info → Run anyway** (the .bat file is plain text;
you can open it in Notepad to see exactly what it does).

**Mac / Linux:** open Terminal in the folder and run
`python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/streamlit run app.py`

## PART C: Put it online free (Streamlit Community Cloud)

1. Create a free account at **https://github.com**, click **+ → New repository**, name it `carewise-educators`,
   choose **Public**, and click **Create repository**.
2. Click **uploading an existing file**, open the CAREWISE-Educators folder, press **Ctrl + A** and drag
   everything into the page. (`app.py` must be at the top level.) Click **Commit changes**.
   - Do not upload the `.venv` folder if you already ran the app on your PC.
3. Go to **https://share.streamlit.io**, click **Continue with GitHub**, then **Create app**.
4. Choose your repository, branch **main**, main file **app.py**, and click **Deploy**.
5. After 2 to 3 minutes you get a link like `https://carewise-educators.streamlit.app` to share.

⚠️ **Important about online data:** free Streamlit Cloud does not keep files forever. New records saved online
can disappear when the app restarts. Use **Data & export → Download Excel** regularly, or use the Windows
version for real record keeping.

## PART D: Use the data in Excel or Power BI

- Open `sample_data/CAREWISE_Educator_Challenges_1000.xlsx` (sheet **Challenges** has the data, sheet
  **Data dictionary** explains every column).
- In Power BI Desktop: **Get data → Excel workbook → choose the file → tick "Challenges" → Load**.
- To use your own records, go to **Data & export → Download Excel (.xlsx)** in the app and load that file instead.
- Want a fresh synthetic dataset? In the folder run `.venv\Scripts\python -m modules.synthetic`
  (change `seed=42` in `modules/synthetic.py` for different random data).

---

## 🛠️ If something goes wrong

| What you see | What to do |
|---|---|
| "Python was not found" | Install Python 3.12 (Part B) and tick **Add python.exe to PATH**. Restart the PC. |
| Typing `python` opens the Microsoft Store | Windows Settings → Apps → Advanced app settings → App execution aliases → switch **off** both "python" entries. |
| "Your Python version is not supported" | Install Python 3.12. Very new versions (3.15+) may not have all packages yet. |
| "Installing the packages failed" | Check your internet. On college/office Wi-Fi try mobile data. Delete the `.venv` folder and double-click the .bat again. |
| "app.py was not found" | You are inside the ZIP. Right-click the ZIP → Extract All, then run the .bat in the extracted folder. |
| "Could not save … open in Excel" | Close `data/challenges.csv` in Excel, then save again in the app. |
| The browser opens at 8502 instead of 8501 | The app is probably already running in another black window. Close the extra window; both work. |
| The page looks stuck | Press **F5** to refresh the browser. Your saved records are not lost. |
| Want to start over | **Data & export → tick the box → Reset to sample data.** |

---

## 🔒 Privacy and safety

- No names are collected. Educators use an optional code (e.g. EDU-1001) or stay anonymous.
- Records stay in `data/challenges.csv` on your own computer. Nothing is sent anywhere.
- Dashboard charts hide any group with fewer than 5 records, so individuals cannot be identified.
- CAREWISE is for record keeping and awareness. It is not legal advice and does not file complaints for you.
  For sexual harassment at work, approach your **Internal Committee (ICC)** or **SHe-Box** (shebox.wcd.gov.in).
  In an emergency, call **112**.

## 📊 About the synthetic dataset

All 1,000 records are computer-generated for practice and demos. They include realistic patterns you can
discover in the dashboard: unreported challenges are rarely resolved, Internal Committee (POSH) complaints
are resolved most often, guest/contract lecturers raise more pay issues, rural educators raise more commute and
facility issues, and exam months (March, October and November) are busier.

Tested in Chrome with Python 3.13 on Streamlit 1.45, 1.50, 1.55 and 1.68, pandas 2.2 and 3.0, and plotly 5.22 and 7.2.
