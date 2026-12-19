from django.conf import settings
from django.db import migrations, models
import django.core.validators
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("partners", "0022_reservation_status_events"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="OrganisedTrip",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=180)),
                ("slug", models.SlugField(max_length=200, unique=True)),
                ("tagline", models.CharField(blank=True, max_length=240)),
                ("description", models.TextField()),
                ("destination", models.CharField(max_length=180)),
                ("province", models.CharField(blank=True, max_length=100)),
                ("country", models.CharField(default="South Africa", max_length=100)),
                ("start_date", models.DateField()),
                ("end_date", models.DateField()),
                ("meeting_point", models.CharField(blank=True, max_length=240)),
                ("image_url", models.URLField(blank=True)),
                ("price_per_person", models.DecimalField(decimal_places=2, max_digits=12, validators=[django.core.validators.MinValueValidator(0)])),
                ("currency", models.CharField(default="ZAR", max_length=3)),
                ("capacity", models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1)])),
                ("minimum_group_size", models.PositiveSmallIntegerField(default=1, validators=[django.core.validators.MinValueValidator(1)])),
                ("registration_deadline", models.DateField(blank=True, null=True)),
                ("is_published", models.BooleanField(default=False)),
                ("registration_open", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="created_organised_trips", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ("start_date", "title")},
        ),
        migrations.AddIndex(
            model_name="organisedtrip",
            index=models.Index(fields=["is_published", "registration_open", "start_date"], name="org_trip_public_idx"),
        ),
        migrations.AddConstraint(
            model_name="organisedtrip",
            constraint=models.CheckConstraint(condition=models.Q(("end_date__gte", models.F("start_date"))), name="org_trip_dates_valid"),
        ),
        migrations.AddConstraint(
            model_name="organisedtrip",
            constraint=models.CheckConstraint(condition=models.Q(("capacity__gte", models.F("minimum_group_size"))), name="org_trip_capacity_min"),
        ),
        migrations.CreateModel(
            name="TripRegistration",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("party_size", models.PositiveSmallIntegerField(default=1, validators=[django.core.validators.MinValueValidator(1)])),
                ("introduction", models.CharField(blank=True, max_length=500)),
                ("interests", models.CharField(blank=True, max_length=300)),
                ("status", models.CharField(choices=[("requested", "Registration requested"), ("confirmed", "Confirmed"), ("cancelled", "Cancelled")], default="requested", max_length=12)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("traveller", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="organised_trip_registrations", to=settings.AUTH_USER_MODEL)),
                ("trip", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="registrations", to="partners.organisedtrip")),
            ],
            options={"ordering": ("-created_at",)},
        ),
        migrations.AddConstraint(
            model_name="tripregistration",
            constraint=models.UniqueConstraint(fields=("trip", "traveller"), name="uniq_trip_traveller"),
        ),
        migrations.AddIndex(
            model_name="tripregistration",
            index=models.Index(fields=["trip", "status"], name="trip_reg_status_idx"),
        ),
    ]
