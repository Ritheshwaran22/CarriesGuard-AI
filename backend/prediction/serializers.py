"""
CariesGuard AI - Prediction Request Serializer
"""

from rest_framework import serializers


class PredictionRequestSerializer(serializers.Serializer):
    # Direct 8 NHANES Feature fields
    # In accordance with NHANES training data, RIDAGEYR is restricted strictly to 1-80.
    RIDAGEYR = serializers.FloatField(
        required=False,
        min_value=1.0,
        max_value=80.0,
        error_messages={
            'min_value': 'Age must be between 1 and 80 years.',
            'max_value': 'Age must be between 1 and 80 years. For this model, ages 80 and above are represented by 80.',
        },
        help_text="Age in years at screening (1-80, where 80 represents 80 and above)"
    )
    RIAGENDR = serializers.CharField(
        required=False,
        help_text="Gender (1=Male, 2=Female, or 'male'/'female')"
    )
    DMDHHSIZ = serializers.FloatField(
        required=False,
        min_value=1.0,
        max_value=7.0,
        help_text="Total number of people in household (1-7+)"
    )
    INDFMPIR = serializers.FloatField(
        required=False,
        min_value=0.0,
        max_value=5.0,
        allow_null=True,
        help_text="Poverty income ratio (0.0 - 5.0, null allowed)"
    )
    OHQ030 = serializers.FloatField(
        required=False,
        help_text="Time since last dental visit (1-7, 77, 99)"
    )
    OHQ033 = serializers.FloatField(
        required=False,
        allow_null=True,
        help_text="Reason for last dental visit (1-5, 7, 9, null allowed for structural skip)"
    )
    OHQ770 = serializers.CharField(
        required=False,
        allow_null=True,
        help_text="Inability to get dental care past year (1=Yes, 2=No, null allowed)"
    )
    OHQ845 = serializers.FloatField(
        required=False,
        min_value=1.0,
        max_value=9.0,
        help_text="Self-rated condition of teeth and gums (1=Excellent to 5=Poor)"
    )

    # Friendly React Frontend Fields
    age = serializers.CharField(
        required=False,
        help_text="Age string or number from frontend (e.g. '25' or 25)"
    )
    gender = serializers.CharField(
        required=False,
        help_text="Gender selection ('male', 'female', 'other')"
    )
    dentalVisitFrequency = serializers.CharField(
        required=False,
        help_text="Visit frequency ('every_6m', 'annually', 'less_annual', 'emergency', 'never')"
    )
    conditions = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list,
        help_text="List of self-reported oral conditions"
    )
    previousExtraction = serializers.CharField(required=False)
    fluorideHistory = serializers.CharField(required=False)
    brushingFrequency = serializers.CharField(required=False)
    flossingFrequency = serializers.CharField(required=False)
    mouthwashUsage = serializers.CharField(required=False)
    sugarIntake = serializers.CharField(required=False)
    waterSource = serializers.CharField(required=False)
    smokingStatus = serializers.CharField(required=False)
    fullName = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        """
        Enforce strict validation matching NHANES training data:
        - Age is required (either via RIDAGEYR or age).
        - Minimum age: 1.
        - Maximum age: 80.
        - Reject invalid values with HTTP 400 without silently clipping.
        """
        has_ridageyr = 'RIDAGEYR' in data and data['RIDAGEYR'] is not None
        has_age = 'age' in data and data['age'] is not None and str(data['age']).strip() != ''

        if not has_ridageyr and not has_age:
            raise serializers.ValidationError({
                "RIDAGEYR": "Age is required and must be between 1 and 80 years."
            })

        # Validate frontend age string if supplied
        if has_age:
            raw_age = str(data['age']).strip()
            try:
                num_age = float(raw_age)
                if num_age < 1.0 or num_age > 80.0:
                    raise serializers.ValidationError({
                        "age": "Age must be between 1 and 80 years. For this model, ages 80 and above are represented by 80."
                    })
            except ValueError:
                raise serializers.ValidationError({
                    "age": "Age must be a valid numerical value."
                })

        # Validate RIDAGEYR if supplied directly
        if has_ridageyr:
            ridageyr_val = data['RIDAGEYR']
            if ridageyr_val < 1.0 or ridageyr_val > 80.0:
                raise serializers.ValidationError({
                    "RIDAGEYR": "Age must be between 1 and 80 years. For this model, ages 80 and above are represented by 80."
                })

        # Validate gender if provided
        gender_val = data.get('gender')
        if gender_val is not None:
            s = str(gender_val).strip().lower()
            if s not in ['male', 'female', 'other', '1', '2', '1.0', '2.0', 'm', 'f']:
                raise serializers.ValidationError({
                    "gender": "Gender must be 'male', 'female', 'other', 1, or 2."
                })

        # Validate OHQ030 if provided directly
        ohq030_val = data.get('OHQ030')
        if ohq030_val is not None:
            try:
                code = int(ohq030_val)
                if code not in [1, 2, 3, 4, 5, 6, 7, 77, 99]:
                    raise serializers.ValidationError({
                        "OHQ030": "OHQ030 must be one of [1, 2, 3, 4, 5, 6, 7, 77, 99]."
                    })
            except (ValueError, TypeError):
                raise serializers.ValidationError({
                    "OHQ030": "OHQ030 must be a valid integer code."
                })

        return data
