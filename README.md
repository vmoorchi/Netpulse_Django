# NetPulse Django Backend and Admin

This is an independent Django implementation of the NetPulse network-monitoring
scenario. It uses Django's default SQLite database and the built-in Django
Admin for device management.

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
python manage.py test devices
```

Create and apply database migrations:

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
```

The project creates a fresh `db.sqlite3` in the workspace root. No external or
previous NetPulse database is used.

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

Device.objects.create(
    device_id="RTR-001",
    device_name="Core Router",
    device_type=Device.DeviceType.ROUTER,
    ip_address="192.0.2.1",
    location="Network room",
)
Device.objects.filter(status=Device.Status.ONLINE)
Device.objects.get(device_id="RTR-001")
```

## Admin

Create an administrator interactively; Django will prompt for the username,
email address, and password. Do not put credentials in source code:

```powershell
python manage.py createsuperuser
```

Start the development server and open the admin site:

```powershell
python manage.py runserver
```

Visit <http://127.0.0.1:8000/admin/> and sign in with the superuser you created.
The Devices section provides Django Admin's default create, view, update, and
delete functionality, along with ID ordering, search by device ID/name/IP, and
filters for device type and status.
