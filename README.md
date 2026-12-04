# NetPulse Django Backend and Admin

This is an independent Django implementation of the NetPulse network-monitoring
scenario. It uses Django's default SQLite database, a server-rendered frontend,
and the built-in Django Admin for device management.

## Requirements

- Python 3.14.7 (or a compatible Python version supported by the installed
  Django release)
- Windows PowerShell

## Setup on Windows

From the workspace root, create and activate the virtual environment:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation scripts, allow scripts for the current process
and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install the pinned dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Django commands

Run the application checks and tests:

```powershell
python manage.py check
python manage.py test
```

Start the application locally at `http://127.0.0.1:8085/`:

```powershell
python manage.py runserver 127.0.0.1:8085
```

The frontend routes are `/` for the overview dashboard, `/devices/` for the
searchable inventory, and `/admin/` for Django Admin. The dashboard counts
devices, their statuses, and distinct locations from the database. Inventory
search and type/status filters are read-only GET requests.

Create and apply database migrations:

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
```

The project creates a fresh `db.sqlite3` in the workspace root. No external or
previous NetPulse database is used.

## Seed device data

After applying migrations, add the predefined devices:

```powershell
python manage.py seed_devices
```

The command uses each unique device ID to create a device only if it does not
already exist. It does not update or delete existing records, and reports
created, existing seed ID, and current total counts. Running it again is safe.
On an empty database with no conflicting device IDs, the dashboard shows
15 devices: five each of Router, Switch, and Server; 11 Online and four
Offline across Chennai, Bengaluru, Hyderabad, Coimbatore, and Mumbai. With
existing records or matching IDs, the actual counts may differ.

## Device model and Django ORM

The `devices.Device` model stores a unique device ID, name, type, IP address,
online/offline status, location, and creation timestamp. Device type is Router,
Switch, or Server; status defaults to Online.

Use the Django shell to work with records through the ORM:

```powershell
python manage.py shell
```

```python
from devices.models import Device

Device.objects.all()
Device.objects.count()
Device.objects.filter(status=Device.Status.ONLINE)
Device.objects.filter(device_type=Device.DeviceType.ROUTER)
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="router")
```

The ORM translates these Python queries to SQL: `all()` retrieves rows,
`count()` uses `COUNT`, and `filter()` applies SQL `WHERE` conditions.
`__icontains` is a case-insensitive substring lookup. Querysets are evaluated
when their results are needed; these examples only read data.

## Admin

Create an administrator interactively; Django will prompt for the username,
email address, and password. Do not put credentials in source code:

```powershell
python manage.py createsuperuser
```

Start the development server and open the admin site:

```powershell
python manage.py runserver 127.0.0.1:8085
```

Visit <http://127.0.0.1:8085/admin/> and sign in with the superuser you created.
The Devices section provides Django Admin's default create, view, update, and
delete functionality, along with ID ordering, search by device ID/name/IP, and
filters for device type and status.

The frontend's Add Device button opens Django Admin's device creation form.

## Django MTV request flow

Django follows the Model-Template-View pattern: **browser -> URL -> view ->
model/ORM -> SQLite -> template -> browser**. The URL configuration routes the
request to a view; the view reads model data through the ORM; Django queries
SQLite; then the view renders a template with the results and returns the
HTML response to the browser.

## Screenshot checklist

- Overview dashboard showing the four live summary counts.
- Inventory showing device rows and the Add Device button.
- Inventory with a search and type/status filters applied.
- Django Admin device list with search and type/status filters applied.
- Django Admin Add Device form (sign in with your superuser first).

Do not include credentials or sensitive learner information in screenshots.
