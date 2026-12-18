<div align="center">

# Data With Jemel

**An interactive COVID-19 analytics dashboard, CRUD manager, and Gemini AI assistant built with Python, SQLite, and Streamlit.**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Demo Video](https://livemdxac-my.sharepoint.com/:v:/g/personal/jg1274_live_mdx_ac_uk/IQAQQBmF2-qETJSIKsjtmmSBAcclhMiRDxed6-ktLy8zHk0?e=p4G1px) 

<img src="image.png" alt="Dashboard screenshot" width="800">

</div>

---

## About

This web application fetches country-level COVID-19 statistics into a local SQLite database, allowing authenticated users to search records, visualize regional trends, manage entries, and query insights through a Gemini AI assistant. It is designed for students, researchers, and public health analysts who need an interactive dashboard to explore global case data.

## Features

- **Secure login** – registration and sign-in with bcrypt-hashed passwords
- **SQLite database** – full CRUD using parameterised queries
- **Data page** – filters, metrics and charts built with Streamlit
- **AI chat page** – ask questions about the data using *Google Gemini (gemini-3.5-flash-lite)*
- **External data** – fetched and loaded automatically from *the disease.sh COVID-19 REST API*

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3.11 |
| Web app | Streamlit |
| Database | SQLite |
| Security | bcrypt, Streamlit secrets |
| Data | pandas, requests |
| AI | Gemini API |

## Getting Started

**Prerequisites:** Python 3.11+ and Git.

```bash
git clone https://github.com/Jemel-so/CST1510_CW2.git
cd CST1510_CW2
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py               # download the data
python load_data.py                # load it into the database
python -m pytest tests             # run the automated tests
streamlit run main.py

```

### Configuration

API keys are stored in `.streamlit/secrets.toml`. **Never commit this file.**

```toml
AI_API_KEY = "your-key-here"
```

## Usage

1. **Register** a new account and **log in**.
2. Open the **Data** page to explore, filter and chart the data.
3. Add, edit or delete records.
4. Open the **Ask AI** page to ask questions about the data.

<img src="image-1.png" alt="Login page" width="400"> <img src="image-2.png" alt="Chat AI page" width="400">

## Project Structure

```text
CST1510_CW2/
├── main.py              # Streamlit entry point (login & registration)
├── pages/
│   ├── 1_Data.py        # Data explorer, search, filters & sorting
│   ├── 2_Dashboard.py   # KPI metrics & Top-15 analytics charts
│   ├── 3_Manage.py      # Create, update & delete records (CRUD)
│   └── 4_Ask_AI.py      # Gemini AI data assistant chat page
├── app_model/
│   ├── __init__.py      # Package initialiser
│   ├── ai.py            # Dataset summary & Google Gemini integration
│   ├── db.py            # SQLite database connection
│   ├── records.py       # CSV loader & parameterised CRUD queries
│   ├── schema.py        # Database table definitions
│   ├── session.py       # Streamlit session state & login guards
│   └── users.py         # User registration & bcrypt password hashing
├── DATA/
│   └── raw.csv          # Downloaded COVID-19 country dataset
├── tests/
│   └── test_projects.py # Automated offline pytest unit tests
├── .streamlit/
│   └── secrets.toml     # API keys (not committed)
├── fetch_data.py        # Fetches COVID-19 data from disease.sh API
├── load_data.py         # Loads raw.csv into SQLite database
├── requirements.txt     # Python dependencies
├── .gitignore           # Whitelist ignoring secrets.toml and app.db
└── README.md
```

## Security

- Passwords are hashed and salted with **bcrypt**; plain-text passwords are never stored.
- All SQL uses **parameterised queries** to prevent SQL injection.
- API keys are kept in `.streamlit/secrets.toml`, which is listed in `.gitignore`.
- Protected pages check `st.session_state` and redirect logged-out users to the login page.



## Author

**Jemel Gosling-Morgan** · M01115986 · [GitHub](https://github.com/jemel-so)
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** [disease.sh COVID-19 API](https://disease.sh/v3/covid-19/countries)
- **Libraries:** [requests](https://docs.python-requests.org/en/latest/index.html),  [Streamlit](https://docs.streamlit.io/), [bcrypt](https://pypi.org/project/bcrypt/), [pandas](https://pandas.pydata.org/)
- **Generative AI:**In-app AI feature:** The Ask AI page (`app_model/ai.py`) integrates the Google Gemini API (`gemini-3.5-flash-lite`) via the `google-genai` SDK to answer user questions about the dataset.
- **Development assistance:** Google Gemini was used during development for debugging `pytest` import errors
