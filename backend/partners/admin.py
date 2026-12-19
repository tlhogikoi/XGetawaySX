from django.contrib import admin

from .models import Partner


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "city", "gallery_status", "enquiry_status", "booking_status")
    list_filter = ("category", "gallery_status", "enquiry_status", "booking_status", "province")
    search_fields = ("name", "city", "owner__email")
    readonly_fields = ("created_at", "updated_at")


from .models import DestinationPage, ExperienceCollection


@admin.register(DestinationPage)
class DestinationPageAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "province", "country", "is_published", "display_order")
    list_filter = ("is_published", "province", "country")
    search_fields = ("name", "slug", "city", "province")
    filter_horizontal = ("partners",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ExperienceCollection)
class ExperienceCollectionAdmin(admin.ModelAdmin):
    list_display = ("title", "destination", "is_published", "display_order")
    list_filter = ("is_published", "destination")
    search_fields = ("title", "slug", "summary")
    filter_horizontal = ("partners",)
    prepopulated_fields = {"slug": ("title",)}


from .models import PartnerEnquiry, TripPlan, TripPlanItem


class TripPlanItemInline(admin.TabularInline):
    model = TripPlanItem
    extra = 0
    autocomplete_fields = ("partner",)


@admin.register(TripPlan)
class TripPlanAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "owner", "start_date", "end_date", "updated_at")
    search_fields = ("title", "owner__email")
    list_filter = ("start_date", "end_date")
    inlines = (TripPlanItemInline,)


@admin.register(PartnerEnquiry)
class PartnerEnquiryAdmin(admin.ModelAdmin):
    list_display = ("id", "partner", "customer", "status", "created_at", "responded_at")
    list_filter = ("status", "created_at")
    search_fields = ("partner__name", "customer__email", "message")
    readonly_fields = ("created_at", "updated_at", "responded_at")

from .models import PartnerAvailability, ReservationRequest, PartnerFinancialSettings, ReservationPayment, PartnerCommissionLedger


@admin.register(PartnerAvailability)
class PartnerAvailabilityAdmin(admin.ModelAdmin):
    list_display = ("partner", "date", "capacity", "booked_count", "is_open", "price_per_guest", "currency")
    list_filter = ("is_open", "currency", "date")
    search_fields = ("partner__name",)


@admin.register(ReservationRequest)
class ReservationRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "booking_reference", "partner", "customer", "start_date", "end_date", "status", "guests")
    list_filter = ("status", "start_date", "created_at")
    search_fields = ("booking_reference", "partner__name", "customer__email")
    readonly_fields = ("booking_reference", "quoted_total", "quoted_deposit", "quoted_currency", "quoted_at", "created_at", "updated_at", "responded_at")


@admin.register(PartnerFinancialSettings)
class PartnerFinancialSettingsAdmin(admin.ModelAdmin):
    list_display = ("partner", "deposit_type", "deposit_value", "deposit_due_hours", "balance_due_days_before", "balance_installment_count", "balance_installment_interval_days", "commission_rate", "currency", "updated_at")
    list_filter = ("deposit_type", "currency")
    search_fields = ("partner__name",)


@admin.register(ReservationPayment)
class ReservationPaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "reservation", "partner", "customer", "kind", "status", "amount", "currency", "provider")
    list_filter = ("status", "kind", "provider", "currency")
    search_fields = ("provider_reference", "reservation__booking_reference", "partner__name", "customer__email")
    readonly_fields = ("reservation", "customer", "partner", "kind", "status", "amount", "currency", "idempotency_key", "provider", "checkout_session_id", "checkout_url", "provider_reference", "failure_reason", "created_at", "updated_at", "captured_at")


@admin.register(PartnerCommissionLedger)
class PartnerCommissionLedgerAdmin(admin.ModelAdmin):
    list_display = ("payment", "partner", "gross_amount", "commission_rate", "commission_amount", "partner_net_amount", "status")
    list_filter = ("status", "created_at")
    search_fields = ("partner__name", "payment__provider_reference")
    readonly_fields = ("payment", "partner", "gross_amount", "commission_rate", "commission_amount", "partner_net_amount", "status", "created_at")



