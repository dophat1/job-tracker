# Job Application Tracker

A Streamlit dashboard for recording job applications, editing their status, and viewing trends. It requires a PostgreSQL `DATABASE_URL` so deployed updates are always written to persistent storage instead of Streamlit Cloud's temporary filesystem.

## Run locally

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

`DATABASE_URL` is required. Do not run `seed_data.py` against a database containing real applications: it adds 100 demo records to an empty database.

The app also loads local `.env.local` and `.env` files. Neon CLI's `neon init` writes `.env.local`; both files are ignored by Git. An already-set environment variable takes precedence.

## Use hosted PostgreSQL

1. Create a PostgreSQL database with a managed provider, such as [Neon](https://neon.com/docs/connect/connect-from-any-app). Copy its PostgreSQL connection string. Keep the password and connection string out of Git.
2. For a local run in PowerShell, set the variable in the same terminal before starting Streamlit:

   ```powershell
   $env:DATABASE_URL = "postgresql://USER:PASSWORD@HOST/DATABASE?sslmode=require"
   streamlit run app.py
   ```

3. To move applications already saved in local SQLite, run this **once** from a machine that has `data/applications.db` and `DATABASE_URL` set:

   ```powershell
   python migrate_sqlite_to_postgres.py
   ```

   The import keeps IDs and skips IDs already present, so it can be retried. It does not delete the local file. Check your records in the app after importing.

4. In Streamlit Community Cloud, set a root-level secret under your app's **Settings → Secrets** (or **Advanced settings → Secrets** during deployment):

   ```toml
   DATABASE_URL = "postgresql://USER:PASSWORD@HOST/DATABASE?sslmode=require"
   ```

   Root-level Streamlit secrets are exposed as environment variables. Redeploy the code in this repository with `app.py` as the entry point, save the secret, and reboot the app. The app creates the `applications` table on first run and displays **Persistent storage: Neon PostgreSQL** in the sidebar when the connection is active.

The database persists independently of the app host. If `DATABASE_URL` is missing, the app now stops with a setup error instead of appearing to save into temporary storage. Keep the deployed app private or add authentication, since anyone who can open it can edit or delete applications.

## Project files

- `db/database.py`: connection selection and table setup
- `db/queries.py`: application reads and writes
- `migrate_sqlite_to_postgres.py`: one-time SQLite import
- `pages/`: add, edit, list, and insights pages
- `seed_data.py`: optional demo data only

See [Streamlit's secrets guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management) for deployment details.
