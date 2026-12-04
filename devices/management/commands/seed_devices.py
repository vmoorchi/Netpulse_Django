from django.core.management.base import BaseCommand
from django.db import transaction

from devices.models import Device


SEED_DEVICES = (
    ("NP-RTR-CHN-01", "Chennai Core Router", Device.DeviceType.ROUTER, "10.10.1.1", Device.Status.ONLINE, "Chennai"),
    ("NP-RTR-BLR-01", "Bengaluru Edge Router", Device.DeviceType.ROUTER, "10.20.1.1", Device.Status.ONLINE, "Bengaluru"),
    ("NP-RTR-HYD-01", "Hyderabad WAN Router", Device.DeviceType.ROUTER, "10.30.1.1", Device.Status.OFFLINE, "Hyderabad"),
    ("NP-RTR-CBE-01", "Coimbatore Branch Router", Device.DeviceType.ROUTER, "10.40.1.1", Device.Status.ONLINE, "Coimbatore"),
    ("NP-RTR-MUM-01", "Mumbai Core Router", Device.DeviceType.ROUTER, "10.50.1.1", Device.Status.ONLINE, "Mumbai"),
    ("NP-SW-CHN-01", "Chennai Distribution Switch", Device.DeviceType.SWITCH, "10.10.2.1", Device.Status.ONLINE, "Chennai"),
    ("NP-SW-BLR-01", "Bengaluru Access Switch", Device.DeviceType.SWITCH, "10.20.2.1", Device.Status.OFFLINE, "Bengaluru"),
    ("NP-SW-HYD-01", "Hyderabad Distribution Switch", Device.DeviceType.SWITCH, "10.30.2.1", Device.Status.ONLINE, "Hyderabad"),
    ("NP-SW-CBE-01", "Coimbatore Access Switch", Device.DeviceType.SWITCH, "10.40.2.1", Device.Status.ONLINE, "Coimbatore"),
    ("NP-SW-MUM-01", "Mumbai Access Switch", Device.DeviceType.SWITCH, "10.50.2.1", Device.Status.ONLINE, "Mumbai"),
    ("NP-SRV-CHN-01", "Chennai DNS Server", Device.DeviceType.SERVER, "10.10.3.1", Device.Status.ONLINE, "Chennai"),
    ("NP-SRV-BLR-01", "Bengaluru Application Server", Device.DeviceType.SERVER, "10.20.3.1", Device.Status.ONLINE, "Bengaluru"),
    ("NP-SRV-HYD-01", "Hyderabad Backup Server", Device.DeviceType.SERVER, "10.30.3.1", Device.Status.OFFLINE, "Hyderabad"),
    ("NP-SRV-CBE-01", "Coimbatore File Server", Device.DeviceType.SERVER, "10.40.3.1", Device.Status.ONLINE, "Coimbatore"),
    ("NP-SRV-MUM-01", "Mumbai Monitoring Server", Device.DeviceType.SERVER, "10.50.3.1", Device.Status.OFFLINE, "Mumbai"),
)


class Command(BaseCommand):
    help = "Create the predefined NetPulse devices without changing existing records."

    def handle(self, *args, **options):
        created_count = 0
        with transaction.atomic():
            for device_id, name, device_type, ip, status, location in SEED_DEVICES:
                _, created = Device.objects.get_or_create(
                    device_id=device_id,
                    defaults={
                        "device_name": name,
                        "device_type": device_type,
                        "ip_address": ip,
                        "status": status,
                        "location": location,
                    },
                )
                created_count += int(created)
            total_count = Device.objects.count()

        self.stdout.write(
            self.style.SUCCESS(
                f"Created: {created_count}; existing: {len(SEED_DEVICES) - created_count}; "
                f"current total: {total_count}."
            )
        )
