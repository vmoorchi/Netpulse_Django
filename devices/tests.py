from django.test import TestCase

from django.contrib import admin
from django.db import IntegrityError, transaction

from .admin import DeviceAdmin
from .models import Device


class DeviceModelTests(TestCase):
    def setUp(self):
        self.device_data = {
            "device_id": "RTR-001",
            "device_name": "Core Router",
            "device_type": Device.DeviceType.ROUTER,
            "ip_address": "192.0.2.1",
            "location": "Network room",
        }

    def test_status_defaults_to_online(self):
        device = Device.objects.create(**self.device_data)

        self.assertEqual(device.status, Device.Status.ONLINE)

    def test_device_id_must_be_unique(self):
        Device.objects.create(**self.device_data)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Device.objects.create(
                    **{**self.device_data, "device_name": "Duplicate ID"}
                )

    def test_string_representation_includes_id_and_name(self):
        device = Device.objects.create(**self.device_data)

        self.assertEqual(str(device), "RTR-001 - Core Router")


class DeviceAdminTests(TestCase):
    def test_device_is_registered_with_expected_admin_options(self):
        self.assertTrue(admin.site.is_registered(Device))

        device_admin = admin.site._registry[Device]
        self.assertIsInstance(device_admin, DeviceAdmin)
        self.assertEqual(
            device_admin.list_display,
            (
                "device_id",
                "device_name",
                "device_type",
                "ip_address",
                "status",
                "location",
            ),
        )
        self.assertEqual(
            device_admin.search_fields,
            ("device_id", "device_name", "ip_address"),
        )
        self.assertEqual(device_admin.list_filter, ("device_type", "status"))
        self.assertEqual(device_admin.ordering, ("device_id",))
