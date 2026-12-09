import React from 'react';
import { ShieldCheck, Lock, FileText, ArrowLeft } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Header } from '../components/layout/Header';
import { Footer } from '../components/layout/Footer';

export default function PrivacyPage({ onNavigate, onStart }) {
  return (
    <div className="flex-1 flex flex-col bg-slate-50 min-h-screen">
      <Header currentStage="privacy" onNavigate={onNavigate} onStart={onStart} />

      <main className="w-[92%] xl:w-[90%] max-w-[1400px] mx-auto py-14 sm:py-20 space-y-9">
        {/* Page Header */}
        <div className="border-b border-slate-200 pb-7">
          <div className="inline-flex items-center gap-2.5 px-4 py-2 rounded-xl bg-sky-50 border border-sky-200 text-sky-800 text-[14px] sm:text-[15px] font-semibold mb-4">
            <Lock size={17} className="text-sky-700" />
            <span>Legal Documentation</span>
          </div>
          <h1 className="text-[34px] sm:text-[42px] lg:text-[46px] font-extrabold text-slate-900 tracking-tight leading-[1.15]">
            Privacy Policy
          </h1>
          <p className="text-[15px] sm:text-[16px] text-slate-500 mt-2">
            Last updated: November 2026
          </p>
        </div>

        {/* Content */}
        <div className="space-y-7 text-[16px] sm:text-[17px] text-slate-700 leading-relaxed font-normal">
          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              1. Overview
            </h2>
            <p>
              CariesGuard AI is committed to transparency regarding how your data is handled. This Privacy Policy describes the specific information requested when you use the assessment and how that information is handled during your interaction with the platform.
            </p>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              2. What Personal Information Is Collected
            </h2>
            <p>
              When you choose to complete an assessment, the platform asks you to voluntarily provide:
            </p>
            <ul className="list-disc pl-7 space-y-2.5 text-slate-600">
              <li>
                <strong>Patient Name:</strong> Used exclusively to label your assessment summary and printable report.
              </li>
              <li>
                <strong>Age:</strong> Used to automatically determine your age cohort (child, adolescent, adult, or senior) to ensure relevant assessment criteria.
              </li>
              <li>
                <strong>Gender:</strong> Used for general demographic reference in your summary report.
              </li>
              <li>
                <strong>Dental History & Habits:</strong> Answers regarding dentist visit frequency, existing conditions, tooth brushing, flossing, mouthwash, sugar intake, water source, and smoking status.
              </li>
            </ul>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              3. Purpose of Collection
            </h2>
            <p>
              The information you provide is collected solely to calculate an educational caries risk category and compile customized preventive recommendations in your results summary. We do not use your information for marketing, commercial profiling, or advertising purposes.
            </p>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              4. How Information Is Stored and Processed
            </h2>
            <p>
              <strong>Client-Side Processing Only:</strong> In the current implementation of this web application, all form inputs and risk calculations are processed locally within your web browser (in-memory state).
            </p>
            <p>
              No external database, remote server storage, or cloud database is connected to store your assessment responses. Because processing occurs entirely on your device, your answers are not transmitted to or stored on remote servers.
            </p>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              5. Sharing of Information with Third Parties
            </h2>
            <p>
              We do not sell, rent, trade, or share your personal information or assessment responses with third parties, analytics aggregators, or advertising networks.
            </p>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              6. Data Retention, Access, and Deletion
            </h2>
            <p>
              Because your information is stored solely in volatile browser memory during your active session:
            </p>
            <ul className="list-disc pl-7 space-y-2.5 text-slate-600">
              <li>
                Your data is retained only while you keep the application tab open.
              </li>
              <li>
                Closing the browser tab, refreshing the page, or clicking "New Assessment" immediately erases your entered details and assessment state from memory.
              </li>
              <li>
                If you wish to retain a copy of your results, you must use the "Print / Save Report" feature prior to leaving the page.
              </li>
            </ul>
          </Card>

          <Card className="space-y-4">
            <h2 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
              7. Contact Regarding Privacy
            </h2>
            <p>
              If you have any questions or feedback regarding this Privacy Policy or the handling of data on CariesGuard AI, you may reach out through our <button type="button" onClick={() => onNavigate('contact')} className="text-sky-700 underline font-semibold cursor-pointer">Contact Page</button>.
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
