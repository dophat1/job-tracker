# Job Application Tracker

An interactive dashboard for tracking job applications, built with Streamlit,
SQLite, and Plotly. Built as a data science portfolio project.

## Features

- **Add / Update** — form to log new applications and update status, notes,
  and response dates on existing ones.
- **Applications** — full searchable, filterable, editable table
  (`st.data_editor`) backed by SQLite.
- **Overview** — KPI tiles (total, active, interview rate, offer rate, avg.
  response time) and a status breakdown chart.
- **Insights** — application timeline (weekly/monthly), top companies
  applied to, and conversion/response rates.

All edits write straight to a local SQLite database and the dashboard
updates immediately — no manual refresh needed.

## Tech stack

- [Streamlit](https://streamlit.io) — UI and app framework
- [SQLite](https://www.sqlite.org) (via the standard library `sqlite3`) — storage
- [pandas](https://pandas.pydata.org) — data wrangling
- [Plotly](https://plotly.com/python/) — interactive charts
- [Faker](https://faker.readthedocs.io) — demo/seed data generation

## Project structure

```
job-tracker/
├── app.py                 # Overview page (entry point)
├── pages/
│   ├── 1_Add_Update.py    # Add new applications, update existing ones
│   ├── 2_Applications.py  # Full editable applications table
│   └── 3_Insights.py      # Timeline, company breakdown, conversion rates
├── db/
│   ├── database.py        # SQLite connection + schema
│   └── queries.py         # CRUD helper functions
├── utils/
│   ├── metrics.py          # KPI calculations
│   └── charts.py            # Plotly chart builders
├── seed_data.py            # Generates realistic demo data
├── requirements.txt
└── data/                    # SQLite file lives here (gitignored)
```

## Running locally

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python seed_data.py            # populate demo data (run once)
streamlit run app.py
```

## Data model

Each application is one row in a SQLite `applications` table:

| Column | Description |
|---|---|
| `company`, `role` | required |
| `date_applied` | required |
| `status` | Applied → Screening → Interview → Offer, or Rejected / Withdrawn / Ghosted |
| `work_form` | Onsite / Remote / Hybrid |
| `source` | LinkedIn, Referral, Company site, etc. |
| `location`, `salary_range`, `notes` | optional |
| `last_update`, `response_date` | tracked automatically on status changes |

## Future work

- CSV import/export
- Email/resume parsing to auto-log applications
- A simple model predicting response likelihood from application features
  (source, role, days since applied)

## Screenshot

_Add a screenshot or GIF of the Overview page here once deployed._
