import React, { useMemo } from 'react';
import {
  Printer,
  RotateCcw,
  ShieldCheck,
  AlertCircle,
  Stethoscope,
  Calendar,
  User,
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Footer } from '../components/layout/Footer';
import { DentalLogoMark } from '../components/ui/BrandLogo';

export default function ResultsPage({ data, onRestart, onNewAssessment, onNavigate }) {
  const prediction = data?.prediction || {};
  const predictedClass = prediction.predicted_class ?? 0;
  const isPositive = predictedClass === 1;

  // Extract probability from actual Django backend response
  const probabilityPercentage = useMemo(() => {
    if (typeof prediction.probability_percentage === 'number') {
      return prediction.probability_percentage;
    }
    if (typeof prediction.caries_probability === 'number') {
      return Math.round(prediction.caries_probability * 1000) / 10;
    }
    return 0.0;
  }, [prediction]);

  const reportDate = useMemo(() => {
    return new Date().toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  }, []);

  const handlePrint = () => {
    window.print();
  };

  const rawName = data?.fullName?.trim();
  const hasParticipantName =
    Boolean(rawName) &&
    rawName.toLowerCase() !== 'anonymous' &&
    rawName.toLowerCase() !== 'anonymous participant';

  // Results heading: Show participant name if provided, otherwise 'Your Screening Results'
  const pageHeading = hasParticipantName
    ? `${rawName}'s Dental Assessment Results`
    : 'Your Screening Results';

  // Main classification result returned by model
  const mainResultText = isPositive
    ? 'Screening detected a pattern associated with existing untreated tooth decay.'
    : 'No strong pattern of existing untreated tooth decay was identified.';

  return (
    <div className="flex-1 flex flex-col bg-slate-50 pb-20 min-h-screen">
      {/* Top Header */}
      <header className="bg-white border-b border-slate-200 no-print">
        <div className="w-[92%] xl:w-[90%] max-w-[1400px] mx-auto h-18 flex items-center justify-between">
          <button
            type="button"
            onClick={onRestart}
            className="flex items-center gap-3 text-left cursor-pointer group"
          >
            <div className="w-10 h-10 rounded-xl bg-sky-700 flex items-center justify-center text-white shadow-xs group-hover:bg-sky-800 transition-colors">
              <DentalLogoMark size={22} color="white" />
            </div>
            <span className="font-extrabold text-slate-900 text-lg sm:text-xl tracking-tight">CariesGuard AI</span>
            <span className="text-slate-400 text-sm hidden sm:inline">/</span>
            <span className="text-slate-600 text-sm font-semibold hidden sm:inline">
              Dental Assessment Results
            </span>
          </button>

          <div className="flex items-center gap-3">
            <Button
              variant="secondary"
              size="sm"
              onClick={handlePrint}
              icon={Printer}
            >
              Print / Save
            </Button>
            <Button
              variant="primary"
              size="sm"
              onClick={onNewAssessment}
              icon={RotateCcw}
            >
              New Assessment
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="w-[92%] xl:w-[90%] max-w-[1100px] mx-auto pt-8 sm:pt-12 w-full space-y-8">
        {/* Results Page Heading & Patient Context */}
        <div className="border-b border-slate-200 pb-6 sm:pb-8">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <span className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-sky-50 border border-sky-200 text-sky-800 text-sm font-semibold mb-3">
                <Stethoscope size={16} className="text-sky-700" />
                Assessment Results
              </span>
              <h1 className="text-[28px] sm:text-[36px] lg:text-[42px] font-extrabold text-slate-900 tracking-tight leading-[1.15]">
                {pageHeading}
              </h1>
            </div>

            <div className="flex items-center gap-2 text-sm sm:text-base text-slate-500 shrink-0">
              <Calendar size={18} className="text-slate-400" />
              <span>{reportDate}</span>
            </div>
          </div>

          {/* Optional Participant Summary */}
          {data?.age && (
            <div className="flex flex-wrap items-center gap-5 text-sm sm:text-base text-slate-600 mt-4 pt-4 border-t border-slate-100">
              {hasParticipantName && (
                <div className="flex items-center gap-1.5">
                  <User size={16} className="text-slate-400" />
                  <span className="font-semibold text-slate-800">{rawName}</span>
                </div>
              )}
              <div>
                Age: <span className="font-semibold text-slate-800">{data.age} years</span>
              </div>
            </div>
          )}
        </div>

        {/* Primary Classification Result & Model Estimate Card */}
        <Card
          className={`border-2 ${
            isPositive
              ? 'border-amber-200 bg-amber-50/30'
              : 'border-emerald-200 bg-emerald-50/30'
          }`}
        >
          <div className="space-y-8 p-2 sm:p-4">
            {/* Main Result */}
            <div className="flex items-start gap-4 sm:gap-5">
              <div
                className={`w-12 h-12 sm:w-14 sm:h-14 rounded-2xl flex items-center justify-center shrink-0 mt-0.5 border ${
                  isPositive
                    ? 'bg-amber-100 text-amber-800 border-amber-300'
                    : 'bg-emerald-100 text-emerald-800 border-emerald-300'
                }`}
              >
                {isPositive ? (
                  <AlertCircle size={30} strokeWidth={2.2} />
                ) : (
                  <ShieldCheck size={30} strokeWidth={2.2} />
                )}
              </div>

              <div className="space-y-2 flex-1">
                <span className="text-xs sm:text-sm font-bold uppercase tracking-wider text-slate-500 block">
                  Screening Result
                </span>
                <h2 className="text-[23px] sm:text-[28px] lg:text-[32px] font-extrabold text-slate-900 tracking-tight leading-snug">
                  {mainResultText}
                </h2>
              </div>
            </div>

            {/* Model Estimate Box */}
            <div className="pt-6 border-t border-slate-200/80">
              <div className="bg-white rounded-2xl p-6 sm:p-8 border border-slate-200/90 shadow-xs">
                <span className="text-xs sm:text-sm font-bold uppercase tracking-wider text-slate-500 block mb-2">
                  Model Estimate
                </span>

                <div className="flex items-baseline gap-2">
                  <span className="text-[38px] sm:text-[46px] lg:text-[54px] font-black text-slate-900 tracking-tight leading-none font-mono">
                    {probabilityPercentage}%
                  </span>
                </div>
              </div>
            </div>
          </div>
        </Card>

        {/* What Should You Do Next? */}
        <Card>
          <div className="space-y-6 p-2 sm:p-4">
            <div className="flex items-center gap-3 border-b border-slate-100 pb-4">
              <div className="w-10 h-10 rounded-xl bg-sky-100 flex items-center justify-center text-sky-800 shrink-0">
                <Stethoscope size={22} />
              </div>
              <h2 className="text-[22px] sm:text-[26px] font-bold text-slate-900 tracking-tight">
                What should you do next?
              </h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-5 pt-1">
              <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/80 flex flex-col justify-start space-y-3">
                <div className="w-8 h-8 rounded-full bg-sky-700 text-white flex items-center justify-center font-bold text-sm shrink-0">
                  1
                </div>
                <h3 className="text-base sm:text-lg font-bold text-slate-900 leading-snug">
                  Professional Examination
                </h3>
                <p className="text-base text-slate-600 leading-relaxed">
                  Arrange a dental examination with a qualified dentist.
                </p>
              </div>

              <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/80 flex flex-col justify-start space-y-3">
                <div className="w-8 h-8 rounded-full bg-sky-700 text-white flex items-center justify-center font-bold text-sm shrink-0">
                  2
                </div>
                <h3 className="text-base sm:text-lg font-bold text-slate-900 leading-snug">
                  Consultation
                </h3>
                <p className="text-base text-slate-600 leading-relaxed">
                  Discuss any tooth pain, sensitivity, or concerns with your dentist.
                </p>
              </div>

              <div className="p-5 rounded-2xl bg-slate-50 border border-slate-200/80 flex flex-col justify-start space-y-3">
                <div className="w-8 h-8 rounded-full bg-sky-700 text-white flex items-center justify-center font-bold text-sm shrink-0">
                  3
                </div>
                <h3 className="text-base sm:text-lg font-bold text-slate-900 leading-snug">
                  Daily Oral Hygiene
                </h3>
                <p className="text-base text-slate-600 leading-relaxed">
                  Brush twice daily with fluoride toothpaste and clean between your teeth daily.
                </p>
              </div>
            </div>
          </div>
        </Card>

        {/* Medical Disclaimer */}
        <div className="bg-slate-100/90 border border-slate-200 rounded-2xl p-5 sm:p-6 text-slate-700">
          <div className="flex items-start gap-3.5">
            <AlertCircle size={20} className="text-slate-500 shrink-0 mt-0.5" />
            <div className="space-y-1">
              <span className="font-bold text-slate-900 text-xs sm:text-sm uppercase tracking-wider block">
                Medical Disclaimer
              </span>
              <p className="text-sm sm:text-base text-slate-600 leading-relaxed">
                This result is for informational purposes only. It cannot confirm or rule out tooth decay. Please consult a qualified dentist for a proper examination.
              </p>
            </div>
          </div>
        </div>

        {/* Bottom Actions Bar */}
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4 pt-4 no-print">
          <Button variant="ghost" size="lg" onClick={onRestart}>
            Return to Home
          </Button>

          <div className="flex items-center gap-3 w-full sm:w-auto">
            <Button
              variant="secondary"
              size="lg"
              onClick={handlePrint}
              icon={Printer}
              className="flex-1 sm:flex-initial"
            >
              Print / Save
            </Button>
            <Button
              variant="primary"
              size="lg"
              onClick={onNewAssessment}
              icon={RotateCcw}
              className="flex-1 sm:flex-initial"
            >
              Start New Assessment
            </Button>
          </div>
        </div>
      </main>

      <Footer onNavigate={onNavigate} />
    </div>
  );
}
