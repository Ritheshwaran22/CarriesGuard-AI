import React from 'react';
import { BrandLogo } from '../ui/BrandLogo';

export function Footer({ onNavigate }) {
  return (
    <footer className="bg-slate-900 text-slate-300 py-12 text-[14px] sm:text-[15px] mt-auto border-t border-slate-800">
      <div className="w-[92%] xl:w-[90%] max-w-[1720px] mx-auto">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 pb-8 border-b border-slate-800">
          {/* Brand info with custom dental logo */}
          <div>
            <button
              type="button"
              onClick={() => onNavigate('home')}
              className="text-left cursor-pointer group focus:outline-hidden"
              aria-label="CariesGuard AI Home"
            >
              <BrandLogo
                size="sm"
                theme="dark"
                showSubtitle={true}
                subtitleText="Dental Caries Risk Assessment Platform"
              />
            </button>
          </div>

          {/* Legal and Information Links (14–15px target size) */}
          <nav className="flex flex-wrap items-center gap-x-7 gap-y-2 text-[14px] sm:text-[15px]">
            <button
              type="button"
              onClick={() => onNavigate('about')}
              className="text-slate-300 hover:text-white transition-colors cursor-pointer font-medium"
            >
              About
            </button>
            <span className="text-slate-700 hidden sm:inline">•</span>
            <button
              type="button"
              onClick={() => onNavigate('privacy')}
              className="text-slate-300 hover:text-white transition-colors cursor-pointer font-medium"
            >
              Privacy Policy
            </button>
            <span className="text-slate-700 hidden sm:inline">•</span>
            <button
              type="button"
              onClick={() => onNavigate('terms')}
              className="text-slate-300 hover:text-white transition-colors cursor-pointer font-medium"
            >
              Terms and Conditions
            </button>
            <span className="text-slate-700 hidden sm:inline">•</span>
            <button
              type="button"
              onClick={() => onNavigate('disclaimer')}
              className="text-slate-300 hover:text-white transition-colors cursor-pointer font-medium"
            >
              Medical Disclaimer
            </button>
            <span className="text-slate-700 hidden sm:inline">•</span>
            <button
              type="button"
              onClick={() => onNavigate('contact')}
              className="text-slate-300 hover:text-white transition-colors cursor-pointer font-medium"
            >
              Contact
            </button>
          </nav>
        </div>

        {/* Copyright notice (14–15px target size) */}
        <div className="pt-6 flex flex-col sm:flex-row items-center justify-between text-[14px] text-slate-400 gap-2">
          <p>© 2026 CariesGuard AI. All rights reserved.</p>
          <p className="text-slate-400">
            Educational dental health screening tool.
          </p>
        </div>
      </div>
    </footer>
  );
}
