from rest_framework import serializers


class ContactEnquirySerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120)
    email = serializers.EmailField(max_length=254)
    enquiry_type = serializers.ChoiceField(choices=(
        ("traveller", "Traveller enquiry"),
        ("partner", "Partner enquiry"),
        ("general", "General enquiry"),
    ))
    subject = serializers.CharField(max_length=160, required=False, allow_blank=True)
    message = serializers.CharField(max_length=5000)
    website = serializers.CharField(required=False, allow_blank=True, write_only=True)

    def validate_name(self, value):
        return " ".join(value.split())

    def validate_message(self, value):
        value = value.strip()
        if len(value) < 10:
            raise serializers.ValidationError("Please provide a little more detail (at least 10 characters).")
        return value
