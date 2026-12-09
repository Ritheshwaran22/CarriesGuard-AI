import React, { useState } from 'react';
import { Mail, ArrowLeft, Send, CheckCircle2, AlertCircle } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card } from '../components/ui/Card';
import { FormField } from '../components/ui/FormField';
import { Header } from '../components/layout/Header';
import { Footer } from '../components/layout/Footer';

export default function ContactPage({ onNavigate, onStart }) {
  const [submitted, setSubmitted] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    subject: '',
    message: '',
  });
  const [error, setError] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!formData.name.trim() || !formData.email.trim() || !formData.message.trim()) {
      setError('Please fill in your name, email address, and message.');
      return;
    }
    setError('');
    setSubmitted(true);
  };

  return (
    <div className="flex-1 flex flex-col bg-slate-50 min-h-screen">
      <Header currentStage="contact" onNavigate={onNavigate} onStart={onStart} />

      <main className="w-[92%] xl:w-[90%] max-w-[1400px] mx-auto py-14 sm:py-20 space-y-9">
        {/* Header */}
        <div className="border-b border-slate-200 pb-7">
          <div className="inline-flex items-center gap-2.5 px-4 py-2 rounded-xl bg-sky-50 border border-sky-200 text-sky-800 text-[14px] sm:text-[15px] font-semibold mb-4">
            <Mail size={17} className="text-sky-700" />
            <span>Communication</span>
          </div>
          <h1 className="text-[34px] sm:text-[42px] lg:text-[46px] font-extrabold text-slate-900 tracking-tight leading-[1.15]">
            Contact
          </h1>
          <p className="text-[16px] sm:text-[18px] text-slate-600 mt-2">
            Inquiries regarding the CariesGuard AI educational dental risk platform.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-start">
          {/* Contact Form */}
          <div className="lg:col-span-8">
            <Card>
              {submitted ? (
                <div className="py-10 text-center space-y-4">
                  <div className="w-14 h-14 rounded-full bg-emerald-100 text-emerald-700 flex items-center justify-center mx-auto">
                    <CheckCircle2 size={30} />
                  </div>
                  <h3 className="text-[22px] sm:text-[24px] font-bold text-slate-900">
                    Message Sent
                  </h3>
                  <p className="text-[16px] text-slate-600 max-w-md mx-auto leading-relaxed">
                    Thank you for reaching out. Inquiries regarding the educational platform and its screening heuristics are reviewed by the project maintainers.
                  </p>
                  <div className="pt-4">
                    <Button
                      variant="secondary"
                      size="md"
                      onClick={() => {
                        setSubmitted(false);
                        setFormData({ name: '', email: '', subject: '', message: '' });
                      }}
                    >
                      Send Another Message
                    </Button>
                  </div>
                </div>
              ) : (
                <form onSubmit={handleSubmit} className="space-y-6">
                  <div>
                    <h2 className="text-[20px] sm:text-[23px] font-bold text-slate-900 mb-1.5">
                      Send an Inquiry
                    </h2>
                    <p className="text-[15px] text-slate-500">
                      For feedback, questions regarding the assessment criteria, or general platform inquiries.
                    </p>
                  </div>

                  {error && (
                    <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-[15px] font-semibold text-rose-700 flex items-center gap-2.5">
                      <AlertCircle size={18} />
                      <span>{error}</span>
                    </div>
                  )}

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
                    <FormField label="Your Name" required>
                      <input
                        type="text"
                        value={formData.name}
                        onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                        placeholder="e.g., Alex Miller"
                        className="form-input text-[16px]"
                      />
                    </FormField>

                    <FormField label="Email Address" required>
                      <input
                        type="email"
                        value={formData.email}
                        onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                        placeholder="e.g., alex@example.com"
                        className="form-input text-[16px]"
                      />
                    </FormField>
                  </div>

                  <FormField label="Subject">
                    <input
                      type="text"
                      value={formData.subject}
                      onChange={(e) => setFormData({ ...formData, subject: e.target.value })}
                      placeholder="e.g., Question about screening criteria"
                      className="form-input text-[16px]"
                    />
                  </FormField>

                  <FormField label="Message" required>
                    <textarea
                      rows={5}
                      value={formData.message}
                      onChange={(e) => setFormData({ ...formData, message: e.target.value })}
                      placeholder="Please enter your message or feedback..."
                      className="form-input text-[16px] resize-y"
                    />
                  </FormField>

                  <div className="pt-2">
                    <Button
                      type="submit"
                      variant="primary"
                      size="lg"
                      iconRight={Send}
                      className="text-[17px] font-semibold px-8 py-3.5"
                    >
                      Submit Inquiry
                    </Button>
                  </div>
                </form>
              )}
            </Card>
          </div>

          {/* Sidebar Note */}
          <div className="lg:col-span-4 space-y-6">
            <div className="bg-white border border-slate-200 rounded-2xl p-7 sm:p-8 space-y-4 shadow-xs">
              <h3 className="text-[18px] sm:text-[20px] font-bold text-slate-900">
                Notice for Patients
              </h3>
              <p className="text-[15px] text-slate-600 leading-relaxed font-normal">
                Please note that CariesGuard AI cannot provide personalized clinical diagnoses, review dental radiographs, or respond to individual dental medical emergencies.
              </p>
              <p className="text-[15px] text-slate-600 leading-relaxed font-normal">
                For dental pain, bleeding, or active oral health problems, please contact a licensed dental practitioner or local dental hospital directly.
              </p>
            </div>
          </div>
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
