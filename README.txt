# Indigenous Knowledge Library

## Setup instructions
- Extract the zip achive
- Make sure your commandline is in the directory with run.py before executing the next steps
- Create a virtual environment: python -m venv .venv
- Activate the virtual environment (Windows/Powershell): ./.venv/scripts/activate.ps1
- Install dependencies: pip install -r requirements.txt
- Run the database script:
    - In command prompt/powershell run: mysql -u root -p
    - Then run in mysql: source project/database.sql
- Start the site with "python run.py"

This database script creates a 'library' user that the site uses. This user only has SELECT, INSERT, UPDATE, DELETE privileges.

## Users
|Email                 |Role          |Review Articles|Manage Articles|Manage Users|View Restricted|Request Review|Delete|Approve|
|----------------------|--------------|---------------|---------------|------------|---------------|--------------|------|-------|
|admin@example.com     |Library Admin | Yes           | Yes           | Yes        | Yes           | Yes          | Yes  | Yes   |
|reviewer@example.com  |Reviewer      | Yes           | No            | No         | Yes           | Yes          | No   | No    |
|digitizer@example.com |Library Staff | No            | Yes           | No         | No            | No           | No   | No    |
|public1@example.com   |Public        | No            | No            | No         | No            | Yes          | No   | No    |

** All test users have the same password: "password" **

New users created default to the Public group.
