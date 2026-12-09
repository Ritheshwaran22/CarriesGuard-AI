import React from 'react';
import { ShieldCheck, ArrowRight, Info, CheckCircle2 } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { Header } from '../components/layout/Header';
import { Footer } from '../components/layout/Footer';

export default function AboutPage({ onStart, onNavigate }) {
  return (
    <div className="flex-1 flex flex-col bg-slate-50 min-h-screen">
      <Header currentStage="about" onNavigate={onNavigate} onStart={onStart} />

      <main className="w-[92%] xl:w-[90%] max-w-[1500px] mx-auto py-14 sm:py-20 space-y-10">
        {/* Page Header */}
        <div className="border-b border-slate-200 pb-8">
          <div className="inline-flex items-center gap-2.5 px-4 py-2 rounded-xl bg-sky-50 border border-sky-200 text-sky-800 text-[14px] sm:text-[15px] font-semibold mb-4">
            <Info size={17} className="text-sky-700" />
            <span>Platform Overview</span>
          </div>
          <h1 className="text-[34px] sm:text-[42px] lg:text-[48px] font-extrabold text-slate-900 tracking-tight leading-[1.15]">
            About CariesGuard AI
          </h1>
          <p className="text-[18px] sm:text-[20px] text-slate-600 mt-3 max-w-3xl leading-relaxed">
            An educational dental caries screening platform designed to help individuals and families understand common oral health risk factors.
          </p>
        </div>

        {/* Content Section */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-start">
          <div className="lg:col-span-8 space-y-8">
            <Card>
              <h2 className="text-[22px] sm:text-[25px] font-bold text-slate-900 mb-4">
                Our Purpose
              </h2>
              <div className="space-y-4 text-[16px] sm:text-[17px] text-slate-700 leading-relaxed font-normal">
                <p>
                  Dental caries (tooth decay) is one of the most common preventable health conditions worldwide. Many people only visit a dental clinic once they experience pain or visible damage, by which time treatment can be complex and costly.
                </p>
                <p>
                  CariesGuard AI was developed as a clean, straightforward educational tool. By asking users structured questions about daily habits, dietary sugar intake, fluoride use, and dental history, the platform highlights areas that may increase susceptibility to tooth decay.
                </p>
                <p>
                  The goal is simple: to promote oral health awareness and encourage regular dental visits before small concerns become painful dental emergencies.
                </p>
              </div>
            </Card>

            <Card>
              <h2 className="text-[22px] sm:text-[25px] font-bold text-slate-900 mb-4">
                Key Principles
              </h2>
              <ul className="space-y-4 text-[16px] sm:text-[17px] text-slate-700">
                <li className="flex items-start gap-3.5">
                  <CheckCircle2 size={22} className="text-sky-700 shrink-0 mt-0.5" />
                  <span>
                    <strong>Educational Orientation:</strong> Designed to inform and guide, not to issue formal clinical diagnoses or medical prescriptions.
                  </span>
                </li>
                <li className="flex items-start gap-3.5">
                  <CheckCircle2 size={22} className="text-sky-700 shrink-0 mt-0.5" />
                  <span>
                    <strong>All Age Coverage:</strong> Questions account for developmental dentition differences across children, teenagers, adults, and seniors.
                  </span>
                </li>
                <li className="flex items-start gap-3.5">
                  <CheckCircle2 size={22} className="text-sky-700 shrink-0 mt-0.5" />
                  <span>
                    <strong>Transparent Privacy:</strong> Assessment data is evaluated in your browser during your active session without unnecessary background tracking.
                  </span>
                </li>
                <li className="flex items-start gap-3.5">
                  <CheckCircle2 size={22} className="text-sky-700 shrink-0 mt-0.5" />
                  <span>
                    <strong>Encouraging Professional Care:</strong> We continuously advocate for regular in-person dental checkups and professional cleanings.
                  </span>
                </li>
              </ul>
            </Card>
          </div>

          {/* Sidebar Card */}
          <div className="lg:col-span-4 space-y-6">
            <div className="bg-sky-50 border border-sky-200 rounded-2xl p-7 sm:p-8 space-y-5">
              <div className="w-12 h-12 rounded-2xl bg-sky-700 text-white flex items-center justify-center font-bold">
                <ShieldCheck size={24} />
              </div>
              <h3 className="text-[20px] sm:text-[22px] font-bold text-slate-900">
                Ready to assess your risk?
              </h3>
              <p className="text-[15px] sm:text-[16px] text-slate-600 leading-relaxed">
                The assessment takes approximately 3 to 5 minutes to complete and provides a personalized summary of your responses.
              </p>
              <Button
                variant="primary"
                size="md"
                onClick={onStart}
                iconRight={ArrowRight}
                className="w-full text-[16px] font-semibold py-3.5"
              >
                Start Assessment
              </Button>
            </div>

            <div className="bg-white border border-slate-200 rounded-2xl p-6 sm:p-7 text-[15px] text-slate-600 space-y-2">
              <span className="font-bold text-slate-900 block text-[17px]">
                Need Medical Advice?
              </span>
              <p className="leading-relaxed">
                If you have an urgent dental condition such as severe pain, swelling, or bleeding, please contact a registered dental clinic or hospital emergency room immediately.
              </p>
            </div>
          </div>
        </div>
      </main>

      <Footer onNavigate={onNavigate} />
    </div>
  );
}
