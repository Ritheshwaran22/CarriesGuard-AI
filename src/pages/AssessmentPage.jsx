import React, { useState } from 'react';
import {
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  AlertCircle,
  Edit2,
  User,
  ShieldCheck,
  Stethoscope,
  Smile,
  Info,
  Loader2,
  RotateCcw,
} from 'lucide-react';
import { ProgressBar } from '../components/ui/ProgressBar';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { FormField, RadioCards } from '../components/ui/FormField';
import { DentalLogoMark } from '../components/ui/BrandLogo';

const STEPS = [
  { id: 1, title: 'Personal Information' },
  { id: 2, title: 'Dental History' },
  { id: 3, title: 'Dental Care Access' },
  { id: 4, title: 'Oral Health' },
  { id: 5, title: 'Review Your Answers' },
];

const GENDER_OPTIONS = [
  { value: '1', label: 'Male' },
  { value: '2', label: 'Female' },
];

const HOUSEHOLD_SIZE_OPTIONS = [
  { value: '1', label: '1 Person' },
  { value: '2', label: '2 People' },
  { value: '3', label: '3 People' },
  { value: '4', label: '4 People' },
  { value: '5', label: '5 People' },
  { value: '6', label: '6 People' },
  { value: '7', label: '7 or more People' },
];

const DENTAL_VISIT_RECENCY_OPTIONS = [
  { value: '1', label: '6 months or less' },
  { value: '2', label: 'More than 6 months, but not more than 1 year ago' },
  { value: '3', label: 'More than 1 year, but not more than 2 years ago' },
  { value: '4', label: 'More than 2 years, but not more than 3 years ago' },
  { value: '5', label: 'More than 3 years, but not more than 5 years ago' },
  { value: '6', label: 'More than 5 years ago' },
  { value: '7', label: 'Never have been to a dentist' },
];

const VISIT_REASON_OPTIONS = [
  { value: '1', label: 'Went in on own for check-up, examination, or cleaning' },
  { value: '2', label: 'Was called in by dentist for check-up or cleaning' },
  { value: '3', label: 'Something was wrong, bothering, or hurting' },
  { value: '4', label: 'Went in for treatment discovered at earlier check-up' },
  { value: '5', label: 'Other reason' },
];

const UNMET_CARE_OPTIONS = [
  { value: '1', label: 'Yes, was unable to obtain needed dental care' },
  { value: '2', label: 'No, was able to obtain care (or did not need care)' },
];

const ORAL_HEALTH_RATING_OPTIONS = [
  { value: '1', label: 'Excellent' },
  { value: '2', label: 'Very Good' },
  { value: '3', label: 'Good' },
  { value: '4', label: 'Fair' },
  { value: '5', label: 'Poor' },
];

