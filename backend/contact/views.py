from django.conf import settings
from django.core.mail import BadHeaderError, send_mail
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from .serializers import ContactEnquirySerializer


class ContactEnquiryThrottle(AnonRateThrottle):
    rate = "5/hour"


class ContactEnquiryView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ContactEnquiryThrottle]

    def post(self, request):
        serializer = ContactEnquirySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        # Honeypot field: silently accept automated submissions without sending mail.
        if data.get("website"):
            return Response({"detail": "Your enquiry has been received."}, status=status.HTTP_202_ACCEPTED)

        labels = {"traveller": "Traveller", "partner": "Partner", "general": "General"}
        subject = data.get("subject", "").strip() or f"{labels[data['enquiry_type']]} enquiry — XGetawaySX"
        body = (
            "A new enquiry was submitted through the XGetawaySX website.\n\n"
            f"Name: {data['name']}\nEmail: {data['email']}\n"
            f"Type: {labels[data['enquiry_type']]}\nSubject: {subject}\n\n"
            f"Message:\n{data['message']}\n"
        )
        try:
            sent = send_mail(
                subject=f"[XGetawaySX] {subject}",
                message=body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.DEFAULT_FROM_EMAIL],
                fail_silently=False,
                reply_to=[data["email"]],
            )
        except (BadHeaderError, OSError, Exception):
            return Response(
                {"detail": "We could not send your enquiry right now. Please try again shortly or email info@courtesydesignssoluxions.co.za."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        if sent != 1:
            return Response({"detail": "We could not send your enquiry right now. Please try again shortly."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response({"detail": "Thank you. Your enquiry has been sent to the XGetawaySX team."}, status=status.HTTP_201_CREATED)
