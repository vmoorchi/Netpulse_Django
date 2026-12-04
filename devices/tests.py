from django.test import TestCase

from django.contrib import admin
from django.db import IntegrityError, transaction
from django.urls import reverse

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


class DeviceFrontendTests(TestCase):
    def setUp(self):
        Device.objects.create(
            device_id="RTR-001",
            device_name="Core Router",
            device_type=Device.DeviceType.ROUTER,
            ip_address="192.0.2.1",
            status=Device.Status.ONLINE,
            location="North Hall",
        )
        Device.objects.create(
            device_id="SW-002",
            device_name="Access Switch",
            device_type=Device.DeviceType.SWITCH,
            ip_address="192.0.2.2",
            status=Device.Status.OFFLINE,
            location="South Hall",
        )
        Device.objects.create(
            device_id="SRV-003",
            device_name="Backup Server",
            device_type=Device.DeviceType.SERVER,
            ip_address="192.0.2.3",
            status=Device.Status.ONLINE,
            location="North Hall",
        )

    def test_dashboard_shows_dynamic_device_and_location_counts(self):
        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_devices"], 3)
        self.assertEqual(response.context["online_devices"], 2)
        self.assertEqual(response.context["offline_devices"], 1)
        self.assertEqual(response.context["location_count"], 2)
        self.assertContains(response, reverse("device_list"))

    def test_inventory_lists_device_fields(self):
        response = self.client.get(reverse("device_list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["devices"]), 3)
        for field in (
            "RTR-001",
            "Core Router",
            "Router",
            "192.0.2.1",
            "Online",
            "North Hall",
        ):
            self.assertContains(response, field)
        self.assertContains(response, reverse("admin:devices_device_add"))

    def test_inventory_searches_name_id_ip_and_location(self):
        for search_term in ("Core Router", "SW-002", "192.0.2.3", "South Hall"):
            with self.subTest(search_term=search_term):
                response = self.client.get(
                    reverse("device_list"), {"q": search_term}
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(len(response.context["devices"]), 1)

    def test_inventory_filters_by_type_and_status(self):
        response = self.client.get(
            reverse("device_list"),
            {
                "device_type": Device.DeviceType.ROUTER,
                "status": Device.Status.ONLINE,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["devices"].values_list("device_id", flat=True)),
            ["RTR-001"],
        )
        self.assertEqual(
            response.context["selected_type"], Device.DeviceType.ROUTER
        )
        self.assertEqual(
            response.context["selected_status"], Device.Status.ONLINE
        )

    def test_inventory_ignores_invalid_filter_choices_safely(self):
        response = self.client.get(
            reverse("device_list"),
            {"device_type": "' OR 1=1 --", "status": "unknown"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["devices"]), 3)
        self.assertEqual(response.context["selected_type"], "")
        self.assertEqual(response.context["selected_status"], "")

    def test_inventory_shows_empty_state_when_no_devices_match(self):
        response = self.client.get(reverse("device_list"), {"q": "not found"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["devices"]), 0)
        self.assertContains(response, "No devices found")