from .models import ReservationRefund, PartnerCommissionAdjustment, PaymentProviderEvent


@admin.register(ReservationRefund)
class ReservationRefundAdmin(admin.ModelAdmin):
    list_display = ("id", "payment", "amount", "currency", "status", "provider", "provider_reference", "reconciled_at")
    list_filter = ("status", "provider", "currency")
    search_fields = ("provider_reference", "payment__provider_reference", "payment__reservation__booking_reference")
    readonly_fields = ("payment", "amount", "currency", "status", "provider", "provider_reference", "idempotency_key", "provider_status", "reason", "reconciled_by", "reconciled_at", "created_at")


@admin.register(PartnerCommissionAdjustment)
class PartnerCommissionAdjustmentAdmin(admin.ModelAdmin):
    list_display = ("refund", "partner", "gross_refund", "commission_reversal", "partner_net_reversal", "created_at")
    readonly_fields = ("refund", "partner", "gross_refund", "commission_reversal", "partner_net_reversal", "created_at")


@admin.register(PaymentProviderEvent)
class PaymentProviderEventAdmin(admin.ModelAdmin):
    list_display = ("provider", "event_id", "signature_verified", "received_at", "processed_at")
    list_filter = ("provider", "signature_verified")
    search_fields = ("event_id", "payload_sha256")
    readonly_fields = ("provider", "event_id", "payload_sha256", "signature_verified", "received_at", "processed_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


from .models import ReservationCancellationRequest, ReservationNotification


@admin.register(ReservationCancellationRequest)
class ReservationCancellationRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "reservation", "customer", "status", "requested_at", "decided_by", "completed_at")
    list_filter = ("status", "requested_at")
    search_fields = ("reservation__booking_reference", "reservation__partner__name", "customer__email")
    readonly_fields = ("reservation", "customer", "reason", "status", "decision_note", "decided_by", "requested_at", "decided_at", "completed_at")