export default function AssessmentPage({ onComplete, onCancel, onNavigate }) {
  const [currentStep, setCurrentStep] = useState(1);
  const [errors, setErrors] = useState({});
  const [consentChecked, setConsentChecked] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState(null);

  const [formData, setFormData] = useState({
    fullName: '',
    age: '',
    gender: '',
    householdSize: '',
    dentalVisitRecency: '',
    visitReason: '',
    unmetDentalNeed: '',
    oralHealthRating: '',
  });

  const updateField = (field, value) => {
    setFormData((prev) => {
      const next = { ...prev, [field]: value };
      // If user sets dentalVisitRecency to '7' (Never visited dentist), clear visitReason
      if (field === 'dentalVisitRecency' && value === '7') {
        next.visitReason = '';
      }
      return next;
    });

    if (errors[field]) {
      setErrors((prev) => {
        const next = { ...prev };
        delete next[field];
        return next;
      });
    }
  };

  const validateStep = (stepNumber) => {
    const errs = {};

    if (stepNumber === 1) {
      if (!formData.age || isNaN(Number(formData.age))) {
        errs.age = 'Please enter your age.';
      } else if (Number(formData.age) < 1) {
        errs.age = 'Age must be at least 1 year. Ages below 1 are not accepted.';
      }
      if (!formData.gender) {
        errs.gender = 'Please select your gender.';
      }
      if (!formData.householdSize) {
        errs.householdSize = 'Please select your household size.';
      }
    }

    if (stepNumber === 2) {
      if (!formData.dentalVisitRecency) {
        errs.dentalVisitRecency = 'Please select when you last visited a dentist.';
      }
      // If user hasn't visited a dentist (code 7), visitReason is skipped.
      if (formData.dentalVisitRecency && formData.dentalVisitRecency !== '7' && !formData.visitReason) {
        errs.visitReason = 'Please select the main reason for your last visit.';
      }
    }

    if (stepNumber === 3) {
      if (!formData.unmetDentalNeed && formData.dentalVisitRecency !== '7') {
        errs.unmetDentalNeed = 'Please indicate whether you experienced barriers to needed dental care.';
      }
    }

    if (stepNumber === 4) {
      if (!formData.oralHealthRating) {
        errs.oralHealthRating = 'Please rate the condition of your teeth and gums.';
      }
    }

    if (stepNumber === 5) {
      if (!consentChecked) {
        errs.consent = 'Please confirm the screening notice before proceeding.';
      }
    }

    setErrors(errs);
    return Object.keys(errs).length === 0;
  };

  const handleNext = () => {
    if (validateStep(currentStep)) {
      setCurrentStep((prev) => prev + 1);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  };

  const handleBack = () => {
    if (currentStep > 1) {
      setCurrentStep((prev) => prev - 1);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } else {
      onCancel();
    }
  };

  const handleSubmit = async (e) => {
    if (e) e.preventDefault();
    if (
      !validateStep(1) ||
      !validateStep(2) ||
      !validateStep(3) ||
      !validateStep(4) ||
      !validateStep(5)
    ) {
      return;
    }

    setIsSubmitting(true);
    setSubmitError(null);

    const rawAgeNum = Number(formData.age);
    // If user is aged 80 or above, submit RIDAGEYR: 80. Do not submit values above 80 as raw model inputs.
    const modelAge = rawAgeNum >= 80 ? 80 : rawAgeNum;

    // Build the exact 8-feature payload expected by our trained Logistic Regression model
    const payload = {
      RIDAGEYR: modelAge,
      RIAGENDR: Number(formData.gender),
      DMDHHSIZ: Number(formData.householdSize),
      INDFMPIR: null,
      OHQ030: Number(formData.dentalVisitRecency),
      OHQ033: formData.dentalVisitRecency === '7' ? null : (formData.visitReason ? Number(formData.visitReason) : null),
      OHQ770: formData.unmetDentalNeed ? Number(formData.unmetDentalNeed) : null,
      OHQ845: Number(formData.oralHealthRating),
      fullName: formData.fullName.trim() || 'Anonymous Participant',
    };

    try {
      const response = await fetch('http://127.0.0.1:8000/api/predict/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Accept: 'application/json',
        },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const errJson = await response.json().catch(() => ({}));
        throw new Error(errJson.message || errJson.error || `Server responded with HTTP ${response.status}`);
      }

      const predictionResult = await response.json();

      onComplete({
        ...formData,
        payload,
        prediction: predictionResult,
      });
    } catch (err) {
      console.error('Prediction Error:', err);
      setSubmitError(
        err.message || 'Unable to connect to the screening service. Please check that the backend server is running and try again.'
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  // Helper text lookups for the review step
  const getGenderLabel = (val) => GENDER_OPTIONS.find((o) => o.value === val)?.label || 'Not specified';
  const getHouseholdLabel = (val) => HOUSEHOLD_SIZE_OPTIONS.find((o) => o.value === val)?.label || 'Not specified';
  const getVisitRecencyLabel = (val) => DENTAL_VISIT_RECENCY_OPTIONS.find((o) => o.value === val)?.label || 'Not specified';
  const getVisitReasonLabel = (val) => {
    if (formData.dentalVisitRecency === '7') return 'Skipped (Never visited a dentist)';
    return VISIT_REASON_OPTIONS.find((o) => o.value === val)?.label || 'Not specified';
  };
  const getUnmetCareLabel = (val) => {
    if (!val && formData.dentalVisitRecency === '7') return 'Skipped (Never visited a dentist)';
    return UNMET_CARE_OPTIONS.find((o) => o.value === val)?.label || 'Not specified';
  };
  const getOralHealthLabel = (val) => ORAL_HEALTH_RATING_OPTIONS.find((o) => o.value === val)?.label || 'Not specified';

  return (
    <div className="flex-1 flex flex-col bg-slate-50 pb-20 min-h-screen">
      {/* Top Header */}
      <header className="bg-white border-b border-slate-200">
        <div className="w-[92%] xl:w-[90%] max-w-[1720px] mx-auto h-18 flex items-center justify-between">
          <button
            type="button"
            onClick={onCancel}
            className="flex items-center gap-3 text-left cursor-pointer group"
          >
            <div className="w-10 h-10 rounded-xl bg-sky-700 flex items-center justify-center text-white shadow-xs group-hover:bg-sky-800 transition-colors">
              <DentalLogoMark size={22} color="white" />
            </div>
            <span className="font-extrabold text-slate-900 text-lg sm:text-xl tracking-tight">CariesGuard AI</span>
            <span className="text-slate-400 text-sm hidden sm:inline">/</span>
            <span className="text-slate-600 text-sm font-semibold hidden sm:inline">
              Dental Health Assessment
            </span>
          </button>

          <Button variant="ghost" size="sm" onClick={onCancel}>
            Exit Assessment
          </Button>
        </div>
      </header>

      {/* Progress Stepper */}
      <ProgressBar
        currentStep={currentStep}
        steps={STEPS}
        onStepClick={(step) => {
          if (step < currentStep) setCurrentStep(step);
        }}
      />

      {/* Main Form Content */}
      <main className="w-[92%] xl:w-[90%] max-w-[1400px] mx-auto pt-8 sm:pt-12 w-full">
        {/* STEP 1: Personal Information */}
        {currentStep === 1 && (
          <div className="space-y-8">
            <div className="border-b border-slate-200 pb-5">
              <div className="flex items-center gap-2 text-sky-800 text-xs sm:text-sm font-bold uppercase tracking-wider mb-2">
                <User size={16} />
                <span>Step 1 of 5</span>
              </div>
              <h2 className="text-2xl sm:text-3xl lg:text-4xl font-extrabold text-slate-900 tracking-tight">
                Personal Information
              </h2>
              <p className="text-base sm:text-lg text-slate-600 mt-2">
                Please provide basic information about yourself.
              </p>
            </div>

            <Card>
              <div className="space-y-6">
                {/* Optional Patient Name */}
                <FormField
                  label="Full Name (Optional)"
                  hint="Used only for heading your personal screening report on this device."
                >
                  <input
                    type="text"
                    value={formData.fullName}
                    onChange={(e) => updateField('fullName', e.target.value)}
                    placeholder="e.g. Jane Doe (or leave blank for anonymous screening)"
                    className="w-full px-4 py-3 rounded-xl border border-slate-300 focus:outline-none focus:ring-2 focus:ring-sky-600 focus:border-sky-600 text-slate-900 placeholder:text-slate-400 bg-white"
                  />
                </FormField>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6 pt-2">
                  {/* Age */}
                  <FormField
                    label="What is your age?"
                    required
                    error={errors.age}
                    hint="For this model, ages 80 and above are represented by 80."
                  >
                    <input
                      type="number"
                      min="1"
                      max="80"
                      value={formData.age}
                      onChange={(e) => updateField('age', e.target.value)}
                      placeholder="e.g. 35 (1 to 80)"
                      className="w-full px-4 py-3 rounded-xl border border-slate-300 focus:outline-none focus:ring-2 focus:ring-sky-600 focus:border-sky-600 text-slate-900 placeholder:text-slate-400 bg-white"
                    />
                  </FormField>

                  {/* Gender */}
                  <FormField
                    label="Gender"
                    required
                    error={errors.gender}
                  >
                    <RadioCards
                      name="gender"
                      options={GENDER_OPTIONS}
                      value={formData.gender}
                      onChange={(val) => updateField('gender', val)}
                      columns={2}
                    />
                  </FormField>
                </div>

                {/* Household Size */}
                <div className="pt-2">
                  <FormField
                    label="Household Size"
                    required
                    error={errors.householdSize}
                    hint="Total number of people living in your household, including yourself."
                  >
                    <RadioCards
                      name="householdSize"
                      options={HOUSEHOLD_SIZE_OPTIONS}
                      value={formData.householdSize}
                      onChange={(val) => updateField('householdSize', val)}
                      columns={2}
                    />
                  </FormField>
                </div>
              </div>
            </Card>
          </div>
        )}

        {/* STEP 2: Dental History */}
        {currentStep === 2 && (
          <div className="space-y-8">
            <div className="border-b border-slate-200 pb-5">
              <div className="flex items-center gap-2 text-sky-800 text-xs sm:text-sm font-bold uppercase tracking-wider mb-2">
                <Stethoscope size={16} />
                <span>Step 2 of 5</span>
              </div>
              <h2 className="text-2xl sm:text-3xl lg:text-4xl font-extrabold text-slate-900 tracking-tight">
                Dental History
              </h2>
              <p className="text-base sm:text-lg text-slate-600 mt-2">
                Information about your recent dental visits and care.
              </p>
            </div>

            <Card>
              <div className="space-y-8">
                {/* Last dental visit */}
                <FormField
                  label="When did you last visit a dentist?"
                  required
                  error={errors.dentalVisitRecency}
                >
                  <RadioCards
                    name="dentalVisitRecency"
                    options={DENTAL_VISIT_RECENCY_OPTIONS}
                    value={formData.dentalVisitRecency}
                    onChange={(val) => updateField('dentalVisitRecency', val)}
                  />
                </FormField>

                {/* Reason for visit with conditional skip logic */}
                {formData.dentalVisitRecency === '7' ? (
                  <div className="bg-sky-50/70 border border-sky-200 rounded-xl p-4 flex items-start gap-3 text-sky-900">
                    <Info size={20} className="text-sky-700 shrink-0 mt-0.5" />
                    <div className="text-sm">
                      <span className="font-bold block">Question Skipped</span>
                      <p className="text-sky-800 mt-0.5 leading-relaxed">
                        Since you have never visited a dentist, the question regarding the reason for your last visit has been skipped.
                      </p>
                    </div>
                  </div>
                ) : (
                  <FormField
                    label="What was the main reason for your last dental visit?"
                    required
                    error={errors.visitReason}
                  >
                    <RadioCards
                      name="visitReason"
                      options={VISIT_REASON_OPTIONS}
                      value={formData.visitReason}
                      onChange={(val) => updateField('visitReason', val)}
                    />
                  </FormField>
                )}
              </div>
            </Card>
          </div>
        )}

        {/* STEP 3: Dental Care Access */}
        {currentStep === 3 && (
          <div className="space-y-8">
            <div className="border-b border-slate-200 pb-5">
              <div className="flex items-center gap-2 text-sky-800 text-xs sm:text-sm font-bold uppercase tracking-wider mb-2">
                <ShieldCheck size={16} />
                <span>Step 3 of 5</span>
              </div>
              <h2 className="text-2xl sm:text-3xl lg:text-4xl font-extrabold text-slate-900 tracking-tight">
                Dental Care Access
              </h2>
              <p className="text-base sm:text-lg text-slate-600 mt-2">
                Information about your ability to access dental care when needed.
              </p>
            </div>

            <Card>
              <div className="space-y-6">
                <FormField
                  label="During the past 12 months, was there a time when you needed dental care but could not get it?"
                  required={formData.dentalVisitRecency !== '7'}
                  error={errors.unmetDentalNeed}
                >
                  <RadioCards
                    name="unmetDentalNeed"
                    options={UNMET_CARE_OPTIONS}
                    value={formData.unmetDentalNeed}
                    onChange={(val) => updateField('unmetDentalNeed', val)}
                    columns={2}
                  />
                </FormField>
              </div>
            </Card>
          </div>
        )}

        {/* STEP 4: Oral Health */}
        {currentStep === 4 && (
          <div className="space-y-8">
            <div className="border-b border-slate-200 pb-5">
              <div className="flex items-center gap-2 text-sky-800 text-xs sm:text-sm font-bold uppercase tracking-wider mb-2">
                <Smile size={16} />
                <span>Step 4 of 5</span>
              </div>
              <h2 className="text-2xl sm:text-3xl lg:text-4xl font-extrabold text-slate-900 tracking-tight">
                Oral Health
              </h2>
              <p className="text-base sm:text-lg text-slate-600 mt-2">
                Your self-rated evaluation of your overall oral health.
              </p>
            </div>

            <Card>
              <div className="space-y-6">
                <FormField
                  label="How would you rate the condition of your teeth and gums?"
                  required
                  error={errors.oralHealthRating}
                >
                  <RadioCards
                    name="oralHealthRating"
                    options={ORAL_HEALTH_RATING_OPTIONS}
                    value={formData.oralHealthRating}
                    onChange={(val) => updateField('oralHealthRating', val)}
                  />
                </FormField>
              </div>
            </Card>
          </div>
        )}

        {/* STEP 5: Review Your Answers */}
        {currentStep === 5 && (
          <div className="space-y-8">
            <div className="border-b border-slate-200 pb-5">
              <div className="flex items-center gap-2 text-sky-800 text-xs sm:text-sm font-bold uppercase tracking-wider mb-2">
                <CheckCircle2 size={16} />
                <span>Step 5 of 5</span>
              </div>
              <h2 className="text-2xl sm:text-3xl lg:text-4xl font-extrabold text-slate-900 tracking-tight">
                Review Your Answers
              </h2>
              <p className="text-base sm:text-lg text-slate-600 mt-2">
                Please review your responses before submitting for screening.
              </p>
            </div>

            {/* Error Banner */}
            {submitError && (
              <div className="bg-rose-50 border-2 border-rose-300 rounded-2xl p-5 sm:p-6 flex items-start gap-4 text-rose-950">
                <AlertCircle size={24} className="text-rose-600 shrink-0 mt-0.5" />
                <div className="space-y-2 flex-1">
                  <span className="font-bold text-base sm:text-lg block text-rose-900">
                    Service Connection Error
                  </span>
                  <p className="text-rose-800 text-sm sm:text-base leading-relaxed">
                    {submitError}
                  </p>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={handleSubmit}
                    icon={RotateCcw}
                    className="mt-2 border-rose-300 text-rose-800 hover:bg-rose-100"
                  >
                    Retry Request
                  </Button>
                </div>
              </div>
            )}

            {/* Review Cards Grid */}
            <div className="space-y-6">
              {/* Section 1: Personal Information */}
              <Card
                header={
                  <>
                    <span className="text-base sm:text-lg font-bold text-slate-900">
                      Personal Information
                    </span>
                    <button
                      type="button"
                      onClick={() => setCurrentStep(1)}
                      className="text-sm text-sky-700 hover:text-sky-900 font-bold inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      <Edit2 size={14} /> Edit
                    </button>
                  </>
                }
              >
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                  <div>
                    <span className="text-slate-400 font-bold block text-xs uppercase">Full Name</span>
                    <span className="text-slate-900 font-bold mt-1 block">
                      {formData.fullName || 'Anonymous'}
                    </span>
                  </div>
                  <div>
                    <span className="text-slate-400 font-bold block text-xs uppercase">Age</span>
                    <span className="text-slate-900 font-bold mt-1 block">
                      {Number(formData.age) >= 80 ? '80 years (80+)' : `${formData.age} years`}
                    </span>
                  </div>
                  <div>
                    <span className="text-slate-400 font-bold block text-xs uppercase">Gender</span>
                    <span className="text-slate-900 font-bold mt-1 block">
                      {getGenderLabel(formData.gender)}
                    </span>
                  </div>
                  <div>
                    <span className="text-slate-400 font-bold block text-xs uppercase">Household Size</span>
                    <span className="text-slate-900 font-bold mt-1 block">
                      {getHouseholdLabel(formData.householdSize)}
                    </span>
                  </div>
                </div>
              </Card>

              {/* Section 2: Dental History */}
              <Card
                header={
                  <>
                    <span className="text-base sm:text-lg font-bold text-slate-900">
                      Dental History
                    </span>
                    <button
                      type="button"
                      onClick={() => setCurrentStep(2)}
                      className="text-sm text-sky-700 hover:text-sky-900 font-bold inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      <Edit2 size={14} /> Edit
                    </button>
                  </>
                }
              >
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="text-slate-400 font-bold block text-xs uppercase">Last Dental Visit</span>
                    <span className="text-slate-900 font-bold mt-1 block">
                      {getVisitRecencyLabel(formData.dentalVisitRecency)}
                    </span>
                  </div>
                  <div>
                    <span className="text-slate-400 font-bold block text-xs uppercase">Reason for Visit</span>
                    <span className="text-slate-900 font-bold mt-1 block">
                      {getVisitReasonLabel(formData.visitReason)}
                    </span>
                  </div>
                </div>
              </Card>

              {/* Section 3: Dental Care Access */}
              <Card
                header={
                  <>
                    <span className="text-base sm:text-lg font-bold text-slate-900">
                      Dental Care Access
                    </span>
                    <button
                      type="button"
                      onClick={() => setCurrentStep(3)}
                      className="text-sm text-sky-700 hover:text-sky-900 font-bold inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      <Edit2 size={14} /> Edit
                    </button>
                  </>
                }
              >
                <div className="text-sm">
                  <div>
                    <span className="text-slate-400 font-bold block text-xs uppercase">Care Barrier in Past 12 Months</span>
                    <span className="text-slate-900 font-bold mt-1 block">
                      {getUnmetCareLabel(formData.unmetDentalNeed)}
                    </span>
                  </div>
                </div>
              </Card>

              {/* Section 4: Oral Health */}
              <Card
                header={
                  <>
                    <span className="text-base sm:text-lg font-bold text-slate-900">
                      Oral Health
                    </span>
                    <button
                      type="button"
                      onClick={() => setCurrentStep(4)}
                      className="text-sm text-sky-700 hover:text-sky-900 font-bold inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      <Edit2 size={14} /> Edit
                    </button>
                  </>
                }
              >
                <div className="text-sm">
                  <div>
                    <span className="text-slate-400 font-bold block text-xs uppercase">Condition of Teeth and Gums</span>
                    <span className="text-slate-900 font-bold mt-1 block">
                      {getOralHealthLabel(formData.oralHealthRating)}
                    </span>
                  </div>
                </div>
              </Card>

              {/* Confirmation & Consent Card */}
              <Card>
                <div className="space-y-4">
                  <label className="flex items-start gap-3.5 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={consentChecked}
                      onChange={(e) => {
                        setConsentChecked(e.target.checked);
                        if (errors.consent) {
                          setErrors((prev) => {
                            const next = { ...prev };
                            delete next.consent;
                            return next;
                          });
                        }
                      }}
                      className="mt-1 h-5 w-5 rounded border-slate-300 text-sky-600 focus:ring-sky-600"
                    />
                    <div className="text-sm text-slate-700 leading-relaxed">
                      <span className="font-bold text-slate-900 block mb-0.5">
                        Screening Notice & Confirmation
                      </span>
                      I understand that this screening tool provides an estimated assessment based on statistical dental health data. It does not provide a dental diagnosis, does not predict future cavities, and cannot substitute for an in-person visual and tactile clinical dental examination by a licensed dentist.
                    </div>
                  </label>
                  {errors.consent && (
                    <p className="text-xs sm:text-sm font-semibold text-rose-600 flex items-center gap-1.5 pt-1">
                      <span className="w-1.5 h-1.5 rounded-full bg-rose-600 inline-block"></span>
                      {errors.consent}
                    </p>
                  )}
                </div>
              </Card>
            </div>
          </div>
        )}

        {/* Bottom Actions Bar */}
        <div className="mt-8 pt-6 border-t border-slate-200 flex items-center justify-between gap-4">
          <Button
            variant="ghost"
            size="lg"
            onClick={handleBack}
            icon={ArrowLeft}
            disabled={isSubmitting}
          >
            {currentStep === 1 ? 'Cancel' : 'Previous Step'}
          </Button>

          {currentStep < 5 ? (
            <Button
              variant="primary"
              size="lg"
              onClick={handleNext}
              iconRight={ArrowRight}
            >
              Continue to {STEPS[currentStep]?.title || 'Next Step'}
            </Button>
          ) : (
            <Button
              variant="primary"
              size="lg"
              onClick={handleSubmit}
              disabled={isSubmitting}
              iconRight={isSubmitting ? Loader2 : CheckCircle2}
              className={isSubmitting ? 'opacity-80 cursor-wait' : ''}
            >
              {isSubmitting ? 'Evaluating Assessment...' : 'Submit & View Screening Result'}
            </Button>
          )}
        </div>
      </main>
    </div>
  );
}
