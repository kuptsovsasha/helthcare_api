from rest_framework import serializers

from homecare_app.visits.models import Duty, DutyResult, Visit


class DutySerializer(serializers.ModelSerializer):
    class Meta:
        model = Duty
        fields = ["id", "name", "duration"]


class DutyResultSerializer(serializers.ModelSerializer):
    duty_id = serializers.PrimaryKeyRelatedField(
        queryset=Duty.objects.all(),
        source="duty",
        write_only=True,
    )
    duty = DutySerializer(read_only=True)

    class Meta:
        model = DutyResult
        fields = ["id", "duty_id", "duty", "status"]


class VisitListSerializer(serializers.ModelSerializer):
    caregiver_name = serializers.CharField(
        source="caregiver.get_full_name", read_only=True
    )
    patient_name = serializers.CharField(source="patient.get_full_name", read_only=True)

    class Meta:
        model = Visit
        fields = [
            "id",
            "number",
            "caregiver",
            "caregiver_name",
            "patient",
            "patient_name",
            "start_date_time",
            "end_date_time",
            "status",
        ]


class VisitDetailSerializer(serializers.ModelSerializer):
    caregiver_name = serializers.CharField(
        source="caregiver.get_full_name", read_only=True
    )
    patient_name = serializers.CharField(source="patient.get_full_name", read_only=True)
    duty_results = DutyResultSerializer(many=True, read_only=True)

    class Meta:
        model = Visit
        fields = [
            "id",
            "number",
            "caregiver",
            "caregiver_name",
            "patient",
            "patient_name",
            "start_date_time",
            "end_date_time",
            "status",
            "description",
            "duty_results",
        ]


class VisitCreateSerializer(serializers.ModelSerializer):
    duty_results = DutyResultSerializer(many=True, required=False)

    class Meta:
        model = Visit
        fields = [
            "caregiver",
            "patient",
            "start_date_time",
            "end_date_time",
            "status",
            "description",
            "duty_results",
        ]

    def validate_duty_results(self, value):
        if len(value) > Visit.MAX_DUTIES:
            raise serializers.ValidationError(
                f"A visit cannot have more than {Visit.MAX_DUTIES} duties."
            )
        return value

    def create(self, validated_data):
        duty_results_data = validated_data.pop("duty_results", [])
        visit = Visit.objects.create(**validated_data)
        for duty_result_data in duty_results_data:
            DutyResult.objects.create(visit=visit, **duty_result_data)
        return visit


class VisitUpdateSerializer(serializers.ModelSerializer):
    duty_results = DutyResultSerializer(many=True, required=False)

    class Meta:
        model = Visit
        fields = [
            "caregiver",
            "start_date_time",
            "end_date_time",
            "status",
            "description",
            "duty_results",
        ]

    def validate_duty_results(self, value):
        if len(value) > Visit.MAX_DUTIES:
            raise serializers.ValidationError(
                f"A visit cannot have more than {Visit.MAX_DUTIES} duties."
            )
        return value

    def update(self, instance, validated_data):
        duty_results_data = validated_data.pop("duty_results", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if duty_results_data is not None:
            # Delete existing duty results and create new ones
            instance.duty_results.all().delete()
            for duty_result_data in duty_results_data:
                DutyResult.objects.create(visit=instance, **duty_result_data)

        return instance


class CaregiverStatsSerializer(serializers.Serializer):
    unfinished_visits = serializers.IntegerField()
    unfinished_duties = serializers.IntegerField()
