import React from 'react';
import { AlertCircle, AlertTriangle, ArrowLeft, ShieldAlert, Stethoscope } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Header } from '../components/layout/Header';
import { Footer } from '../components/layout/Footer';

export default function DisclaimerPage({ onNavigate, onStart }) {
  return (
    <div className="flex-1 flex flex-col bg-slate-50 min-h-screen">
      <Header currentStage="disclaimer" onNavigate={onNavigate} onStart={onStart} />

      <main className="w-[92%] xl:w-[90%] max-w-[1400px] mx-auto py-14 sm:py-20 space-y-9">
        {/* Header */}
        <div className="border-b border-slate-200 pb-7">
          <div className="inline-flex items-center gap-2.5 px-4 py-2 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-[14px] sm:text-[15px] font-semibold mb-4">
            <AlertTriangle size={17} className="text-amber-700" />
            <span>Important Medical Notice</span>
          </div>
          <h1 className="text-[34px] sm:text-[42px] lg:text-[46px] font-extrabold text-slate-900 tracking-tight leading-[1.15]">
            Medical Disclaimer
          </h1>
          <p className="text-[16px] sm:text-[18px] text-slate-600 mt-2">
            Please read this advisory carefully before using the CariesGuard AI assessment tool.
          </p>
        </div>

        {/* Prominent Warning Callout */}
        <div className="bg-amber-50 border-2 border-amber-300 rounded-2xl p-7 sm:p-9 flex items-start gap-5">
          <AlertCircle size={28} className="text-amber-800 shrink-0 mt-0.5" />
          <div className="text-[16px] sm:text-[17px] text-amber-950 space-y-2.5 leading-relaxed">
            <h2 className="font-bold text-[20px] sm:text-[22px] text-amber-950">
              Not a Substitute for Professional Dental Care
            </h2>
            <p className="font-normal">
              CariesGuard AI is not a dental practice, healthcare provider, or diagnostic laboratory. The tools, algorithms, and assessments provided on this website are for educational and informational purposes only.
            </p>
          </div>
        </div>

        {/* Detailed Points */}
        <div className="space-y-7 text-[16px] sm:text-[17px] text-slate-700 leading-relaxed font-normal">
          <Card className="space-y-3.5">
            <h3 className="text-[20px] sm:text-[22px] font-bold text-slate-900 flex items-center gap-3">
              <Stethoscope size={22} className="text-sky-700" />
              1. Informational & Screening Scope Only
            </h3>
            <p>
              The questionnaires, risk scores, and preventive suggestions are derived from generalized clinical heuristic guidelines and user self-reported responses. They do not constitute clinical findings, diagnoses, treatment plans, or prognosis.
            </p>
          </Card>

          <Card className="space-y-3.5">
            <h3 className="text-[20px] sm:text-[22px] font-bold text-slate-900 flex items-center gap-3">
              <AlertTriangle size={22} className="text-amber-700" />
              2. Do Not Self-Diagnose or Delay Treatment
            </h3>
            <p>
              You should never use assessment outcomes from this site to self-diagnose tooth decay, determine the necessity of dental fillings, or delay seeking timely advice from a qualified dentist. Dental caries is often asymptomatic in early stages and can only be definitively identified through clinical examination and radiographic evaluation.
            </p>
          </Card>

          <Card className="space-y-3.5">
            <h3 className="text-[20px] sm:text-[22px] font-bold text-slate-900 flex items-center gap-3">
              <ShieldAlert size={22} className="text-rose-700" />
              3. Symptoms Requiring Immediate Clinical Attention
            </h3>
            <p>
              If you or a family member are experiencing any of the following symptoms, do not rely on this screening tool—contact a dental professional immediately:
            </p>
            <ul className="list-disc pl-7 space-y-2 text-slate-600">
              <li>Persistent or spontaneous toothache or facial pain</li>
              <li>Swelling of the gums, cheek, or jaw</li>
              <li>Bleeding, pus discharge, or signs of dental abscess</li>
              <li>Visible holes, cavities, or fractured restorations</li>
              <li>Trauma or injury to the teeth or mouth</li>
              <li>Severe sensitivity to hot, cold, or pressure that lingers</li>
            </ul>
          </Card>
        </div>

        <div className="pt-6">
          <Button
            variant="secondary"
            size="lg"
            onClick={() => onNavigate('home')}
            icon={ArrowLeft}
          >
            Return to Homepage
          </Button>
        </div>
      </main>

      <Footer onNavigate={onNavigate} />
    </div>
  );
}
