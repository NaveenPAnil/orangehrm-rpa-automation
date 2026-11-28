# OrangeHRM – Dashboard-Driven RPA Automation

## Project Overview

A dashboard-driven Robotic Process Automation (RPA) application developed using Python, Flask and Selenium to automate employee onboarding and data extraction in the OrangeHRM web application.

The application provides a user-friendly dashboard for entering login credentials and employee details, triggering browser automation, verifying employee creation, extracting employee records and downloading the extracted data as a CSV file.

## Objectives

- Automate employee onboarding through a web-based dashboard.
- Eliminate repetitive manual data entry.
- Verify successful employee creation.
- Extract employee records across multiple pages.
- Provide meaningful execution results and error messages.
- Maintain reliable, modular and reusable automation code.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Automation and application logic |
| Flask | Web application backend |
| Selenium WebDriver | Browser automation |
| Pandas | Data processing and CSV export |
| HTML5 | Dashboard structure |
| CSS3 | Dashboard styling |
| JavaScript | Form submission and loading indicators |
| Python-dotenv | Environment configuration |
| Python Logging | Execution logging and troubleshooting |

## Key Features

- Dashboard-driven automation
- Dynamic login credentials
- Employee input validation
- Automated OrangeHRM authentication
- Employee creation and verification
- Duplicate employee ID detection
- Multi-page employee data extraction
- CSV export and download
- Visible and headless browser execution
- Timestamped activity logs
- Failure screenshots
- Exception handling and browser cleanup
- Responsive dashboard interface

## Automation Workflow

1. Enter login credentials and employee details in the dashboard.
2. Submit the automation request.
3. Initialize the Chrome browser.
4. Navigate to OrangeHRM.
5. Authenticate using the supplied credentials.
6. Navigate to the PIM module.
7. Create the employee.
8. Verify the employee using the employee ID.
9. Extract employee records.
10. Export the extracted data to CSV.
11. Log out and close the browser.
12. Display execution results on the dashboard.

## Prerequisites

- Python 3
- Google Chrome
- Internet connection
- pip package manager

## Installation and Setup

### 1. Open the project directory

```bash
cd orangehrm_rpa
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Generate a secret key using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Update the `SECRET_KEY` value in the `.env` file.

### 6. Start the application

```bash
python app.py
```

Open the following URL in a web browser:

http://127.0.0.1:5000

## Demo Credentials

OrangeHRM public demo credentials:

- Username: Admin
- Password: admin123

Credentials are entered through the dashboard and are not hardcoded in the automation script.

## Usage

Enter valid login credentials, first name, last name and a unique employee ID.

Select headless mode if browser interaction should run without a visible Chrome window.

Click **Run Automation** and wait for execution to complete.

The dashboard displays the execution status, verified employee details, execution duration, extracted employee records and activity logs.

Click **Download CSV** to download the extracted data after successful export.

## Testing

Individual automation modules can be tested using the following commands:

```bash
python test_browser.py
python test_login.py
python test_employee.py
python test_extraction.py
```

The following scenarios were tested during development:

- Successful authentication
- Invalid credentials
- Employee creation
- Duplicate employee ID rejection
- Employee verification
- Employee data extraction
- CSV export and download
- Visible browser execution
- Headless browser execution
- Logout and browser cleanup

## Error Handling

The application uses explicit Selenium waits, input validation, exception handling, execution logging and failure screenshots to improve automation reliability.

Browser cleanup is performed after execution, including failure scenarios.

## Output Files

- `exports/employees.csv` – Extracted employee records
- `logs/automation.log` – Runtime execution logs
- `screenshots/` – Dashboard screenshots and automation failure screenshots

## Dashboard Screenshots

### Before Execution

![Dashboard Before Execution](screenshots/dashboard_before.png)

### After Execution

![Dashboard After Execution](screenshots/dashboard_after.png)

### Extracted Employee Records

![Employee Records](screenshots/dashboard_after_1.png)

## Conclusion

This project demonstrates dashboard-driven RPA using Python, Flask and Selenium, with a focus on modular automation, employee verification, data extraction, exception handling and a professional user interface.
