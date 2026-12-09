import React from 'react';
import { FileText, ArrowLeft } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Header } from '../components/layout/Header';
import { Footer } from '../components/layout/Footer';

export default function TermsPage({ onNavigate, onStart }) {
  return (
    <div className="flex-1 flex flex-col bg-slate-50 min-h-screen">
      <Header currentStage="terms" onNavigate={onNavigate} onStart={onStart} />

      <main className="w-[92%] xl:w-[90%] max-w-[1400px] mx-auto py-14 sm:py-20 space-y-9">
        {/* Header */}
        <div className="border-b border-slate-200 pb-7">
          <div className="inline-flex items-center gap-2.5 px-4 py-2 rounded-xl bg-sky-50 border border-sky-200 text-sky-800 text-[14px] sm:text-[15px] font-semibold mb-4">
            <FileText size={17} className="text-sky-700" />
            <span>Legal Documentation</span>
          </div>
          <h1 className="text-[34px] sm:text-[42px] lg:text-[46px] font-extrabold text-slate-900 tracking-tight leading-[1.15]">
            Terms and Conditions
          </h1>
          <p className="text-[15px] sm:text-[16px] text-slate-500 mt-2">
            Last updated: November 2026
          </p>
        </div>

        {/* Terms Content */}
        <div className="space-y-7 text-[16px] sm:text-[17px] text-slate-700 leading-relaxed font-normal">
          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              1. Acceptance of Terms
            </h2>
            <p>
              By accessing or using the CariesGuard AI website and assessment tools, you acknowledge that you have read, understood, and agree to be bound by these Terms and Conditions. If you do not agree with any part of these terms, you must not use the platform.
            </p>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              2. Purpose and Permitted Use
            </h2>
            <p>
              CariesGuard AI is provided exclusively for personal educational and general oral health screening orientation. You may use this platform to gain general insights regarding common dental caries risk factors and preventive self-care principles.
            </p>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              3. Educational & Screening-Only Limitations
            </h2>
            <p>
              The platform does not provide medical or dental advice, diagnosis, or treatment. The outputs and reports generated are purely heuristic estimates based on your unverified self-reported answers.
            </p>
            <p>
              No doctor-patient, dentist-patient, or healthcare provider relationship is created by your use of this platform.
            </p>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              4. No Guarantee of Diagnostic Accuracy
            </h2>
            <p>
              CariesGuard AI does not warrant or guarantee that the risk category, scores, or suggestions are complete, error-free, or clinically definitive. Dental caries is a complex biological condition requiring direct tactile probing, visual inspection, and diagnostic radiographic imaging by a licensed dentist.
            </p>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              5. Requirement to Consult Dental Professionals
            </h2>
            <p>
              You must never rely on assessment outputs from CariesGuard AI to diagnose dental diseases, evaluate symptoms, or delay seeking professional medical or dental attention. If you experience tooth pain, swelling, bleeding gums, trauma, or visible tooth breakdown, contact a licensed dental practitioner immediately.
            </p>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              6. User Responsibilities & Acceptable Use
            </h2>
            <p>
              You agree to provide accurate responses to the best of your knowledge when completing an assessment. You agree not to use the platform for unlawful purposes, not to attempt to reverse engineer or disrupt the website, and not to represent the platform's outputs as official medical documentation.
            </p>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              7. Limitation of Liability
            </h2>
            <p>
              To the fullest extent permitted by applicable law, CariesGuard AI, its contributors, and developers shall not be liable for any direct, indirect, incidental, consequential, or punitive damages arising out of your access to or inability to use this platform, or your reliance on any assessment outcomes.
            </p>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              8. Changes to Terms
            </h2>
            <p>
              We reserve the right to revise or update these Terms and Conditions at any time. Continued use of the platform following any modifications constitutes your acceptance of the updated terms.
            </p>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              9. Contact Information
            </h2>
            <p>
              For inquiries regarding these Terms and Conditions, please visit our <button type="button" onClick={() => onNavigate('contact')} className="text-sky-700 underline font-semibold cursor-pointer">Contact Page</button>.
            </p>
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
