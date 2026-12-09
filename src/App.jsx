import React, { useState } from 'react';
import HomePage from './pages/HomePage';
import AssessmentPage from './pages/AssessmentPage';
import ResultsPage from './pages/ResultsPage';
import AboutPage from './pages/AboutPage';
import PrivacyPage from './pages/PrivacyPage';
import TermsPage from './pages/TermsPage';
import DisclaimerPage from './pages/DisclaimerPage';
import ContactPage from './pages/ContactPage';

export const STAGES = {
  HOME: 'home',
  ASSESSMENT: 'assessment',
  RESULTS: 'results',
  ABOUT: 'about',
  PRIVACY: 'privacy',
  TERMS: 'terms',
  DISCLAIMER: 'disclaimer',
  CONTACT: 'contact',
};

function App() {
  const [stage, setStage] = useState(STAGES.HOME);
  const [assessmentData, setAssessmentData] = useState(null);

  const navigateTo = (nextStage, data = null) => {
    if (data) {
      setAssessmentData(data);
    }
    setStage(nextStage);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col text-slate-800">
      {stage === STAGES.HOME && (
        <HomePage
          onStart={() => navigateTo(STAGES.ASSESSMENT)}
          onNavigate={(s) => navigateTo(s)}
        />
      )}

      {stage === STAGES.ASSESSMENT && (
        <AssessmentPage
          onComplete={(data) => navigateTo(STAGES.RESULTS, data)}
          onCancel={() => navigateTo(STAGES.HOME)}
          onNavigate={(s) => navigateTo(s)}
        />
      )}

      {stage === STAGES.RESULTS && (
        <ResultsPage
          data={assessmentData}
          onRestart={() => navigateTo(STAGES.HOME)}
          onNewAssessment={() => navigateTo(STAGES.ASSESSMENT)}
          onNavigate={(s) => navigateTo(s)}
        />
      )}

      {stage === STAGES.ABOUT && (
        <AboutPage
          onStart={() => navigateTo(STAGES.ASSESSMENT)}
          onNavigate={(s) => navigateTo(s)}
        />
      )}

      {stage === STAGES.PRIVACY && (
        <PrivacyPage
          onStart={() => navigateTo(STAGES.ASSESSMENT)}
          onNavigate={(s) => navigateTo(s)}
        />
      )}

      {stage === STAGES.TERMS && (
        <TermsPage
          onStart={() => navigateTo(STAGES.ASSESSMENT)}
          onNavigate={(s) => navigateTo(s)}
        />
      )}

      {stage === STAGES.DISCLAIMER && (
        <DisclaimerPage
          onStart={() => navigateTo(STAGES.ASSESSMENT)}
          onNavigate={(s) => navigateTo(s)}
        />
      )}

      {stage === STAGES.CONTACT && (
        <ContactPage
          onStart={() => navigateTo(STAGES.ASSESSMENT)}
          onNavigate={(s) => navigateTo(s)}
        />
      )}
    </div>
  );
}

export default App;
