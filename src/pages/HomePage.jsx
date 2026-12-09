import React from 'react';
import {
  ShieldCheck,
  ArrowRight,
  Clock,
  Users,
  FileText,
  AlertCircle,
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Header } from '../components/layout/Header';
import { Footer } from '../components/layout/Footer';

export default function HomePage({ onStart, onNavigate }) {
  return (
    <div className="flex-1 flex flex-col bg-slate-50 min-h-screen">
      {/* Header */}
      <Header currentStage="home" onNavigate={onNavigate} onStart={onStart} />

      {/* Hero Section */}
      <section className="bg-white border-b border-slate-200 py-14 sm:py-20 lg:py-24">
        <div className="w-[92%] xl:w-[90%] max-w-[1720px] mx-auto">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 xl:gap-20 items-center">
            {/* Left Column: Headline and Actions */}
            <div className="lg:col-span-7 space-y-7">
              {/* Badge (14–16px target size) */}
              <div className="inline-flex items-center gap-2.5 px-4 py-2 rounded-xl bg-sky-50 border border-sky-200 text-sky-800 text-[14px] sm:text-[15px] font-semibold">
                <ShieldCheck size={18} className="text-sky-700" strokeWidth={2.4} />
                <span>Dental Health Screening</span>
              </div>

              {/* Main Hero Headline (64–72px target size) */}
              <h1 className="text-[42px] sm:text-[54px] md:text-[60px] lg:text-[66px] xl:text-[72px] font-extrabold text-slate-900 leading-[1.08] tracking-[-0.025em] max-w-3xl">
                Understand Your Dental Caries Risk.
              </h1>

              {/* Hero Description (19–21px target size) */}
              <p className="text-[18px] sm:text-[19px] lg:text-[20px] xl:text-[21px] text-slate-600 leading-[1.65] max-w-2xl font-normal">
                Complete a simple dental health assessment to understand potential risk factors and receive practical preventive guidance.
              </p>

              {/* Primary Action and Learn More Link (16–18px target size) */}
              <div className="pt-3 flex flex-wrap items-center gap-5">
                <Button
                  variant="primary"
                  size="lg"
                  onClick={onStart}
                  iconRight={ArrowRight}
                  className="shadow-sm text-[17px] sm:text-[18px] px-8 py-4"
                >
                  Start Assessment
                </Button>
                <button
                  type="button"
                  onClick={() => onNavigate('about')}
                  className="text-[17px] sm:text-[18px] font-semibold text-slate-700 hover:text-sky-800 px-7 py-4 rounded-xl border border-slate-300 hover:bg-slate-50 transition-colors inline-flex items-center gap-2 cursor-pointer"
                >
                  Learn More
                </button>
              </div>
            </div>

            {/* Right Column: Clean, Balanced Dental Healthcare Visual */}
            <div className="lg:col-span-5">
              <div className="bg-slate-50 border border-slate-200 rounded-2xl p-6 sm:p-8 lg:p-10 flex flex-col items-center justify-center text-center shadow-xs">
                {/* Healthcare Visual Card */}
                <div className="w-full bg-white rounded-2xl p-8 sm:p-10 border border-slate-200/90 shadow-xs flex flex-col items-center">
                  <div className="w-24 h-24 sm:w-28 sm:h-28 rounded-2xl bg-sky-50 border border-sky-100 flex items-center justify-center text-sky-700 mb-6 shadow-xs">
                    <svg
                      width="54"
                      height="54"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="1.9"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      className="text-sky-700"
                    >
                      {/* Clean Tooth Silhouette Outline */}
                      <path d="M12 2C8.5 2 6 4.5 6 8.5C6 11 7 13 8 15L10 22C10.5 22.5 11 22 11.5 20.5L12 17L12.5 20.5C13 22 13.5 22.5 14 22L16 15C17 13 18 11 18 8.5C18 4.5 15.5 2 12 2Z" />
                      <path d="M9 7C9.5 6.5 10.5 6 12 6C13.5 6 14.5 6.5 15 7" />
                    </svg>
                  </div>

                  <h3 className="text-[22px] sm:text-[24px] font-bold text-slate-900 mb-2">
                    Oral Health Preventive Assessment
                  </h3>
                  <p className="text-[16px] sm:text-[17px] text-slate-500 max-w-md leading-relaxed mb-8">
                    A structured questionnaire evaluating daily hygiene, diet, and clinical history to support proactive dental care.
                  </p>

                  <div className="w-full grid grid-cols-2 gap-4 text-left border-t border-slate-100 pt-6">
                    <div className="p-4 rounded-xl bg-slate-50 border border-slate-100">
                      <span className="text-[13px] sm:text-[14px] font-bold text-slate-400 uppercase tracking-wider block">
                        Focus Area
                      </span>
                      <span className="text-[15px] sm:text-[16px] font-bold text-slate-800 mt-1 block">
                        Cavity Prevention
                      </span>
                    </div>
                    <div className="p-4 rounded-xl bg-slate-50 border border-slate-100">
                      <span className="text-[13px] sm:text-[14px] font-bold text-slate-400 uppercase tracking-wider block">
                        Evaluation
                      </span>
                      <span className="text-[15px] sm:text-[16px] font-bold text-slate-800 mt-1 block">
                        Risk & Protective Factors
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Assessment Overview (Three Concise Points with 22–25px Headings and 16–18px Descriptions) */}
      <section className="py-16 sm:py-20 bg-slate-50 border-b border-slate-200">
        <div className="w-[92%] xl:w-[90%] max-w-[1720px] mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Point 1: All age groups */}
            <div className="bg-white p-8 sm:p-9 rounded-2xl border border-slate-200 shadow-xs flex items-start gap-5">
              <div className="w-14 h-14 sm:w-16 sm:h-16 rounded-2xl bg-sky-50 text-sky-700 flex items-center justify-center shrink-0 border border-sky-100 shadow-xs">
                <Users size={28} strokeWidth={2.2} />
              </div>
              <div>
                <h3 className="text-[22px] sm:text-[24px] font-bold text-slate-900 mb-2 leading-snug">
                  All Age Groups
                </h3>
                <p className="text-[16px] sm:text-[17px] text-slate-600 leading-relaxed font-normal">
                  Tailored questions covering children, adolescents, adults, and seniors with age-appropriate considerations.
                </p>
              </div>
            </div>

            {/* Point 2: Approximately 3–5 minutes */}
            <div className="bg-white p-8 sm:p-9 rounded-2xl border border-slate-200 shadow-xs flex items-start gap-5">
              <div className="w-14 h-14 sm:w-16 sm:h-16 rounded-2xl bg-sky-50 text-sky-700 flex items-center justify-center shrink-0 border border-sky-100 shadow-xs">
                <Clock size={28} strokeWidth={2.2} />
              </div>
              <div>
                <h3 className="text-[22px] sm:text-[24px] font-bold text-slate-900 mb-2 leading-snug">
                  Approximately 3–5 Minutes
                </h3>
                <p className="text-[16px] sm:text-[17px] text-slate-600 leading-relaxed font-normal">
                  A concise, guided form designed to be straightforward and fast to complete on any device.
                </p>
              </div>
            </div>

            {/* Point 3: Personalised assessment summary */}
            <div className="bg-white p-8 sm:p-9 rounded-2xl border border-slate-200 shadow-xs flex items-start gap-5">
              <div className="w-14 h-14 sm:w-16 sm:h-16 rounded-2xl bg-sky-50 text-sky-700 flex items-center justify-center shrink-0 border border-sky-100 shadow-xs">
                <FileText size={28} strokeWidth={2.2} />
              </div>
              <div>
                <h3 className="text-[22px] sm:text-[24px] font-bold text-slate-900 mb-2 leading-snug">
                  Personalised Summary
                </h3>
                <p className="text-[16px] sm:text-[17px] text-slate-600 leading-relaxed font-normal">
                  An itemised breakdown of your identified risk indicators, protective habits, and preventive recommendations.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works (Section Heading 38–44px, Card Headings 22–25px, Descriptions 16–18px) */}
      <section className="py-18 sm:py-24 bg-white border-b border-slate-200">
        <div className="w-[92%] xl:w-[90%] max-w-[1720px] mx-auto">
          {/* Section Header */}
          <div className="max-w-3xl mb-14">
            <span className="text-[14px] sm:text-[15px] font-bold text-sky-800 tracking-wider uppercase block mb-2.5">
              Process
            </span>
            <h2 className="text-[32px] sm:text-[38px] lg:text-[42px] font-extrabold text-slate-900 tracking-tight leading-[1.18]">
              How It Works
            </h2>
            <p className="text-[18px] sm:text-[20px] text-slate-600 mt-3 font-normal leading-relaxed">
              Complete your assessment in three simple steps.
            </p>
          </div>

          {/* Equal Visual Importance Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Step 1 */}
            <div className="p-8 sm:p-9 rounded-2xl bg-slate-50 border border-slate-200 flex flex-col justify-between">
              <div>
                <div className="w-12 h-12 sm:w-14 sm:h-14 rounded-2xl bg-sky-700 text-white font-bold text-[20px] sm:text-[22px] flex items-center justify-center mb-6 shadow-xs">
                  1
                </div>
                <h3 className="text-[22px] sm:text-[24px] font-bold text-slate-900 mb-3 leading-snug">
                  Enter your basic information
                </h3>
                <p className="text-[16px] sm:text-[17px] text-slate-600 leading-relaxed font-normal">
                  Provide your name, age, and gender. Your age cohort is automatically determined to calibrate relevant dental factors.
                </p>
              </div>
            </div>

            {/* Step 2 */}
            <div className="p-8 sm:p-9 rounded-2xl bg-slate-50 border border-slate-200 flex flex-col justify-between">
              <div>
                <div className="w-12 h-12 sm:w-14 sm:h-14 rounded-2xl bg-sky-700 text-white font-bold text-[20px] sm:text-[22px] flex items-center justify-center mb-6 shadow-xs">
                  2
                </div>
                <h3 className="text-[22px] sm:text-[24px] font-bold text-slate-900 mb-3 leading-snug">
                  Answer dental history & daily habits
                </h3>
                <p className="text-[16px] sm:text-[17px] text-slate-600 leading-relaxed font-normal">
                  Answer straightforward questions about your dental visits, existing conditions, tooth brushing, flossing, and sugar consumption.
                </p>
              </div>
            </div>

            {/* Step 3 */}
            <div className="p-8 sm:p-9 rounded-2xl bg-slate-50 border border-slate-200 flex flex-col justify-between">
              <div>
                <div className="w-12 h-12 sm:w-14 sm:h-14 rounded-2xl bg-sky-700 text-white font-bold text-[20px] sm:text-[22px] flex items-center justify-center mb-6 shadow-xs">
                  3
                </div>
                <h3 className="text-[22px] sm:text-[24px] font-bold text-slate-900 mb-3 leading-snug">
                  Review summary & recommendations
                </h3>
                <p className="text-[16px] sm:text-[17px] text-slate-600 leading-relaxed font-normal">
                  Receive a clear risk category summary with practical, everyday preventive guidance and a printable record.
                </p>
              </div>
            </div>
          </div>

          {/* Action Button (16–18px target size) */}
          <div className="mt-14 text-center">
            <Button
              variant="primary"
              size="lg"
              onClick={onStart}
              iconRight={ArrowRight}
              className="text-[17px] sm:text-[18px] px-9 py-4"
            >
              Start Your Assessment
            </Button>
          </div>
        </div>
      </section>

      {/* Clinical Disclaimer Section */}
      <section className="py-12 bg-slate-50 border-b border-slate-200">
        <div className="w-[92%] xl:w-[90%] max-w-[1720px] mx-auto">
          <div className="bg-amber-50/90 border border-amber-200 rounded-2xl p-7 sm:p-9 flex items-start gap-5">
            <AlertCircle className="text-amber-700 shrink-0 mt-1" size={26} />
            <div className="text-[16px] sm:text-[17px] text-amber-900 leading-relaxed space-y-2">
              <p className="font-bold text-amber-950 text-[20px] sm:text-[22px] leading-snug">
                Clinical Disclaimer & Advisory
              </p>
              <p className="font-normal">
                CariesGuard AI is an educational screening tool and does not provide a clinical diagnosis or replace professional dental examination, diagnosis, or treatment. Always consult a qualified dentist or oral healthcare professional regarding any dental condition or treatment decisions.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <Footer onNavigate={onNavigate} />
    </div>
  );
}
