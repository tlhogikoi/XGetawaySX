from datetime import datetime
from django.conf import settings
from django.core.mail import send_mail
from django.core.exceptions import ImproperlyConfigured
from django.shortcuts import get_object_or_404
from django.db.models import Q
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import FormParser, MultiPartParser
from django.http import FileResponse, Http404

from gallery.serializers import PublicGalleryStorySerializer
from gallery.views import PublicGalleryStoriesView
from .models import Partner
from .serializers import PublicPartnerSerializer


class PublicPartnerListView(ListAPIView):
    serializer_class = PublicPartnerSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        # Keep the approval restriction as the base queryset for every public search.
        queryset = Partner.objects.filter(
            gallery_status=Partner.ApprovalStatus.APPROVED
        )
        params = self.request.query_params
        search = params.get("q", "").strip()[:100]
        category = params.get("category", "").strip()
        city = params.get("city", "").strip()[:100]
        province = params.get("province", "").strip()[:100]
        country = params.get("country", "").strip()[:100]

        valid_categories = {value for value, _label in Partner.Category.choices}
        if category in valid_categories:
            queryset = queryset.filter(category=category)
        if city:
            queryset = queryset.filter(city__icontains=city)
        if province:
            queryset = queryset.filter(province__icontains=province)
        if country:
            queryset = queryset.filter(country__icontains=country)
        if params.get("enquiry_ready") == "true":
            queryset = queryset.filter(enquiry_status=Partner.ApprovalStatus.APPROVED)
        if params.get("booking_ready") == "true":
            queryset = queryset.filter(booking_status=Partner.ApprovalStatus.APPROVED)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(description__icontains=search)
                | Q(city__icontains=search)
                | Q(province__icontains=search)
            )
        return queryset.order_by("name")


class PublicPartnerDetailView(APIView):
    """Public profile with only Gallery-published stories and approved profile fields."""
    permission_classes = [AllowAny]

    def get(self, request, slug):
        partner = get_object_or_404(
            Partner.objects.filter(gallery_status=Partner.ApprovalStatus.APPROVED),
            slug=slug,
        )
        published_stories = PublicGalleryStoriesView().get_queryset().filter(
            media__partner=partner
        )
        return Response({
            **PublicPartnerSerializer(partner, context={"request": request}).data,
            "stories": PublicGalleryStorySerializer(
                published_stories, many=True, context={"request": request}
            ).data,
        })


from rest_framework.generics import RetrieveAPIView
from .models import DestinationPage, ExperienceCollection
from .serializers import PublicDestinationSerializer, PublicExperienceCollectionSerializer


class PublicDestinationListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = PublicDestinationSerializer

    def get_queryset(self):
        return DestinationPage.objects.filter(is_published=True).prefetch_related(
            "partners", "collections"
        ).order_by("display_order", "name")