@admin.register(ReservationNotification)
class ReservationNotificationAdmin(admin.ModelAdmin):
    list_display = ("id", "recipient", "reservation", "event", "read_at", "created_at")
    list_filter = ("event", "read_at", "created_at")
    search_fields = ("recipient__email", "title", "message")
    readonly_fields = ("recipient", "reservation", "cancellation_request", "event", "title", "message", "read_at", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


from .models import RefundAuditEmail


@admin.register(RefundAuditEmail)
class RefundAuditEmailAdmin(admin.ModelAdmin):
    list_display = ("refund", "customer_email", "partner_email", "status", "attempts", "customer_sent_at", "partner_sent_at")
    list_filter = ("status", "created_at")
    search_fields = ("customer_email", "partner_email", "refund__provider_reference", "refund__payment__reservation__booking_reference")
    readonly_fields = (
        "refund", "customer_email", "partner_email", "status",
        "customer_sent_at", "partner_sent_at", "attempts", "last_error",
        "created_at", "updated_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


from .models import ReservationEmailDelivery


@admin.register(ReservationEmailDelivery)
class ReservationEmailDeliveryAdmin(admin.ModelAdmin):
    list_display = ("event", "event_key", "recipient_email", "recipient_role", "status", "attempts", "sent_at")
    list_filter = ("event", "status", "recipient_role", "created_at")
    search_fields = ("event_key", "recipient_email", "reservation__booking_reference")
    readonly_fields = (
        "reservation", "cancellation_request", "event", "event_key",
        "recipient_email", "recipient_role", "subject", "body", "status",
        "sent_at", "attempts", "last_error", "created_at", "updated_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


from .models import CustomerEmailPreference


@admin.register(CustomerEmailPreference)
class CustomerEmailPreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "marketing_opt_in", "updated_at")
    list_filter = ("marketing_opt_in", "updated_at")
    search_fields = ("user__email",)
    readonly_fields = ("user", "unsubscribe_token", "updated_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


from .models import ReservationQuote, ReservationQuoteItem


class ReservationQuoteItemInline(admin.TabularInline):
    model = ReservationQuoteItem
    extra = 0
    readonly_fields = ("description", "quantity", "unit_price", "line_total")


@admin.register(ReservationQuote)
class ReservationQuoteAdmin(admin.ModelAdmin):
    list_display = ("id", "reservation", "version", "status", "currency", "total_amount", "deposit_amount", "expires_at", "created_by")
    list_filter = ("status", "currency", "created_at")
    search_fields = ("reservation__partner__name", "reservation__customer__email")
    readonly_fields = ("reservation", "version", "status", "currency", "total_amount", "deposit_amount", "terms", "expires_at", "created_by", "responded_at", "created_at")
    inlines = (ReservationQuoteItemInline,)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


from .models import ReservationInstallment


@admin.register(ReservationInstallment)
class ReservationInstallmentAdmin(admin.ModelAdmin):
    list_display = ("reservation", "sequence", "kind", "amount", "currency", "due_at")
    list_filter = ("kind", "currency", "due_at")
    search_fields = ("reservation__booking_reference", "reservation__partner__name", "reservation__customer__email")
    readonly_fields = ("reservation", "sequence", "kind", "amount", "currency", "due_at", "created_at")


from .models import PartnerVerificationSubmission, PartnerVerificationEvent


@admin.register(PartnerVerificationSubmission)
class PartnerVerificationSubmissionAdmin(admin.ModelAdmin):
    list_display = ("partner", "legal_business_name", "status", "submitted_at", "reviewed_by", "reviewed_at")
    list_filter = ("status", "is_sole_proprietor", "submitted_at")
    search_fields = ("partner__name", "legal_business_name", "registration_number", "contact_email", "partner__owner__email")
    readonly_fields = ("partner", "submitted_at", "reviewed_by", "reviewed_at", "created_at", "updated_at")
    fields = (
        "partner", "legal_business_name", "registration_number", "is_sole_proprietor",
        "tax_number", "contact_person", "contact_email", "contact_phone",
        "physical_address", "document_checklist", "status", "submitted_at",
        "reviewed_by", "reviewed_at", "review_notes", "created_at", "updated_at",
    )


@admin.register(PartnerVerificationEvent)
class PartnerVerificationEventAdmin(admin.ModelAdmin):
    list_display = ("submission", "event_type", "actor", "created_at")
    list_filter = ("event_type", "created_at")
    search_fields = ("submission__partner__name", "actor__email", "event_type")
    readonly_fields = ("submission", "actor", "event_type", "details", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


from .models import PartnerVerificationDocument


@admin.register(PartnerVerificationDocument)
class PartnerVerificationDocumentAdmin(admin.ModelAdmin):
    list_display = ("submission", "document_type", "original_filename", "uploaded_by", "uploaded_at")
    list_filter = ("document_type", "uploaded_at")
    search_fields = ("submission__partner__name", "original_filename", "uploaded_by__email")
    readonly_fields = ("submission", "document_type", "file", "original_filename", "uploaded_by", "uploaded_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


from .models import OrganisedTrip, TripRegistration


@admin.register(OrganisedTrip)
class OrganisedTripAdmin(admin.ModelAdmin):
    list_display = (
        "title", "destination", "start_date", "end_date", "price_per_person",
        "currency", "capacity", "is_published", "registration_open",
    )
    list_filter = ("is_published", "registration_open", "country", "province", "start_date")
    search_fields = ("title", "destination", "province", "description")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Trip details", {"fields": ("title", "slug", "tagline", "description", "image_url")}),
        ("Destination & dates", {"fields": ("destination", "province", "country", "start_date", "end_date", "meeting_point")}),
        ("Pricing & capacity", {"fields": ("price_per_person", "currency", "capacity", "minimum_group_size", "registration_deadline")}),
        ("Publication", {"fields": ("is_published", "registration_open", "created_by")}),
        ("Audit", {"fields": ("created_at", "updated_at")}),
    )

    def save_model(self, request, obj, form, change):
        if not obj.created_by_id:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(TripRegistration)
class TripRegistrationAdmin(admin.ModelAdmin):
    list_display = ("trip", "traveller", "party_size", "status", "created_at")
    list_filter = ("status", "trip", "created_at")
    search_fields = ("trip__title", "traveller__email", "traveller__first_name", "traveller__last_name")
    readonly_fields = ("trip", "traveller", "party_size", "introduction", "interests", "created_at", "updated_at")