class PublicDestinationDetailView(RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = PublicDestinationSerializer
    lookup_field = "slug"
    lookup_url_kwarg = "slug"

    def get_queryset(self):
        return DestinationPage.objects.filter(is_published=True).prefetch_related(
            "partners", "collections"
        )


class PublicExperienceCollectionListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = PublicExperienceCollectionSerializer

    def get_queryset(self):
        queryset = ExperienceCollection.objects.filter(is_published=True).filter(
            Q(destination__isnull=True) | Q(destination__is_published=True)
        ).select_related(
            "destination"
        ).prefetch_related("partners")
        destination = self.request.query_params.get("destination", "").strip()[:180]
        if destination:
            queryset = queryset.filter(destination__slug=destination, destination__is_published=True)
        return queryset.order_by("display_order", "title")


class PublicExperienceCollectionDetailView(RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = PublicExperienceCollectionSerializer
    lookup_field = "slug"
    lookup_url_kwarg = "slug"

    def get_queryset(self):
        return ExperienceCollection.objects.filter(is_published=True).filter(
            Q(destination__isnull=True) | Q(destination__is_published=True)
        ).select_related(
            "destination"
        ).prefetch_related("partners")


from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from .models import PartnerEnquiry, TripPlan, TripPlanItem
from .serializers import (
    PartnerEnquiryCreateSerializer, PartnerEnquiryResponseSerializer,
    PartnerEnquirySerializer, TripPlanItemCreateSerializer, TripPlanSerializer,
)


class TripPlanListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        plans = TripPlan.objects.filter(owner=request.user).prefetch_related(
            "items__partner"
        )
        return Response(TripPlanSerializer(plans, many=True).data)

    def post(self, request):
        serializer = TripPlanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        plan = serializer.save(owner=request.user)
        return Response(TripPlanSerializer(plan).data, status=status.HTTP_201_CREATED)


class TripPlanDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        try:
            return TripPlan.objects.prefetch_related("items__partner").get(pk=pk, owner=request.user)
        except TripPlan.DoesNotExist:
            from rest_framework.exceptions import NotFound
            raise NotFound("Trip plan not found.")

    def get(self, request, pk):
        return Response(TripPlanSerializer(self.get_object(request, pk)).data)

    def patch(self, request, pk):
        plan = self.get_object(request, pk)
        serializer = TripPlanSerializer(plan, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(TripPlanSerializer(plan).data)

    def delete(self, request, pk):
        self.get_object(request, pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TripPlanItemCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            plan = TripPlan.objects.get(pk=pk, owner=request.user)
        except TripPlan.DoesNotExist:
            from rest_framework.exceptions import NotFound
            raise NotFound("Trip plan not found.")
        serializer = TripPlanItemCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        partner = Partner.objects.get(pk=serializer.validated_data["partner_id"])
        item, created = TripPlanItem.objects.get_or_create(
            plan=plan, partner=partner,
            defaults={"note": serializer.validated_data.get("note", "")},
        )
        if not created:
            raise ValidationError({"partner_id": "This partner is already in the trip plan."})
        plan.save(update_fields=["updated_at"])
        return Response(TripPlanSerializer(plan).data, status=status.HTTP_201_CREATED)


class TripPlanItemDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk, item_id):
        try:
            item = TripPlanItem.objects.get(pk=item_id, plan__pk=pk, plan__owner=request.user)
        except TripPlanItem.DoesNotExist:
            from rest_framework.exceptions import NotFound
            raise NotFound("Trip plan item not found.")
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CustomerEnquiryListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        enquiries = PartnerEnquiry.objects.filter(customer=request.user).select_related("partner")
        return Response(PartnerEnquirySerializer(enquiries, many=True).data)

    def post(self, request):
        serializer = PartnerEnquiryCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        enquiry = PartnerEnquiry.objects.create(
            customer=request.user,
            partner=data["partner"],
            trip_plan=data.get("trip_plan"),
            message=data["message"],
            requested_start_date=data.get("requested_start_date"),
            requested_end_date=data.get("requested_end_date"),
        )
        return Response(PartnerEnquirySerializer(enquiry).data, status=status.HTTP_201_CREATED)


class PartnerIncomingEnquiryListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        enquiries = PartnerEnquiry.objects.filter(
            partner__owner=request.user
        ).select_related("partner", "customer", "trip_plan")
        return Response(PartnerEnquirySerializer(enquiries, many=True).data)


class PartnerEnquiryRespondView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            enquiry = PartnerEnquiry.objects.select_related("partner", "customer").get(
                pk=pk, partner__owner=request.user
            )
        except PartnerEnquiry.DoesNotExist:
            from rest_framework.exceptions import NotFound
            raise NotFound("Enquiry not found.")
        if enquiry.status != PartnerEnquiry.Status.PENDING:
            raise ValidationError("Only pending enquiries can receive a partner response.")
        serializer = PartnerEnquiryResponseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        enquiry.status = serializer.validated_data["status"]
        enquiry.partner_response = serializer.validated_data["partner_response"]
        enquiry.responded_at = timezone.now()
        enquiry.save(update_fields=["status", "partner_response", "responded_at", "updated_at"])
        return Response(PartnerEnquirySerializer(enquiry).data)



class CustomerEnquiryConvertView(APIView):
    """Create a separate reservation request from a partner-accepted enquiry."""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        from django.db import transaction
        from rest_framework import status
        from rest_framework.exceptions import ValidationError, NotFound
        from .models import PartnerEnquiry, ReservationRequest
        from .serializers import (
            PartnerEnquirySerializer, ReservationRequestCreateSerializer,
            ReservationRequestSerializer,
        )

        with transaction.atomic():
            try:
                enquiry = PartnerEnquiry.objects.select_for_update(of=("self",)).select_related(
                    "partner", "customer", "trip_plan"
                ).get(pk=pk, customer=request.user)
            except PartnerEnquiry.DoesNotExist:
                raise NotFound("Enquiry not found.")

            if enquiry.reservation_request_id:
                return Response(
                    {"detail": "This enquiry has already been converted.",
                     "enquiry": PartnerEnquirySerializer(enquiry).data,
                     "reservation": ReservationRequestSerializer(enquiry.reservation_request).data},
                    status=status.HTTP_200_OK,
                )
            if enquiry.status != PartnerEnquiry.Status.ACCEPTED:
                raise ValidationError("Only partner-accepted enquiries can be converted.")
            if not enquiry.requested_start_date or not enquiry.requested_end_date:
                raise ValidationError("The accepted enquiry must include both requested travel dates.")

            payload = {
                "partner_id": enquiry.partner_id,
                "trip_plan_id": enquiry.trip_plan_id,
                "start_date": enquiry.requested_start_date,
                "end_date": enquiry.requested_end_date,
                "guests": request.data.get("guests"),
                "message": enquiry.message,
            }
            serializer = ReservationRequestCreateSerializer(
                data=payload, context={"request": request}
            )
            serializer.is_valid(raise_exception=True)
            data = serializer.validated_data
            reservation = ReservationRequest.objects.create(
                customer=request.user,
                partner=data["partner"],
                trip_plan=data.get("trip_plan"),
                start_date=data["start_date"],
                end_date=data["end_date"],
                guests=data["guests"],
                message=data.get("message", ""),
            )
            _record_reservation_status_event(
                reservation, "", reservation.status, request.user,
                "Reservation created from an accepted partner enquiry.",
            )
            enquiry.reservation_request = reservation
            enquiry.save(update_fields=["reservation_request", "updated_at"])

        _queue_reservation_lifecycle_emails(
            reservation, "reservation_requested", "Reservation request received",
            "Your partner-accepted enquiry has been submitted as a reservation request. "
            "The partner must still confirm the booking.",
        )
        return Response(
            {"enquiry": PartnerEnquirySerializer(enquiry).data,
             "reservation": ReservationRequestSerializer(reservation).data},
            status=status.HTTP_201_CREATED,
        )

import uuid
import hashlib
import json
from urllib.parse import parse_qsl
from datetime import timedelta
from django.db import transaction
from .models import PartnerAvailability, ReservationRequest, ReservationCancellationRequest, ReservationNotification, ReservationStatusEvent
from .serializers import (
    PartnerAvailabilitySerializer, ReservationDecisionSerializer,
    ReservationRequestCreateSerializer, ReservationRequestSerializer,
    ReservationCancellationRequestSerializer, ReservationCancellationCreateSerializer,
    ReservationCancellationDecisionSerializer, ReservationNotificationSerializer,
)


class PublicPartnerAvailabilityView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        partner_id = request.query_params.get("partner_id")
        start = request.query_params.get("start_date")
        end = request.query_params.get("end_date")
        if not partner_id or not start or not end:
            raise ValidationError("partner_id, start_date and end_date are required.")
        partner = get_object_or_404(
            Partner, pk=partner_id,
            gallery_status=Partner.ApprovalStatus.APPROVED,
            booking_status=Partner.ApprovalStatus.APPROVED,
        )
        from django.utils.dateparse import parse_date
        start_date, end_date = parse_date(start), parse_date(end)
        if not start_date or not end_date or end_date <= start_date or (end_date - start_date).days > 90:
            raise ValidationError("Provide a valid date range of up to 90 nights.")
        try:
            guests = int(request.query_params.get("guests", "1"))
        except (TypeError, ValueError):
            raise ValidationError({"guests": "Guests must be a whole number between 1 and 100."})
        if not 1 <= guests <= 100:
            raise ValidationError({"guests": "Guests must be between 1 and 100."})

        days = PartnerAvailability.objects.filter(
            partner=partner, date__gte=start_date, date__lt=end_date
        ).order_by("date")
        days_by_date = {day.date: day for day in days}
        results = []
        for offset in range((end_date - start_date).days):
            day_date = start_date + timedelta(days=offset)
            day = days_by_date.get(day_date)
            available_guests = (
                max(0, day.capacity - day.booked_count)
                if day and day.is_open else 0
            )
            results.append({
                "date": day_date,
                "available_guests": available_guests,
                "requested_guests": guests,
                "is_available": available_guests >= guests,
                "price_per_guest": day.price_per_guest if day else None,
                "currency": day.currency if day else "ZAR",
            })
        return Response(results)


class PartnerAvailabilityManagementView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        queryset = PartnerAvailability.objects.filter(partner__owner=request.user).select_related("partner")
        partner_id = request.query_params.get("partner_id")
        if partner_id:
            queryset = queryset.filter(partner_id=partner_id)
        return Response(PartnerAvailabilitySerializer(queryset, many=True).data)

    def post(self, request):
        data = request.data.copy()
        partner_id = data.pop("partner_id", None)
        if not partner_id:
            raise ValidationError({"partner_id": "A partner profile is required."})
        partner = get_object_or_404(
            Partner, pk=partner_id, owner=request.user,
            booking_status=Partner.ApprovalStatus.APPROVED,
        )
        from django.utils.dateparse import parse_date
        day_date = parse_date(str(data.get("date", "")))
        if not day_date:
            raise ValidationError({"date": "Provide a valid date."})
        with transaction.atomic():
            day = PartnerAvailability.objects.select_for_update().filter(partner=partner, date=day_date).first()
            serializer = PartnerAvailabilitySerializer(day, data=data)
            serializer.is_valid(raise_exception=True)
            saved = serializer.save(partner=partner)
        return Response(PartnerAvailabilitySerializer(saved).data, status=status.HTTP_200_OK if day else status.HTTP_201_CREATED)


class CustomerReservationListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        items = ReservationRequest.objects.filter(customer=request.user).select_related("partner")
        return Response(ReservationRequestSerializer(items, many=True).data)

    def post(self, request):
        serializer = ReservationRequestCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        item = ReservationRequest.objects.create(
            customer=request.user, partner=data["partner"], trip_plan=data.get("trip_plan"),
            start_date=data["start_date"], end_date=data["end_date"],
            guests=data["guests"], message=data.get("message", ""),
        )
        _record_reservation_status_event(
            item, "", item.status, request.user, "Customer submitted a reservation request."
        )
        _queue_reservation_lifecycle_emails(
            item, "reservation_requested", "Reservation request received",
            "We have received your reservation request. It is awaiting the partner's decision.",
        )
        return Response(ReservationRequestSerializer(item).data, status=status.HTTP_201_CREATED)


class PartnerReservationInboxView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        items = ReservationRequest.objects.filter(partner__owner=request.user).select_related("partner", "customer")
        return Response(ReservationRequestSerializer(items, many=True).data)


class PartnerReservationQuoteCreateView(APIView):
    """Partner issues a versioned itemised quote for a pending reservation request."""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        from .models import ReservationQuote, ReservationQuoteItem, ReservationRequest
        from .serializers import ReservationQuoteCreateSerializer, ReservationQuoteSerializer

        serializer = ReservationQuoteCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        with transaction.atomic():
            try:
                reservation = ReservationRequest.objects.select_for_update().select_related(
                    "partner", "customer"
                ).get(pk=pk, partner__owner=request.user)
            except ReservationRequest.DoesNotExist:
                from rest_framework.exceptions import NotFound
                raise NotFound("Reservation request not found.")
            if reservation.status != ReservationRequest.Status.PENDING:
                raise ValidationError("Quotes can only be issued for pending reservation requests.")
            if reservation.partner.booking_status != Partner.ApprovalStatus.APPROVED:
                raise ValidationError("This partner is not currently approved to issue booking quotations.")
            latest = reservation.quotes.order_by("-version").first()
            if latest and latest.status == ReservationQuote.Status.ACCEPTED:
                raise ValidationError("An accepted quotation cannot be replaced.")
            if latest and latest.status == ReservationQuote.Status.SENT:
                latest.status = ReservationQuote.Status.EXPIRED
                latest.responded_at = timezone.now()
                latest.save(update_fields=["status", "responded_at"])
            quote = ReservationQuote.objects.create(
                reservation=reservation,
                version=(latest.version + 1) if latest else 1,
                currency=data["currency"],
                total_amount=data["total_amount"],
                deposit_amount=data["deposit_amount"],
                terms=data.get("terms", ""),
                expires_at=data["expires_at"],
                created_by=request.user,
            )
            ReservationQuoteItem.objects.bulk_create([
                ReservationQuoteItem(quote=quote, **item) for item in data["items"]
            ])
        _queue_reservation_lifecycle_emails(
            reservation, f"reservation_quote_v{quote.version}", "A partner quotation is ready",
            f"The partner has issued quotation version {quote.version}. "
            f"Total: {quote.total_amount} {quote.currency}. Deposit: {quote.deposit_amount} {quote.currency}. "
            f"Please review and accept or decline it in your XGetawaySX account before {quote.expires_at}.",
        )
        return Response(ReservationQuoteSerializer(quote).data, status=status.HTTP_201_CREATED)


class CustomerReservationQuoteDecisionView(APIView):
    """Customer explicitly accepts or declines the latest unexpired partner quote."""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        from .models import ReservationQuote, ReservationRequest
        from .serializers import ReservationQuoteDecisionSerializer, ReservationQuoteSerializer

        serializer = ReservationQuoteDecisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        decision = serializer.validated_data["status"]
        with transaction.atomic():
            try:
                reservation = ReservationRequest.objects.select_for_update().select_related(
                    "partner", "customer"
                ).get(pk=pk, customer=request.user)
            except ReservationRequest.DoesNotExist:
                from rest_framework.exceptions import NotFound
                raise NotFound("Reservation request not found.")
            if reservation.status != ReservationRequest.Status.PENDING:
                raise ValidationError("Only pending reservation requests can receive a quotation decision.")
            quote = reservation.quotes.select_for_update().prefetch_related("items").order_by("-version").first()
            if not quote:
                raise ValidationError("There is no partner quotation to respond to.")
            if quote.status != ReservationQuote.Status.SENT:
                raise ValidationError("Only the latest outstanding quotation can be accepted or declined.")
            if quote.expires_at <= timezone.now():
                quote.status = ReservationQuote.Status.EXPIRED
                quote.responded_at = timezone.now()
                quote.save(update_fields=["status", "responded_at"])
                return Response(
                    {"detail": "This quotation has expired. Ask the partner to issue a new quote."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            quote.status = decision
            quote.responded_at = timezone.now()
            quote.save(update_fields=["status", "responded_at"])
            if decision == ReservationQuote.Status.ACCEPTED:
                reservation.quoted_total = quote.total_amount
                reservation.quoted_deposit = quote.deposit_amount or (
                    quote.total_amount * Decimal("0.30")
                ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                reservation.quoted_currency = quote.currency
                reservation.quoted_at = timezone.now()
                reservation.save(update_fields=[
                    "quoted_total", "quoted_deposit", "quoted_currency", "quoted_at", "updated_at"
                ])
        title = "Quotation accepted" if decision == ReservationQuote.Status.ACCEPTED else "Quotation declined"
        message = (
            "You accepted the partner's quotation. The reservation is still awaiting the partner's final confirmation."
            if decision == ReservationQuote.Status.ACCEPTED
            else "The customer declined the quotation. The partner may issue a revised quotation if appropriate."
        )
        _queue_reservation_lifecycle_emails(
            reservation, f"reservation_quote_{decision}_v{quote.version}", title, message
        )
        return Response(ReservationQuoteSerializer(quote).data)


class PartnerReservationDecisionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        serializer = ReservationDecisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            try:
                item = ReservationRequest.objects.select_for_update().select_related("partner", "customer").get(
                    pk=pk, partner__owner=request.user
                )
            except ReservationRequest.DoesNotExist:
                from rest_framework.exceptions import NotFound
                raise NotFound("Reservation request not found.")
            if item.status != ReservationRequest.Status.PENDING:
                raise ValidationError("Only pending reservation requests can be decided.")
            decision = serializer.validated_data["status"]
            if decision == ReservationRequest.Status.CONFIRMED:
                if item.partner.booking_status != Partner.ApprovalStatus.APPROVED:
                    raise ValidationError("This partner is not currently approved to confirm bookings.")
                from .models import ReservationQuote
                accepted_quote = item.quotes.filter(status=ReservationQuote.Status.ACCEPTED).order_by("-version").first()
                if not accepted_quote:
                    raise ValidationError("The customer must accept the latest quotation before the reservation can be confirmed.")
                dates = [item.start_date + timedelta(days=offset) for offset in range((item.end_date - item.start_date).days)]
                days = list(PartnerAvailability.objects.select_for_update().filter(
                    partner=item.partner, date__in=dates
                ).order_by("date"))
                if len(days) != len(dates) or any(not day.is_open or day.capacity - day.booked_count < item.guests for day in days):
                    raise ValidationError("Availability or capacity has changed. The request cannot be confirmed.")
                for day in days:
                    day.booked_count += item.guests
                    day.save(update_fields=["booked_count", "updated_at"])
                item.booking_reference = uuid.uuid4()
            previous_status = item.status
            item.status = decision
            item.partner_response = serializer.validated_data["partner_response"]
            item.responded_at = timezone.now()
            item.save(update_fields=["status", "booking_reference", "partner_response", "responded_at", "updated_at"])
            _record_reservation_status_event(
                item, previous_status, decision, request.user,
                serializer.validated_data["partner_response"],
            )
            if decision == ReservationRequest.Status.CONFIRMED:
                _create_reservation_installments(item, accepted_quote)
            event = "reservation_confirmed" if decision == ReservationRequest.Status.CONFIRMED else "reservation_declined"
            title = "Reservation confirmed" if decision == ReservationRequest.Status.CONFIRMED else "Reservation request declined"
            message = serializer.validated_data["partner_response"] or title
            _queue_reservation_lifecycle_emails(item, event, title, message)
        return Response(ReservationRequestSerializer(item).data)



def _queue_reservation_lifecycle_emails(reservation, event, title, message, cancellation=None):
    """Queue idempotent, auditable email copies for the customer and partner owner."""
    from .reservation_email_notifications import queue_reservation_email

    reference = str(reservation.booking_reference or reservation.pk)
    detail = (
        f"Booking reference: {reference}\n"
        f"Partner: {reservation.partner.name}\n"
        f"Dates: {reservation.start_date} to {reservation.end_date}\n"
        f"Guests: {reservation.guests}\n"
    )
    if cancellation:
        detail += (
            f"Cancellation request: {cancellation.pk}\n"
            f"Cancellation reason: {cancellation.reason}\n"
            f"Decision note: {cancellation.decision_note or 'Not supplied'}\n"
        )
    body = (
        f"{message}\n\n{detail}\n"
        "View your XGetawaySX account for the latest reservation details.\n\n"
        "XGetawaySX — travel through us"
    )
    recipients = (
        ("customer", reservation.customer.email),
        ("partner", reservation.partner.owner.email),
    )
    for role, email in recipients:
        if email:
            suffix = cancellation.pk if cancellation else "reservation"
            queue_reservation_email(
                reservation,
                event=event,
                event_key=f"reservation:{reservation.pk}:{event}:{suffix}:{role}",
                recipient_email=email,
                recipient_role=role,
                subject=f"XGetawaySX: {title} — {reference}",
                body=body,
                cancellation=cancellation,
            )


def _create_reservation_notification(recipient, reservation, event, title, message, cancellation=None):
    return ReservationNotification.objects.create(
        recipient=recipient, reservation=reservation, cancellation_request=cancellation,
        event=event, title=title, message=message[:500],
    )


def _record_reservation_status_event(reservation, from_status, to_status, actor=None, reason=""):
    """Persist an immutable audit entry for a reservation status transition."""
    actor_role = "system"
    if actor is not None:
        actor_role = "staff" if getattr(actor, "is_staff", False) else str(
            getattr(actor, "role", "user") or "user"
        )
    return ReservationStatusEvent.objects.create(
        reservation=reservation,
        from_status=from_status or "",
        to_status=to_status,
        actor=actor,
        actor_role=actor_role[:30],
        reason=(reason or "")[:1000],
    )


def _complete_approved_cancellation(cancellation):
    """Complete cancellation only after every captured payment has been fully refunded."""
    with transaction.atomic():
        item = ReservationCancellationRequest.objects.select_for_update().select_related(
            "reservation__partner", "reservation__customer", "customer"
        ).get(pk=cancellation.pk)
        reservation = ReservationRequest.objects.select_for_update().get(pk=item.reservation_id)
        if item.status == ReservationCancellationRequest.Status.COMPLETED:
            return item
        if item.status != ReservationCancellationRequest.Status.APPROVED:
            return item
        reservation.payments.filter(status=ReservationPayment.Status.PENDING).update(
            status=ReservationPayment.Status.FAILED,
            failure_reason="Reservation cancellation approved before payment capture.",
            updated_at=timezone.now(),
        )
        if reservation.payments.filter(status=ReservationPayment.Status.CAPTURED).exists():
            return item
        if reservation.status == ReservationRequest.Status.CONFIRMED:
            dates = [
                reservation.start_date + timedelta(days=offset)
                for offset in range((reservation.end_date - reservation.start_date).days)
            ]
            days = list(PartnerAvailability.objects.select_for_update().filter(
                partner=reservation.partner, date__in=dates
            ).order_by("date"))
            for day in days:
                day.booked_count = max(0, day.booked_count - reservation.guests)
                day.save(update_fields=["booked_count", "updated_at"])
        previous_status = reservation.status
        reservation.status = ReservationRequest.Status.CANCELLED
        reservation.save(update_fields=["status", "updated_at"])
        _record_reservation_status_event(
            reservation, previous_status, reservation.status, item.decided_by,
            item.decision_note or "Cancellation completed after refund reconciliation.",
        )
        item.status = ReservationCancellationRequest.Status.COMPLETED
        item.completed_at = timezone.now()
        item.save(update_fields=["status", "completed_at"])
        _create_reservation_notification(
            item.customer, reservation, ReservationNotification.Event.CANCELLATION_COMPLETED,
            "Cancellation completed",
            "Your reservation has been cancelled. Any captured payments have been fully refunded.",
            item,
        )
        _create_reservation_notification(
            reservation.partner.owner, reservation, ReservationNotification.Event.CANCELLATION_COMPLETED,
            "Reservation cancellation completed",
            f"Reservation #{reservation.pk} has been cancelled and its capacity released.",
            item,
        )
        _queue_reservation_lifecycle_emails(
            reservation, "cancellation_completed", "Cancellation completed",
            "The reservation has been cancelled and its reserved capacity released. Any captured payments have been refunded.",
            item,
        )
        return item


class CustomerReservationCancelView(APIView):
    """Customers cancel unconfirmed requests immediately or request cancellation of confirmed bookings."""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        reason = str(request.data.get("reason", "")).strip()
        with transaction.atomic():
            try:
                item = ReservationRequest.objects.select_for_update().select_related(
                    "partner", "partner__owner", "customer"
                ).get(pk=pk, customer=request.user)
            except ReservationRequest.DoesNotExist:
                from rest_framework.exceptions import NotFound
                raise NotFound("Reservation request not found.")
            if item.status == ReservationRequest.Status.PENDING:
                previous_status = item.status
                item.status = ReservationRequest.Status.CANCELLED
                item.save(update_fields=["status", "updated_at"])
                _record_reservation_status_event(
                    item, previous_status, item.status, request.user,
                    "Customer withdrew the unconfirmed reservation request.",
                )
                _create_reservation_notification(
                    item.partner.owner, item, ReservationNotification.Event.CANCELLATION_COMPLETED,
                    "Reservation request withdrawn",
                    f"The customer withdrew reservation request #{item.pk}.",
                )
                _queue_reservation_lifecycle_emails(
                    item, "reservation_withdrawn", "Reservation request withdrawn",
                    "The customer has withdrawn this unconfirmed reservation request.",
                )
                return Response(ReservationRequestSerializer(item).data)
            if item.status != ReservationRequest.Status.CONFIRMED:
                raise ValidationError("Only pending or confirmed reservations can be cancelled.")
            serializer = ReservationCancellationCreateSerializer(data={"reason": reason})
            serializer.is_valid(raise_exception=True)
            existing = ReservationCancellationRequest.objects.filter(
                reservation=item,
                status__in=(ReservationCancellationRequest.Status.PENDING, ReservationCancellationRequest.Status.APPROVED),
            ).first()
            if existing:
                return Response(ReservationCancellationRequestSerializer(existing).data, status=status.HTTP_200_OK)
            cancellation = ReservationCancellationRequest.objects.create(
                reservation=item, customer=request.user, reason=serializer.validated_data["reason"],
            )
            _create_reservation_notification(
                item.partner.owner, item, ReservationNotification.Event.CANCELLATION_REQUESTED,
                "New cancellation request",
                f"{request.user.email} requested cancellation of reservation #{item.pk}.",
                cancellation,
            )
            _create_reservation_notification(
                request.user, item, ReservationNotification.Event.CANCELLATION_REQUESTED,
                "Cancellation request submitted",
                "Your cancellation request has been sent to the partner for review.",
                cancellation,
            )
            _queue_reservation_lifecycle_emails(
                item, "cancellation_requested", "Cancellation request received",
                "A cancellation request has been submitted and is awaiting partner review.",
                cancellation,
            )
        return Response(ReservationCancellationRequestSerializer(cancellation).data, status=status.HTTP_201_CREATED)


class CustomerReservationCancellationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        items = ReservationCancellationRequest.objects.filter(
            customer=request.user
        ).select_related("reservation__partner")
        return Response(ReservationCancellationRequestSerializer(items, many=True).data)


class PartnerReservationCancellationInboxView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        items = ReservationCancellationRequest.objects.all() if request.user.is_staff else ReservationCancellationRequest.objects.filter(
            reservation__partner__owner=request.user
        )
        items = items.select_related("reservation__partner", "customer")
        return Response(ReservationCancellationRequestSerializer(items, many=True).data)


class ReservationCancellationDecisionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        serializer = ReservationCancellationDecisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            try:
                cancellation = ReservationCancellationRequest.objects.select_for_update().select_related(
                    "reservation__partner", "reservation__partner__owner", "customer"
                ).get(pk=pk)
            except ReservationCancellationRequest.DoesNotExist:
                from rest_framework.exceptions import NotFound
                raise NotFound("Cancellation request not found.")
            if not request.user.is_staff and cancellation.reservation.partner.owner_id != request.user.pk:
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("You are not authorised to decide this cancellation request.")
            if cancellation.status != ReservationCancellationRequest.Status.PENDING:
                raise ValidationError("Only pending cancellation requests can be decided.")
            decision = serializer.validated_data["status"]
            cancellation.status = decision
            cancellation.decision_note = serializer.validated_data["decision_note"]
            cancellation.decided_by = request.user
            cancellation.decided_at = timezone.now()
            cancellation.save(update_fields=["status", "decision_note", "decided_by", "decided_at"])
            reservation = cancellation.reservation
            if decision == ReservationCancellationRequest.Status.DECLINED:
                _create_reservation_notification(
                    cancellation.customer, reservation, ReservationNotification.Event.CANCELLATION_DECISION,
                    "Cancellation request declined",
                    cancellation.decision_note, cancellation,
                )
                _queue_reservation_lifecycle_emails(
                    reservation, "cancellation_declined", "Cancellation request declined",
                    cancellation.decision_note or "The partner has declined the cancellation request.",
                    cancellation,
                )
            else:
                has_captured = reservation.payments.filter(status=ReservationPayment.Status.CAPTURED).exists()
                if has_captured:
                    _create_reservation_notification(
                        cancellation.customer, reservation, ReservationNotification.Event.CANCELLATION_DECISION,
                        "Cancellation approved — refund in progress",
                        "Your cancellation has been approved. The reservation will be cancelled after all captured payments are refunded.",
                        cancellation,
                    )
                    _queue_reservation_lifecycle_emails(
                        reservation, "cancellation_approved_refund_pending",
                        "Cancellation approved — refund in progress",
                        "The cancellation has been approved. The reservation remains active until all captured payments have been fully refunded.",
                        cancellation,
                    )
                else:
                    cancellation = _complete_approved_cancellation(cancellation)
        return Response(ReservationCancellationRequestSerializer(cancellation).data)


class ReservationNotificationInboxView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        items = ReservationNotification.objects.filter(recipient=request.user).select_related(
            "reservation__partner"
        )
        if request.query_params.get("unread") == "true":
            items = items.filter(read_at__isnull=True)
        return Response(ReservationNotificationSerializer(items[:100], many=True).data)


class ReservationNotificationReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        item = get_object_or_404(ReservationNotification, pk=pk, recipient=request.user)
        if item.read_at is None:
            item.read_at = timezone.now()
            item.save(update_fields=["read_at"])
        return Response(ReservationNotificationSerializer(item).data)


class PartnerBookingProfileListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profiles = Partner.objects.filter(
            owner=request.user, booking_status=Partner.ApprovalStatus.APPROVED
        ).order_by("name")
        return Response(PublicPartnerSerializer(profiles, many=True).data)
from decimal import Decimal, ROUND_HALF_UP
from django.db.models import Sum
from rest_framework.permissions import IsAdminUser
from .models import PartnerFinancialSettings, ReservationPayment, PartnerCommissionLedger, ReservationRefund, PartnerCommissionAdjustment, PaymentProviderEvent
from .gateways import (
    GatewayError, build_payfast_checkout, create_yoco_checkout,
    verify_payfast_signature, verify_payfast_source_ip, validate_payfast_itn,
    verify_yoco_webhook, create_payfast_refund, create_yoco_refund,
    query_payfast_refund,
)
from .serializers import (
    PartnerFinancialSettingsSerializer, ReservationPaymentCreateSerializer,
    ReservationPaymentSerializer, PaymentReconciliationSerializer,
    PartnerCommissionLedgerSerializer,
)


def _create_reservation_installments(reservation, accepted_quote):
    """Snapshot deposit and balance milestones once, after partner confirmation."""
    from .models import ReservationInstallment
    if reservation.installments.exists():
        return
    total, currency = accepted_quote.total_amount, accepted_quote.currency
    policy, _created = PartnerFinancialSettings.objects.get_or_create(partner=reservation.partner)
    deposit = accepted_quote.deposit_amount
    if deposit <= 0:
        if policy.deposit_type == PartnerFinancialSettings.DepositType.PERCENTAGE:
            deposit = (total * policy.deposit_value / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        elif policy.deposit_type == PartnerFinancialSettings.DepositType.FIXED:
            deposit = min(total, policy.deposit_value)
        else:
            deposit = (total * Decimal("0.30")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    deposit = min(total, deposit)
    deposit_due = timezone.now() + timedelta(hours=policy.deposit_due_hours)
    balance = total - deposit
    next_sequence = 1
    if deposit > 0:
        ReservationInstallment.objects.create(
            reservation=reservation, sequence=next_sequence,
            kind=ReservationInstallment.Kind.DEPOSIT,
            amount=deposit, currency=currency, due_at=deposit_due,
        )
        next_sequence += 1
    if balance > 0:
        # Every persisted instalment must be at least one cent (database constraint).
        available_cents = int(balance * 100)
        count = min(policy.balance_installment_count, available_cents)
        base_amount = (balance / Decimal(count)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        allocated = Decimal("0.00")
        for index in range(count):
            amount = balance - allocated if index == count - 1 else min(base_amount, balance - allocated)
            allocated += amount
            days_before = policy.balance_due_days_before + (
                (count - index - 1) * policy.balance_installment_interval_days
            )
            due_at = timezone.make_aware(datetime.combine(
                reservation.start_date - timedelta(days=days_before), datetime.min.time()
            ))
            ReservationInstallment.objects.create(
                reservation=reservation, sequence=next_sequence + index,
                kind=ReservationInstallment.Kind.BALANCE,
                amount=amount, currency=currency, due_at=max(due_at, deposit_due),
            )


def _reservation_financial_totals(reservation):
    if reservation.quoted_total is not None:
        total = reservation.quoted_total
        currency = reservation.quoted_currency
        deposit = reservation.quoted_deposit or Decimal("0.00")
        if deposit <= 0:
            deposit = (total * Decimal("0.30")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    else:
        dates = [
            reservation.start_date + timedelta(days=offset)
            for offset in range((reservation.end_date - reservation.start_date).days)
        ]
        days = list(PartnerAvailability.objects.filter(
            partner=reservation.partner, date__in=dates
        ).order_by("date"))
        if len(days) != len(dates) or any(day.price_per_guest is None for day in days):
            raise ValidationError("The partner has not published a complete price for every reserved night.")
        currencies = {day.currency for day in days}
        if len(currencies) != 1:
            raise ValidationError("The reservation contains inconsistent pricing currencies.")
        currency = currencies.pop()
        total = sum((day.price_per_guest * reservation.guests for day in days), Decimal("0.00"))
        policy, _created = PartnerFinancialSettings.objects.get_or_create(partner=reservation.partner)
        if policy.currency != currency:
            raise ValidationError("The partner financial currency does not match the published availability currency.")
        if policy.deposit_type == PartnerFinancialSettings.DepositType.PERCENTAGE:
            deposit = (total * policy.deposit_value / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        elif policy.deposit_type == PartnerFinancialSettings.DepositType.FIXED:
            deposit = min(total, policy.deposit_value)
        else:
            deposit = Decimal("0.00")
        reservation.quoted_total = total
        reservation.quoted_deposit = deposit
        reservation.quoted_currency = currency
        reservation.quoted_at = timezone.now()
        reservation.save(update_fields=["quoted_total", "quoted_deposit", "quoted_currency", "quoted_at", "updated_at"])
    captured_payments = reservation.payments.filter(status=ReservationPayment.Status.CAPTURED)
    captured_total = captured_payments.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
    refunded_total = ReservationRefund.objects.filter(
        payment__in=captured_payments, status=ReservationRefund.Status.REFUNDED
    ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
    paid = captured_total - refunded_total
    pending = reservation.payments.filter(status=ReservationPayment.Status.PENDING).aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0.00")
    return total, currency, deposit, paid, pending


class PartnerFinancialSettingsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        partner_id = request.query_params.get("partner_id")
        queryset = PartnerFinancialSettings.objects.filter(partner__owner=request.user)
        if partner_id:
            queryset = queryset.filter(partner_id=partner_id)
        return Response(PartnerFinancialSettingsSerializer(queryset, many=True).data)

    def post(self, request):
        data = request.data.copy()
        partner_id = data.pop("partner_id", None)
        partner = get_object_or_404(Partner, pk=partner_id, owner=request.user, booking_status=Partner.ApprovalStatus.APPROVED)
        with transaction.atomic():
            settings_obj, _created = PartnerFinancialSettings.objects.select_for_update().get_or_create(partner=partner)
            requested_currency = str(data.get("currency", settings_obj.currency)).upper()
            if requested_currency != settings_obj.currency and (
                ReservationPayment.objects.filter(partner=partner).exists()
                or PartnerAvailability.objects.filter(partner=partner).exclude(currency=requested_currency).exists()
            ):
                raise ValidationError("Currency can only change before payments exist and when all published availability uses the new currency.")
            serializer = PartnerFinancialSettingsSerializer(settings_obj, data=data, partial=True)
            serializer.is_valid(raise_exception=True)
            saved = serializer.save()
        return Response(PartnerFinancialSettingsSerializer(saved).data)


class ReservationPaymentListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        payments = ReservationPayment.objects.filter(customer=request.user).select_related("partner", "reservation").prefetch_related("refunds")
        return Response(ReservationPaymentSerializer(payments, many=True).data)

    def post(self, request):
        serializer = ReservationPaymentCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        reservation = serializer.validated_data["reservation"]
        key = serializer.validated_data["idempotency_key"]
        with transaction.atomic():
            reservation = ReservationRequest.objects.select_for_update().get(pk=reservation.pk, customer=request.user)
            if reservation.status != ReservationRequest.Status.CONFIRMED:
                raise ValidationError("Only confirmed reservations can be paid.")
            if ReservationCancellationRequest.objects.filter(
                reservation=reservation,
                status=ReservationCancellationRequest.Status.APPROVED,
            ).exists():
                raise ValidationError("Payments are blocked while an approved cancellation is being reconciled.")
            existing = ReservationPayment.objects.filter(customer=request.user, idempotency_key=key).first()
            if existing:
                if existing.reservation_id != reservation.pk:
                    raise ValidationError("This idempotency key has already been used for another reservation.")
                return Response(ReservationPaymentSerializer(existing).data)
            total, currency, deposit, paid, pending = _reservation_financial_totals(reservation)
            remaining = max(Decimal("0.00"), total - paid)
            if remaining <= 0:
                raise ValidationError("This reservation has already been paid in full.")
            if pending > 0:
                raise ValidationError("A payment is already awaiting reconciliation for this reservation.")
            from .models import ReservationInstallment, ReservationRefund
            scheduled = list(reservation.installments.order_by("sequence"))
            if scheduled:
                captured_total = reservation.payments.filter(
                    status=ReservationPayment.Status.CAPTURED
                ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
                refunded_total = ReservationRefund.objects.filter(
                    payment__reservation=reservation, status=ReservationRefund.Status.REFUNDED
                ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
                paid_for_schedule = max(Decimal("0.00"), captured_total - refunded_total)
                next_installment = None
                next_amount = Decimal("0.00")
                for installment in scheduled:
                    allocated = min(paid_for_schedule, installment.amount)
                    paid_for_schedule -= allocated
                    outstanding = installment.amount - allocated
                    if outstanding > 0:
                        next_installment, next_amount = installment, outstanding
                        break
                if next_installment is None:
                    raise ValidationError("All scheduled instalments have been paid.")
                amount = min(next_amount, remaining)
                kind = (
                    ReservationPayment.Kind.DEPOSIT
                    if next_installment.kind == ReservationInstallment.Kind.DEPOSIT
                    else ReservationPayment.Kind.BALANCE
                )
            else:
                deposit_due = max(Decimal("0.00"), deposit - paid)
                if deposit_due > 0:
                    amount, kind = min(deposit_due, remaining), ReservationPayment.Kind.DEPOSIT
                else:
                    amount, kind = remaining, ReservationPayment.Kind.BALANCE
            payment = ReservationPayment.objects.create(
                reservation=reservation, customer=request.user, partner=reservation.partner,
                kind=kind, amount=amount, currency=currency, idempotency_key=key,
            )
        return Response(ReservationPaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class ReservationInstallmentScheduleView(APIView):
    """Private payment milestones visible only to the customer or owning partner."""
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        from .models import ReservationInstallment, ReservationRefund
        reservation = get_object_or_404(
            ReservationRequest.objects.select_related("partner", "customer").filter(
                Q(customer=request.user) | Q(partner__owner=request.user)
            ), pk=pk,
        )
        installments = list(ReservationInstallment.objects.filter(reservation=reservation).order_by("sequence"))
        captured = reservation.payments.filter(status=ReservationPayment.Status.CAPTURED).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        refunded = ReservationRefund.objects.filter(
            payment__reservation=reservation, status=ReservationRefund.Status.REFUNDED
        ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        remaining_paid = max(Decimal("0.00"), captured - refunded)
        rows = []
        for installment in installments:
            allocated = min(remaining_paid, installment.amount)
            remaining_paid -= allocated
            outstanding = installment.amount - allocated
            state = "paid" if outstanding <= 0 else ("overdue" if installment.due_at < timezone.now() else "upcoming")
            rows.append({
                "id": installment.pk, "sequence": installment.sequence, "kind": installment.kind,
                "amount": str(installment.amount), "paid_amount": str(allocated),
                "outstanding_amount": str(outstanding), "currency": installment.currency,
                "due_at": installment.due_at, "status": state,
            })
        return Response({
            "reservation_id": reservation.pk,
            "booking_reference": str(reservation.booking_reference or ""),
            "reservation_status": reservation.status,
            "currency": rows[0]["currency"] if rows else reservation.quoted_currency,
            "total_amount": str(sum((item.amount for item in installments), Decimal("0.00"))),
            "outstanding_amount": str(sum((Decimal(row["outstanding_amount"]) for row in rows), Decimal("0.00"))),
            "installments": rows,
        })


class AdminPaymentReconciliationView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        serializer = PaymentReconciliationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        with transaction.atomic():
            try:
                reservation_id = ReservationPayment.objects.only("reservation_id").get(pk=pk).reservation_id
                locked_reservation = ReservationRequest.objects.select_for_update().get(pk=reservation_id)
                payment = ReservationPayment.objects.select_for_update().select_related("partner").get(pk=pk)
                payment.reservation = locked_reservation
            except (ReservationPayment.DoesNotExist, ReservationRequest.DoesNotExist):
                from rest_framework.exceptions import NotFound
                raise NotFound("Payment record not found.")
            if payment.status != ReservationPayment.Status.PENDING:
                if payment.status == data["status"] and payment.provider_reference == (data.get("provider_reference") or None):
                    return Response(ReservationPaymentSerializer(payment).data)
                raise ValidationError("Only pending payment records can be reconciled.")
            if data["status"] == ReservationPayment.Status.CAPTURED and payment.reservation.status != ReservationRequest.Status.CONFIRMED:
                raise ValidationError("A payment cannot be captured for a cancelled or unconfirmed reservation.")
            if data["status"] == ReservationPayment.Status.CAPTURED and ReservationCancellationRequest.objects.filter(
                reservation=payment.reservation,
                status=ReservationCancellationRequest.Status.APPROVED,
            ).exists():
                raise ValidationError("A payment cannot be captured while an approved cancellation is being reconciled.")
            payment.provider = data["provider"]
            payment.provider_reference = data.get("provider_reference") or None
            payment.failure_reason = data.get("failure_reason", "")
            payment.status = data["status"]
            if payment.status == ReservationPayment.Status.CAPTURED:
                payment.captured_at = timezone.now()
            payment.save(update_fields=["provider", "provider_reference", "failure_reason", "status", "captured_at", "updated_at"])
            if payment.status == ReservationPayment.Status.CAPTURED:
                policy, _created = PartnerFinancialSettings.objects.get_or_create(partner=payment.partner)
                rate = policy.commission_rate
                commission = (payment.amount * rate / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                PartnerCommissionLedger.objects.get_or_create(
                    payment=payment,
                    defaults={
                        "partner": payment.partner,
                        "gross_amount": payment.amount,
                        "commission_rate": rate,
                        "commission_amount": commission,
                        "partner_net_amount": payment.amount - commission,
                    },
                )
        return Response(ReservationPaymentSerializer(payment).data)


class PartnerFinancialSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        partner_id = request.query_params.get("partner_id")
        partner = get_object_or_404(Partner, pk=partner_id, owner=request.user)
        captured_payments = ReservationPayment.objects.filter(
            partner=partner, status=ReservationPayment.Status.CAPTURED
        )
        captured_gross = captured_payments.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        refunded = ReservationRefund.objects.filter(
            payment__in=captured_payments, status=ReservationRefund.Status.REFUNDED
        ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        captured = captured_gross - refunded
        entries = PartnerCommissionLedger.objects.filter(partner=partner).select_related("payment")
        accrued_gross = entries.filter(status=PartnerCommissionLedger.Status.ACCRUED).aggregate(
            total=Sum("commission_amount")
        )["total"] or Decimal("0.00")
        net_gross = entries.exclude(status=PartnerCommissionLedger.Status.VOID).aggregate(
            total=Sum("partner_net_amount")
        )["total"] or Decimal("0.00")
        adjustments = PartnerCommissionAdjustment.objects.filter(partner=partner)
        commission_reversed = adjustments.aggregate(total=Sum("commission_reversal"))["total"] or Decimal("0.00")
        partner_net_reversed = adjustments.aggregate(total=Sum("partner_net_reversal"))["total"] or Decimal("0.00")
        accrued = accrued_gross - commission_reversed
        net = net_gross - partner_net_reversed
        return Response({
            "partner_id": partner.pk,
            "currency": partner.financial_settings.currency if hasattr(partner, "financial_settings") else "ZAR",
            "captured_payments_total": captured,
            "accrued_commission_total": accrued,
            "partner_net_total": net,
            "commission_entries": PartnerCommissionLedgerSerializer(entries, many=True).data,
            "payouts_enabled": False,
        })




def _finalize_provider_refund(refund, provider_reference="", reconciled_by=None):
    from .models import ReservationRefund, PartnerCommissionAdjustment, ReservationNotification, ReservationCancellationRequest
    with transaction.atomic():
        refund = ReservationRefund.objects.select_for_update().select_related("payment", "payment__partner").get(pk=refund.pk)
        payment = ReservationPayment.objects.select_for_update().select_related("partner").get(pk=refund.payment_id)
        if refund.status == ReservationRefund.Status.REFUNDED:
            return refund
        if refund.status != ReservationRefund.Status.PENDING:
            return refund
        refunded_total = ReservationRefund.objects.filter(
            payment=payment, status=ReservationRefund.Status.REFUNDED
        ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        if refund.amount > payment.amount - refunded_total:
            raise ValidationError("Provider-confirmed refund would exceed the remaining captured amount.")
        try:
            commission_entry = payment.commission_entry
        except PartnerCommissionLedger.DoesNotExist:
            raise ValidationError("The captured payment has no commission ledger entry.")
        prior_reversal = PartnerCommissionAdjustment.objects.filter(
            refund__payment=payment
        ).aggregate(total=Sum("commission_reversal"))["total"] or Decimal("0.00")
        target_reversal = (
            commission_entry.commission_amount * (refunded_total + refund.amount) / payment.amount
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        commission_reversal = min(
            commission_entry.commission_amount - prior_reversal,
            max(Decimal("0.00"), target_reversal - prior_reversal),
        )
        refund.status = ReservationRefund.Status.REFUNDED
        refund.provider_reference = provider_reference or refund.provider_reference
        refund.provider_status = "succeeded"
        refund.reconciled_at = timezone.now()
        if reconciled_by:
            refund.reconciled_by = reconciled_by
        refund.save(update_fields=["status", "provider_reference", "provider_status", "reconciled_at", "reconciled_by"])
        PartnerCommissionAdjustment.objects.get_or_create(
            refund=refund,
            defaults={
                "partner": payment.partner,
                "gross_refund": refund.amount,
                "commission_reversal": commission_reversal,
                "partner_net_reversal": refund.amount - commission_reversal,
            },
        )
        if refunded_total + refund.amount == payment.amount:
            payment.status = ReservationPayment.Status.REFUNDED
            payment.save(update_fields=["status", "updated_at"])
        from .refund_notifications import queue_refund_audit_email
        queue_refund_audit_email(refund)
        ReservationNotification.objects.create(
            recipient=payment.customer, reservation=payment.reservation, event=ReservationNotification.Event.REFUND_UPDATE,
            title="Refund confirmed",
            message=f"A refund of {refund.currency} {refund.amount} has been confirmed by the payment provider.",
        )
        cancellation = ReservationCancellationRequest.objects.filter(
            reservation=payment.reservation, status=ReservationCancellationRequest.Status.APPROVED
        ).first()
        if cancellation:
            _complete_approved_cancellation(cancellation)
        return refund


class AdminPaymentRefundInitiateView(APIView):
    """Staff-only gateway refund initiation; final status comes from provider evidence."""
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        from .models import ReservationRefund
        from .serializers import ReservationRefundSerializer
        key = str(request.data.get("idempotency_key", "")).strip()
        reason = str(request.data.get("reason", "")).strip()[:500]
        if not key or len(key) < 8 or len(key) > 100:
            raise ValidationError({"idempotency_key": "Provide an 8–100 character idempotency key."})
        try:
            amount = Decimal(str(request.data.get("amount"))).quantize(Decimal("0.01"))
        except Exception:
            raise ValidationError({"amount": "Provide a valid refund amount."})
        if amount <= 0:
            raise ValidationError({"amount": "Refund amount must be greater than zero."})
        with transaction.atomic():
            payment = get_object_or_404(
                ReservationPayment.objects.select_for_update().select_related("partner"), pk=pk
            )
            existing = ReservationRefund.objects.filter(idempotency_key=key).first()
            if existing:
                if existing.payment_id == payment.pk and existing.amount == amount:
                    return Response(ReservationRefundSerializer(existing).data)
                raise ValidationError("This idempotency key has already been used.")
            if payment.status != ReservationPayment.Status.CAPTURED or not payment.provider_reference:
                raise ValidationError("Only captured payments with a verified provider reference can be refunded.")
            if payment.provider not in {"payfast", "yoco"}:
                raise ValidationError("Automated refunds are available only for PayFast and Yoco payments.")
            if ReservationRefund.objects.filter(payment=payment, status=ReservationRefund.Status.PENDING).exists():
                raise ValidationError("A refund is already pending for this payment. Resolve it before starting another.")
            refunded = ReservationRefund.objects.filter(
                payment=payment, status=ReservationRefund.Status.REFUNDED
            ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
            if amount > payment.amount - refunded:
                raise ValidationError({"amount": "Refund exceeds the remaining captured amount."})
            refund = ReservationRefund.objects.create(
                payment=payment, amount=amount, currency=payment.currency,
                status=ReservationRefund.Status.PENDING, provider=payment.provider,
                idempotency_key=key, reason=reason, provider_status="request_created",
            )
        try:
            result = create_payfast_refund(payment, refund) if payment.provider == "payfast" else create_yoco_refund(payment, refund)
        except (GatewayError, ImproperlyConfigured) as exc:
            refund.provider_status = "submission_uncertain"
            refund.save(update_fields=["provider_status"])
            return Response({
                "refund": ReservationRefundSerializer(refund).data,
                "detail": str(exc),
                "manual_verification_required": True,
            }, status=status.HTTP_202_ACCEPTED)
        refund.provider_reference = result.get("provider_reference") or None
        refund.provider_status = result.get("status", "pending")
        refund.save(update_fields=["provider_reference", "provider_status"])
        if payment.provider == "yoco" and result.get("status") == "succeeded":
            refund = _finalize_provider_refund(refund, result.get("provider_reference", ""))
        return Response(ReservationRefundSerializer(refund).data, status=status.HTTP_202_ACCEPTED)


class AdminPayFastRefundVerifyView(APIView):
    """Verify PayFast refundable balance before staff finalise pending refunds."""
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        from .models import ReservationRefund
        from .serializers import ReservationRefundSerializer
        payment = get_object_or_404(ReservationPayment, pk=pk, provider="payfast")
        try:
            provider_state = query_payfast_refund(payment)
        except (GatewayError, ImproperlyConfigured) as exc:
            raise ValidationError(str(exc))
        if provider_state.get("status") not in {"COMPLETED", "REFUNDABLE"}:
            raise ValidationError("PayFast has not reported a verifiable refund state.")
        pending = list(ReservationRefund.objects.filter(
            payment=payment, status=ReservationRefund.Status.PENDING
        ).order_by("created_at"))
        if not pending:
            return Response({"refunds": [], "provider_status": provider_state.get("status")})
        available = provider_state.get("amount_available_for_refund")
        original = provider_state.get("amount_original")
        if available is None or original is None:
            raise ValidationError("PayFast refund query did not return original and remaining amounts.")
        refunded_by_provider = Decimal(str(int(original) - int(available))) / Decimal("100")
        already_reconciled = ReservationRefund.objects.filter(
            payment=payment, status=ReservationRefund.Status.REFUNDED
        ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        capacity = refunded_by_provider - already_reconciled
        results = []
        for refund in pending:
            if capacity < refund.amount:
                break
            results.append(_finalize_provider_refund(refund, refund.provider_reference or ""))
            capacity -= refund.amount
        return Response({
            "refunds": ReservationRefundSerializer(results, many=True).data,
            "provider_status": provider_state.get("status"),
            "provider_refunded_total": refunded_by_provider,
        })


class AdminPaymentRefundView(APIView):
    """Staff reconcile an externally completed refund; this endpoint does not call a gateway."""
    permission_classes = [IsAdminUser]

    def get(self, request, pk):
        from .models import ReservationRefund
        from .serializers import ReservationRefundSerializer
        payment = get_object_or_404(ReservationPayment, pk=pk)
        refunds = ReservationRefund.objects.filter(payment=payment)
        return Response(ReservationRefundSerializer(refunds, many=True).data)

    def post(self, request, pk):
        from decimal import ROUND_HALF_UP
        from .models import ReservationRefund, PartnerCommissionAdjustment
        from .serializers import RefundReconciliationSerializer, ReservationRefundSerializer

        serializer = RefundReconciliationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        with transaction.atomic():
            try:
                reservation_id = ReservationPayment.objects.only("reservation_id").get(pk=pk).reservation_id
                reservation = ReservationRequest.objects.select_for_update().get(pk=reservation_id)
                payment = ReservationPayment.objects.select_for_update().select_related("partner").get(pk=pk)
            except (ReservationPayment.DoesNotExist, ReservationRequest.DoesNotExist):
                from rest_framework.exceptions import NotFound
                raise NotFound("Payment record not found.")

            if payment.status not in (ReservationPayment.Status.CAPTURED, ReservationPayment.Status.REFUNDED):
                raise ValidationError("Only captured payments can be refunded.")
            if not payment.provider_reference:
                raise ValidationError("The captured payment must have a verified provider reference.")

            duplicate = ReservationRefund.objects.filter(provider_reference=data["provider_reference"]).first()
            if duplicate:
                if duplicate.payment_id == payment.pk and duplicate.amount == data["amount"] and duplicate.status == ReservationRefund.Status.REFUNDED:
                    return Response(ReservationRefundSerializer(duplicate).data)
                raise ValidationError("This provider refund reference has already been used.")

            refunded_total = ReservationRefund.objects.filter(
                payment=payment, status=ReservationRefund.Status.REFUNDED
            ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
            remaining = payment.amount - refunded_total
            amount = data["amount"]
            if amount > remaining:
                raise ValidationError({"amount": f"Refund exceeds the remaining refundable amount of {remaining} {payment.currency}."})

            refund = ReservationRefund.objects.create(
                payment=payment, amount=amount, currency=payment.currency,
                status=ReservationRefund.Status.REFUNDED, provider=data["provider"],
                provider_reference=data["provider_reference"], idempotency_key="manual:" + hashlib.sha256(data["provider_reference"].encode("utf-8")).hexdigest(),
                provider_status="reconciled", reason=data.get("reason", ""),
                reconciled_by=request.user, reconciled_at=timezone.now(),
            )

            try:
                commission_entry = payment.commission_entry
            except PartnerCommissionLedger.DoesNotExist:
                raise ValidationError("The captured payment has no commission ledger entry; refund reconciliation was not completed.")

            prior_reversal = PartnerCommissionAdjustment.objects.filter(
                refund__payment=payment
            ).aggregate(total=Sum("commission_reversal"))["total"] or Decimal("0.00")
            target_reversal = (
                commission_entry.commission_amount * (refunded_total + amount) / payment.amount
            ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            commission_reversal = min(
                commission_entry.commission_amount - prior_reversal,
                max(Decimal("0.00"), target_reversal - prior_reversal),
            )
            PartnerCommissionAdjustment.objects.create(
                refund=refund, partner=payment.partner, gross_refund=amount,
                commission_reversal=commission_reversal,
                partner_net_reversal=amount - commission_reversal,
            )

            if refunded_total + amount == payment.amount:
                payment.status = ReservationPayment.Status.REFUNDED
                payment.save(update_fields=["status", "updated_at"])

        from .refund_notifications import queue_refund_audit_email
        queue_refund_audit_email(refund)
        ReservationNotification.objects.create(
            recipient=payment.customer, reservation=payment.reservation,
            event=ReservationNotification.Event.REFUND_UPDATE,
            title="Refund reconciled",
            message=f"A refund of {refund.currency} {refund.amount} has been reconciled by XGetawaySX staff.",
        )
        cancellation = ReservationCancellationRequest.objects.filter(
            reservation=payment.reservation, status=ReservationCancellationRequest.Status.APPROVED
        ).first()
        if cancellation:
            _complete_approved_cancellation(cancellation)
        return Response(ReservationRefundSerializer(refund).data, status=status.HTTP_201_CREATED)


class ReservationCheckoutStartView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        provider = str(request.data.get("provider", "")).strip().lower()
        if provider not in {"payfast", "yoco"}:
            raise ValidationError({"provider": "Choose payfast or yoco."})
        with transaction.atomic():
            payment = get_object_or_404(
                ReservationPayment.objects.select_for_update().select_related("reservation"),
                pk=pk, customer=request.user,
            )
            if payment.status != ReservationPayment.Status.PENDING:
                raise ValidationError("Only pending payments can start checkout.")
            if payment.reservation.status != ReservationRequest.Status.CONFIRMED:
                raise ValidationError("Checkout is available only for confirmed reservations.")
            cancellation_in_progress = ReservationCancellationRequest.objects.filter(
                reservation=payment.reservation,
                status=ReservationCancellationRequest.Status.APPROVED,
            ).exists()
            if cancellation_in_progress:
                raise ValidationError(
                    "Checkout is blocked while an approved cancellation is being reconciled."
                )
            if payment.provider not in {"manual_reconciliation", provider}:
                raise ValidationError("This payment has already been assigned to another provider.")
            if payment.checkout_url and payment.checkout_session_id:
                if payment.provider == "payfast":
                    result = build_payfast_checkout(payment)
                else:
                    result = {
                        "checkout_url": payment.checkout_url,
                        "checkout_session_id": payment.checkout_session_id,
                        "form_fields": None,
                    }
            else:
                try:
                    result = (
                        build_payfast_checkout(payment)
                        if provider == "payfast" else create_yoco_checkout(payment)
                    )
                except (GatewayError, ImproperlyConfigured) as exc:
                    raise ValidationError(str(exc))
                payment.provider = provider
                payment.checkout_url = result["checkout_url"]
                payment.checkout_session_id = result["checkout_session_id"]
                payment.save(update_fields=["provider", "checkout_url", "checkout_session_id", "updated_at"])
        return Response({
            "payment": ReservationPaymentSerializer(payment).data,
            "provider": provider,
            "checkout_url": result["checkout_url"],
            "form_fields": result.get("form_fields"),
        })


class PaymentProviderWebhookView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    parser_classes = []

    def post(self, request, provider):
        provider = provider.lower()
        raw_body = request.body
        if provider == "yoco":
            verified, verification_result = verify_yoco_webhook(raw_body, request.headers)
            if not verified:
                return Response({"detail": verification_result}, status=status.HTTP_400_BAD_REQUEST)
            event_id = verification_result
            try:
                event = json.loads(raw_body.decode("utf-8"))
            except (UnicodeDecodeError, ValueError):
                return Response({"detail": "Invalid JSON webhook body."}, status=status.HTTP_400_BAD_REQUEST)
            if not isinstance(event, dict) or not isinstance(event.get("payload"), dict):
                return Response({"detail": "Invalid Yoco event structure."}, status=status.HTTP_400_BAD_REQUEST)
            event_type = event.get("type")
            payload = event["payload"]
            metadata = payload.get("metadata")
            checkout_id = metadata.get("checkoutId") if isinstance(metadata, dict) else None
            if event_type in {"refund.succeeded", "refund.failed"}:
                if not checkout_id:
                    return Response({"detail": "Yoco refund event has no checkout reference."}, status=status.HTTP_400_BAD_REQUEST)
                try:
                    payment = ReservationPayment.objects.get(provider="yoco", checkout_session_id=str(checkout_id))
                except ReservationPayment.DoesNotExist:
                    return Response({"detail": "Yoco refund checkout is not recognised."}, status=status.HTTP_404_NOT_FOUND)
                if payload.get("currency") != payment.currency or not isinstance(payload.get("amount"), int):
                    return Response({"detail": "Yoco refund amount or currency is invalid."}, status=status.HTTP_400_BAD_REQUEST)
                refund_amount = (Decimal(payload["amount"]) / Decimal("100")).quantize(Decimal("0.01"))
                with transaction.atomic():
                    event_record, created = PaymentProviderEvent.objects.get_or_create(
                        provider="yoco", event_id=event_id,
                        defaults={"payload_sha256": hashlib.sha256(raw_body).hexdigest(), "signature_verified": True},
                    )
                    if not created:
                        return Response({"received": True, "duplicate": True}, status=status.HTTP_200_OK)
                    refund = ReservationRefund.objects.select_for_update().filter(
                        payment=payment, amount=refund_amount,
                        status=ReservationRefund.Status.PENDING,
                    ).order_by("created_at").first()
                    if not refund:
                        # A synchronous success response may already have finalised this refund.
                        refund = ReservationRefund.objects.filter(
                            payment=payment, amount=refund_amount,
                            status=ReservationRefund.Status.REFUNDED,
                        ).order_by("-reconciled_at").first()
                        if refund:
                            event_record.processed_at = timezone.now()
                            event_record.save(update_fields=["processed_at"])
                            return Response({"received": True, "already_reconciled": True}, status=status.HTTP_200_OK)
                        event_record.delete()
                        return Response({"detail": "No matching pending Yoco refund exists."}, status=status.HTTP_404_NOT_FOUND)
                    if event_type == "refund.succeeded":
                        refund = _finalize_provider_refund(refund, str(payload.get("id") or event_id))
                    else:
                        refund.status = ReservationRefund.Status.FAILED
                        refund.provider_status = str(payload.get("failureReason") or "failed")[:40]
                        refund.save(update_fields=["status", "provider_status"])
                    event_record.processed_at = timezone.now()
                    event_record.save(update_fields=["processed_at"])
                return Response({"received": True}, status=status.HTTP_200_OK)
            if event_type != "payment.succeeded":
                return Response({"received": True}, status=status.HTTP_200_OK)
            if not checkout_id:
                return Response({"detail": "Yoco payment event has no checkout reference."}, status=status.HTTP_400_BAD_REQUEST)
            try:
                payment = ReservationPayment.objects.select_related("reservation", "partner").get(
                    provider="yoco", checkout_session_id=str(checkout_id)
                )
            except ReservationPayment.DoesNotExist:
                return Response({"detail": "Checkout session is not recognised."}, status=status.HTTP_404_NOT_FOUND)
            expected_cents = int((payment.amount * Decimal("100")).quantize(Decimal("1")))
            if payload.get("amount") != expected_cents or payload.get("currency") != payment.currency:
                return Response({"detail": "Yoco amount or currency does not match the reservation payment."}, status=status.HTTP_400_BAD_REQUEST)
            provider_reference = str(checkout_id)
            success = payload.get("status") == "succeeded"
            payload_hash = hashlib.sha256(raw_body).hexdigest()
        elif provider == "payfast":
            form_data = dict(parse_qsl(raw_body.decode("utf-8"), keep_blank_values=True))
            if not verify_payfast_signature(form_data):
                return Response({"detail": "Invalid PayFast ITN signature."}, status=status.HTTP_400_BAD_REQUEST)
            if not verify_payfast_source_ip(request.META.get("REMOTE_ADDR")):
                return Response({"detail": "PayFast source IP could not be verified."}, status=status.HTTP_403_FORBIDDEN)
            configured_merchant = str(getattr(settings, "PAYFAST_MERCHANT_ID", ""))
            if not configured_merchant or form_data.get("merchant_id") != configured_merchant:
                return Response({"detail": "PayFast merchant ID does not match."}, status=status.HTTP_400_BAD_REQUEST)
            if not validate_payfast_itn(raw_body):
                return Response({"detail": "PayFast server-side ITN validation failed."}, status=status.HTTP_400_BAD_REQUEST)
            try:
                payment = ReservationPayment.objects.select_related("reservation", "partner").get(
                    pk=int(form_data.get("m_payment_id", "0")), provider="payfast"
                )
            except (ReservationPayment.DoesNotExist, TypeError, ValueError):
                return Response({"detail": "PayFast payment reference is not recognised."}, status=status.HTTP_404_NOT_FOUND)
            try:
                gross = Decimal(str(form_data.get("amount_gross", ""))).quantize(Decimal("0.01"))
            except Exception:
                return Response({"detail": "PayFast gross amount is invalid."}, status=status.HTTP_400_BAD_REQUEST)
            if gross != payment.amount or payment.currency != "ZAR":
                return Response({"detail": "PayFast amount or currency does not match the reservation payment."}, status=status.HTTP_400_BAD_REQUEST)
            event_status = str(form_data.get("payment_status", "")).upper()
            if event_status not in {"COMPLETE", "CANCELLED"}:
                return Response({"received": True}, status=status.HTTP_200_OK)
            provider_reference = str(form_data.get("pf_payment_id", "")).strip()
            if not provider_reference:
                return Response({"detail": "PayFast transaction reference is missing."}, status=status.HTTP_400_BAD_REQUEST)
            event_id = f"{provider_reference}:{event_status}"
            success = event_status == "COMPLETE"
            payload_hash = hashlib.sha256(raw_body).hexdigest()
        else:
            return Response({"detail": "Unsupported payment provider."}, status=status.HTTP_404_NOT_FOUND)

        with transaction.atomic():
            try:
                reservation = ReservationRequest.objects.select_for_update().get(pk=payment.reservation_id)
                locked_payment = ReservationPayment.objects.select_for_update().get(pk=payment.pk)
            except (ReservationRequest.DoesNotExist, ReservationPayment.DoesNotExist):
                return Response({"detail": "Payment record no longer exists."}, status=status.HTTP_404_NOT_FOUND)
            event_record, created = PaymentProviderEvent.objects.get_or_create(
                provider=provider, event_id=event_id,
                defaults={"payload_sha256": payload_hash, "signature_verified": True},
            )
            if not created:
                return Response({"received": True, "duplicate": True}, status=status.HTTP_200_OK)
            if locked_payment.status == ReservationPayment.Status.PENDING:
                if success:
                    if reservation.status != ReservationRequest.Status.CONFIRMED:
                        event_record.delete()
                        return Response({"detail": "Cannot capture a payment for an unconfirmed reservation."}, status=status.HTTP_409_CONFLICT)
                    if ReservationCancellationRequest.objects.filter(
                        reservation=reservation,
                        status=ReservationCancellationRequest.Status.APPROVED,
                    ).exists():
                        event_record.delete()
                        return Response(
                            {"detail": "Cannot capture a payment while an approved cancellation is being reconciled."},
                            status=status.HTTP_409_CONFLICT,
                        )
                    locked_payment.status = ReservationPayment.Status.CAPTURED
                    locked_payment.provider_reference = provider_reference
                    locked_payment.captured_at = timezone.now()
                    locked_payment.save(update_fields=["status", "provider_reference", "captured_at", "updated_at"])
                    policy, _created = PartnerFinancialSettings.objects.get_or_create(partner=locked_payment.partner)
                    commission = (locked_payment.amount * policy.commission_rate / Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                    PartnerCommissionLedger.objects.get_or_create(
                        payment=locked_payment,
                        defaults={
                            "partner": locked_payment.partner,
                            "gross_amount": locked_payment.amount,
                            "commission_rate": policy.commission_rate,
                            "commission_amount": commission,
                            "partner_net_amount": locked_payment.amount - commission,
                        },
                    )
                else:
                    locked_payment.status = ReservationPayment.Status.FAILED
                    locked_payment.failure_reason = f"{provider.title()} reported payment failure."
                    locked_payment.save(update_fields=["status", "failure_reason", "updated_at"])
            elif success and locked_payment.status == ReservationPayment.Status.CAPTURED and locked_payment.provider_reference == provider_reference:
                pass
            else:
                event_record.delete()
                return Response({"detail": "Payment state conflicts with this provider event."}, status=status.HTTP_409_CONFLICT)
            event_record.processed_at = timezone.now()
            event_record.save(update_fields=["processed_at"])
        return Response({"received": True}, status=status.HTTP_200_OK)


# Customer marketing preferences are deliberately separate from essential booking emails.
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .models import CustomerEmailPreference


class CustomerEmailPreferenceView(APIView):
    permission_classes = [IsAuthenticated]

    def _preference(self, user):
        preference, _created = CustomerEmailPreference.objects.get_or_create(user=user)
        return preference

    def get(self, request):
        preference = self._preference(request.user)
        return Response({
            "marketing_opt_in": preference.marketing_opt_in,
            "updated_at": preference.updated_at,
            "essential_transactional_emails": True,
        })

    def patch(self, request):
        value = request.data.get("marketing_opt_in")
        if not isinstance(value, bool):
            return Response(
                {"marketing_opt_in": "Provide true or false."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        preference = self._preference(request.user)
        preference.marketing_opt_in = value
        preference.save(update_fields=["marketing_opt_in", "updated_at"])
        return Response({
            "marketing_opt_in": preference.marketing_opt_in,
            "updated_at": preference.updated_at,
            "essential_transactional_emails": True,
        })


class MarketingUnsubscribeView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, token):
        try:
            preference = CustomerEmailPreference.objects.get(unsubscribe_token=token)
        except (CustomerEmailPreference.DoesNotExist, ValueError):
            return Response(
                {"detail": "This unsubscribe link is invalid or has expired."},
                status=status.HTTP_404_NOT_FOUND,
            )
        if preference.marketing_opt_in:
            preference.marketing_opt_in = False
            preference.save(update_fields=["marketing_opt_in", "updated_at"])
        return Response({
            "detail": "You are unsubscribed from marketing emails.",
            "marketing_opt_in": False,
            "essential_transactional_emails": True,
        })


# Partner business verification and onboarding workflow.
from .models import PartnerVerificationSubmission, PartnerVerificationEvent, PartnerVerificationDocument


class PartnerOwnedProfileListView(APIView):
    """Private partner-profile listing for the authenticated owner."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profiles = Partner.objects.filter(owner=request.user).order_by("name")
        return Response(PublicPartnerSerializer(profiles, many=True).data)


class PartnerVerificationOnboardingView(APIView):
    permission_classes = [IsAuthenticated]

    editable_fields = (
        "legal_business_name", "registration_number", "is_sole_proprietor",
        "tax_number", "contact_person", "contact_email", "contact_phone",
        "physical_address", "document_checklist",
    )
    allowed_documents = {
        "business_registration", "proof_of_address", "owner_identity",
        "tax_certificate", "operating_licence",
    }

    def _get_owned_partner(self, request, partner_id):
        try:
            return Partner.objects.get(pk=partner_id, owner=request.user)
        except Partner.DoesNotExist:
            from rest_framework.exceptions import NotFound
            raise NotFound("Partner profile not found.")

    def _payload(self, submission):
        return {
            "id": submission.pk,
            "partner_id": submission.partner_id,
            "partner_name": submission.partner.name,
            "legal_business_name": submission.legal_business_name,
            "registration_number": submission.registration_number,
            "is_sole_proprietor": submission.is_sole_proprietor,
            "tax_number": submission.tax_number,
            "contact_person": submission.contact_person,
            "contact_email": submission.contact_email,
            "contact_phone": submission.contact_phone,
            "physical_address": submission.physical_address,
            "document_checklist": submission.document_checklist,
            "status": submission.status,
            "submitted_at": submission.submitted_at,
            "reviewed_at": submission.reviewed_at,
            "review_notes": submission.review_notes,
            "documents": [
                {"id": item.pk, "document_type": item.document_type,
                 "original_filename": item.original_filename, "uploaded_at": item.uploaded_at}
                for item in submission.documents.all()
            ],
            "events": [
                {"event_type": event.event_type, "details": event.details, "created_at": event.created_at}
                for event in submission.events.all()[:20]
            ],
            "updated_at": submission.updated_at,
        }

    def get(self, request):
        partner_id = request.query_params.get("partner_id")
        if not partner_id:
            return Response({"partner_id": "This query parameter is required."}, status=status.HTTP_400_BAD_REQUEST)
        partner = self._get_owned_partner(request, partner_id)
        try:
            submission = PartnerVerificationSubmission.objects.get(partner=partner)
        except PartnerVerificationSubmission.DoesNotExist:
            return Response({"detail": "No onboarding submission exists yet.", "partner_id": partner.pk}, status=status.HTTP_404_NOT_FOUND)
        return Response(self._payload(submission))

    def post(self, request):
        partner_id = request.data.get("partner_id")
        if not partner_id:
            return Response({"partner_id": "This field is required."}, status=status.HTTP_400_BAD_REQUEST)
        partner = self._get_owned_partner(request, partner_id)
        submission, created = PartnerVerificationSubmission.objects.get_or_create(partner=partner)
        if submission.status in (PartnerVerificationSubmission.Status.SUBMITTED, PartnerVerificationSubmission.Status.APPROVED, PartnerVerificationSubmission.Status.REJECTED):
            return Response({"detail": "This submission is locked. A submitted review must be returned for changes before editing."}, status=status.HTTP_409_CONFLICT)

        changed = []
        for field in self.editable_fields:
            if field in request.data:
                value = request.data[field]
                if field == "document_checklist":
                    if not isinstance(value, list) or any(item not in self.allowed_documents for item in value):
                        return Response({"document_checklist": "Use a list of supported document type identifiers."}, status=status.HTTP_400_BAD_REQUEST)
                if field == "is_sole_proprietor" and not isinstance(value, bool):
                    return Response({"is_sole_proprietor": "Provide true or false."}, status=status.HTTP_400_BAD_REQUEST)
                setattr(submission, field, value)
                changed.append(field)

        if request.data.get("submit") is True:
            missing = []
            if not submission.legal_business_name.strip():
                missing.append("legal_business_name")
            if not submission.is_sole_proprietor and not submission.registration_number.strip():
                missing.append("registration_number or is_sole_proprietor")
            if not submission.contact_person.strip():
                missing.append("contact_person")
            if not submission.contact_email.strip():
                missing.append("contact_email")
            if not submission.contact_phone.strip():
                missing.append("contact_phone")
            if not submission.physical_address.strip():
                missing.append("physical_address")
            if not submission.document_checklist:
                missing.append("document_checklist")
            uploaded_types = set(submission.documents.values_list("document_type", flat=True))
            missing_documents = sorted(set(submission.document_checklist) - uploaded_types)
            if missing_documents:
                missing.append({"documents_not_uploaded": missing_documents})
            if missing:
                return Response({"missing_fields": missing}, status=status.HTTP_400_BAD_REQUEST)
            submission.status = PartnerVerificationSubmission.Status.SUBMITTED
            submission.submitted_at = timezone.now()
            submission.reviewed_by = None
            submission.reviewed_at = None
            submission.review_notes = ""
            changed.extend(["status", "submitted_at", "reviewed_by", "reviewed_at", "review_notes"])

        submission.save()
        event_type = "submitted" if request.data.get("submit") is True else ("created" if created else "updated")
        PartnerVerificationEvent.objects.create(
            submission=submission, actor=request.user, event_type=event_type,
            details={"changed_fields": sorted(set(changed))},
        )
        return Response(self._payload(submission), status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class PartnerVerificationQueueView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not request.user.is_staff:
            raise PermissionDenied("Only verification staff can access the onboarding queue.")
        submissions = PartnerVerificationSubmission.objects.filter(
            status=PartnerVerificationSubmission.Status.SUBMITTED
        ).select_related("partner", "partner__owner").order_by("submitted_at")
        return Response([{
            "id": item.pk,
            "partner_id": item.partner_id,
            "partner_name": item.partner.name,
            "partner_owner_email": item.partner.owner.email,
            "legal_business_name": item.legal_business_name,
            "registration_number": item.registration_number,
            "is_sole_proprietor": item.is_sole_proprietor,
            "contact_person": item.contact_person,
            "contact_email": item.contact_email,
            "contact_phone": item.contact_phone,
            "physical_address": item.physical_address,
            "document_checklist": item.document_checklist,
            "submitted_at": item.submitted_at,
        } for item in submissions])


def send_partner_verification_review_notice(submission):
    """Notify the partner owner without making email delivery a condition of review."""
    owner_email = submission.partner.owner.email
    if not owner_email:
        return
    status_labels = {
        PartnerVerificationSubmission.Status.APPROVED: "approved",
        PartnerVerificationSubmission.Status.CHANGES_REQUESTED: "returned for changes",
        PartnerVerificationSubmission.Status.REJECTED: "not approved",
    }
    decision_label = status_labels.get(submission.status, submission.status.replace("_", " "))
    subject = f"XGetawaySX partner verification: {decision_label}"
    message = (
        f"Hello {submission.partner.owner.get_full_name() or submission.partner.name},\n\n"
        f"The verification review for {submission.legal_business_name or submission.partner.name} "
        f"has been completed. Your application is {decision_label}.\n\n"
        f"Review notes: {submission.review_notes or 'No additional notes were provided.'}\n\n"
        "Sign in to your XGetawaySX partner account and open Partner Onboarding to view "
        "your application status and any next steps.\n\n"
        "This is an automated notification from XGetawaySX."
    )
    send_mail(
        subject, message, settings.DEFAULT_FROM_EMAIL, [owner_email],
        fail_silently=True,
    )


class PartnerVerificationReviewView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        if not request.user.is_staff:
            raise PermissionDenied("Only verification staff can review onboarding submissions.")
        try:
            submission = PartnerVerificationSubmission.objects.select_related("partner").get(pk=pk)
        except PartnerVerificationSubmission.DoesNotExist:
            from rest_framework.exceptions import NotFound
            raise NotFound("Verification submission not found.")
        if submission.status != PartnerVerificationSubmission.Status.SUBMITTED:
            return Response({"detail": "Only submitted applications can be reviewed."}, status=status.HTTP_409_CONFLICT)
        decision = request.data.get("decision")
        allowed = {
            PartnerVerificationSubmission.Status.APPROVED,
            PartnerVerificationSubmission.Status.CHANGES_REQUESTED,
            PartnerVerificationSubmission.Status.REJECTED,
        }
        if decision not in allowed:
            return Response({"decision": "Choose approved, changes_requested, or rejected."}, status=status.HTTP_400_BAD_REQUEST)
        notes = str(request.data.get("review_notes", "")).strip()
        if decision in (PartnerVerificationSubmission.Status.CHANGES_REQUESTED, PartnerVerificationSubmission.Status.REJECTED) and not notes:
            return Response({"review_notes": "A reason is required for this decision."}, status=status.HTTP_400_BAD_REQUEST)
        submission.status = decision
        submission.reviewed_by = request.user
        submission.reviewed_at = timezone.now()
        submission.review_notes = notes
        submission.save(update_fields=["status", "reviewed_by", "reviewed_at", "review_notes", "updated_at"])
        PartnerVerificationEvent.objects.create(
            submission=submission, actor=request.user, event_type=decision,
            details={"review_notes": notes},
        )
        send_partner_verification_review_notice(submission)
        return Response({
            "id": submission.pk, "partner_id": submission.partner_id,
            "status": submission.status, "reviewed_at": submission.reviewed_at,
            "reviewed_by": request.user.email, "review_notes": submission.review_notes,
        })


class PartnerVerificationDocumentView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def _submission(self, request, submission_id):
        try:
            submission = PartnerVerificationSubmission.objects.select_related("partner").get(pk=submission_id)
        except PartnerVerificationSubmission.DoesNotExist:
            from rest_framework.exceptions import NotFound
            raise NotFound("Verification submission not found.")
        if not request.user.is_staff and submission.partner.owner_id != request.user.id:
            raise PermissionDenied("You can only access documents for your own partner verification.")
        return submission

    def get(self, request, submission_id):
        submission = self._submission(request, submission_id)
        documents = submission.documents.select_related("uploaded_by")
        return Response([{
            "id": item.pk,
            "document_type": item.document_type,
            "original_filename": item.original_filename,
            "uploaded_at": item.uploaded_at,
            "uploaded_by": item.uploaded_by.email,
            "download_url": f"/api/v1/partners/partner/onboarding/documents/{item.pk}/",
        } for item in documents])

    def post(self, request, submission_id):
        submission = self._submission(request, submission_id)
        if request.user.is_staff:
            raise PermissionDenied("Verification evidence must be uploaded by the partner owner.")
        if submission.status not in (
            PartnerVerificationSubmission.Status.DRAFT,
            PartnerVerificationSubmission.Status.CHANGES_REQUESTED,
        ):
            return Response({"detail": "Documents can only be uploaded to a draft or returned application."}, status=status.HTTP_409_CONFLICT)
        document_type = str(request.data.get("document_type", "")).strip()
        allowed = dict(PartnerVerificationDocument._meta.get_field("document_type").choices)
        if document_type not in allowed:
            return Response({"document_type": "Choose a supported document type."}, status=status.HTTP_400_BAD_REQUEST)
        upload = request.FILES.get("file")
        if upload is None:
            return Response({"file": "Attach a PDF, JPEG, PNG or WebP file."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            document = PartnerVerificationDocument(
                submission=submission, document_type=document_type,
                file=upload, original_filename=upload.name[:255],
                uploaded_by=request.user,
            )
            document.full_clean()
            document.save()
        except Exception as exc:
            from django.core.exceptions import ValidationError as DjangoValidationError
            if isinstance(exc, DjangoValidationError):
                return Response({"file": exc.message_dict if hasattr(exc, "message_dict") else exc.messages}, status=status.HTTP_400_BAD_REQUEST)
            raise
        checklist = list(submission.document_checklist or [])
        if document_type not in checklist:
            checklist.append(document_type)
            submission.document_checklist = checklist
            submission.save(update_fields=["document_checklist", "updated_at"])
        PartnerVerificationEvent.objects.create(
            submission=submission, actor=request.user, event_type="document_uploaded",
            details={"document_type": document_type, "document_id": document.pk},
        )
        return Response({
            "id": document.pk, "document_type": document.document_type,
            "original_filename": document.original_filename,
            "uploaded_at": document.uploaded_at,
        }, status=status.HTTP_201_CREATED)


class PartnerVerificationDocumentDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, document_id):
        try:
            document = PartnerVerificationDocument.objects.select_related(
                "submission__partner", "uploaded_by"
            ).get(pk=document_id)
        except PartnerVerificationDocument.DoesNotExist:
            raise Http404("Verification document not found.")
        if not request.user.is_staff and document.submission.partner.owner_id != request.user.id:
            raise PermissionDenied("You cannot access this verification document.")
        response = FileResponse(
            document.file.open("rb"), as_attachment=True,
            filename=document.original_filename,
        )
        response["Cache-Control"] = "private, no-store"
        response["X-Content-Type-Options"] = "nosniff"
        return response


from .models import OrganisedTrip, TripRegistration
from .serializers import (
    OrganisedTripPublicSerializer, TripRegistrationCreateSerializer,
    TripRegistrationSerializer,
)


class PublicOrganisedTripListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        trips = OrganisedTrip.objects.filter(
            is_published=True,
            start_date__gte=timezone.localdate(),
        ).order_by("start_date")
        destination = request.query_params.get("destination", "").strip()[:100]
        if destination:
            trips = trips.filter(destination__icontains=destination)
        return Response(OrganisedTripPublicSerializer(trips, many=True).data)


class TripRegistrationListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        registrations = TripRegistration.objects.filter(
            traveller=request.user
        ).select_related("trip").order_by("-created_at")
        return Response(TripRegistrationSerializer(registrations, many=True).data)

    def post(self, request):
        from django.db import transaction
        from django.db.models import Sum
        from rest_framework.exceptions import NotFound

        serializer = TripRegistrationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        trip_id = request.data.get("trip_id")
        if not str(trip_id or "").isdigit():
            raise ValidationError({"trip_id": "Choose a valid organised trip."})

        with transaction.atomic():
            try:
                trip = OrganisedTrip.objects.select_for_update().get(
                    pk=int(trip_id), is_published=True
                )
            except OrganisedTrip.DoesNotExist:
                raise NotFound("This organised trip is not available.")

            today = timezone.localdate()
            if not trip.registration_open:
                raise ValidationError({"trip": "Registration is currently closed for this trip."})
            if trip.start_date <= today:
                raise ValidationError({"trip": "Registration is no longer available for this departure."})
            if trip.registration_deadline and trip.registration_deadline < today:
                raise ValidationError({"trip": "The registration deadline has passed."})

            existing = TripRegistration.objects.select_for_update().filter(
                trip=trip, traveller=request.user
            ).first()
            if existing and existing.status != TripRegistration.Status.CANCELLED:
                raise ValidationError({"trip": "You already have an active registration for this trip."})

            party_size = serializer.validated_data["party_size"]
            booked = trip.registrations.filter(
                status__in=(TripRegistration.Status.REQUESTED, TripRegistration.Status.CONFIRMED)
            ).aggregate(total=Sum("party_size"))["total"] or 0
            if booked + party_size > trip.capacity:
                remaining = max(0, trip.capacity - booked)
                raise ValidationError({"party_size": f"Only {remaining} spaces remain."})

            values = {
                "party_size": party_size,
                "introduction": serializer.validated_data.get("introduction", ""),
                "interests": serializer.validated_data.get("interests", ""),
                "status": TripRegistration.Status.REQUESTED,
            }
            if existing:
                for key, value in values.items():
                    setattr(existing, key, value)
                existing.save()
                registration = existing
            else:
                registration = TripRegistration.objects.create(
                    trip=trip, traveller=request.user, **values
                )

        return Response(
            TripRegistrationSerializer(registration).data,
            status=status.HTTP_201_CREATED,
        )


class TripRegistrationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        from django.db import transaction
        from django.db.models import Sum
        from rest_framework.exceptions import NotFound

        with transaction.atomic():
            try:
                registration = TripRegistration.objects.select_for_update().select_related(
                    "trip"
                ).get(pk=pk, traveller=request.user)
            except TripRegistration.DoesNotExist:
                raise NotFound("Trip registration not found.")
            if registration.status == TripRegistration.Status.CANCELLED:
                return Response(TripRegistrationSerializer(registration).data)
            registration.status = TripRegistration.Status.CANCELLED
            registration.save(update_fields=["status", "updated_at"])
        return Response(TripRegistrationSerializer(registration).data)
