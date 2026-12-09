import React, { useState } from 'react';
import { ArrowRight, Menu, X } from 'lucide-react';
import { Button } from '../ui/Button';
import { BrandLogo } from '../ui/BrandLogo';

export function Header({ currentStage, onNavigate, onStart }) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const handleNav = (stage) => {
    onNavigate(stage);
    setMobileMenuOpen(false);
  };

  const handleStart = () => {
    if (onStart) {
      onStart();
    } else {
      onNavigate('assessment');
    }
    setMobileMenuOpen(false);
  };

  return (
    <header className="bg-white border-b border-slate-200 sticky top-0 z-40 shadow-xs">
      <div className="w-[92%] xl:w-[90%] max-w-[1720px] mx-auto h-20 sm:h-22 flex items-center justify-between">
        {/* Brand Logo & Name: [Dental logo] CariesGuard AI */}
        <button
          type="button"
          onClick={() => handleNav('home')}
          className="group cursor-pointer text-left focus:outline-hidden"
          aria-label="CariesGuard AI Home"
        >
          <BrandLogo
            size="md"
            theme="light"
            showSubtitle={true}
            subtitleText="Dental Caries Risk Platform"
          />
        </button>

        {/* Desktop Navigation (Home, About, Start Assessment) */}
        <nav className="hidden md:flex items-center gap-7 lg:gap-9 text-[16px] sm:text-[17px] font-semibold text-slate-600">
          <button
            type="button"
            onClick={() => handleNav('home')}
            className={`transition-colors cursor-pointer py-1.5 ${currentStage === 'home'
                ? 'text-sky-800 font-bold border-b-2 border-sky-700'
                : 'hover:text-sky-700'
              }`}
          >
            Home
          </button>
          <button
            type="button"
            onClick={() => handleNav('about')}
            className={`transition-colors cursor-pointer py-1.5 ${currentStage === 'about'
                ? 'text-sky-800 font-bold border-b-2 border-sky-700'
                : 'hover:text-sky-700'
              }`}
          >
            About
          </button>
          <Button
            variant="primary"
            size="md"
            onClick={handleStart}
            iconRight={ArrowRight}
            className="text-[16px] font-semibold px-6 py-2.5 ml-2 shadow-xs"
          >
            Start Assessment
          </Button>
        </nav>

        {/* Mobile / Tablet Menu Button */}
        <div className="flex items-center gap-3 md:hidden">
          <Button
            variant="primary"
            size="sm"
            onClick={handleStart}
            className="text-[14px] font-semibold px-3.5 py-2"
          >
            Start
          </Button>
          <button
            type="button"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="p-2 rounded-lg text-slate-700 hover:text-sky-700 hover:bg-slate-100 transition-colors focus:outline-hidden"
            aria-label="Toggle Navigation Menu"
          >
            {mobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
          </button>
        </div>
      </div>

      {/* Mobile Dropdown Menu */}
      {mobileMenuOpen && (
        <div className="md:hidden border-t border-slate-200 bg-white px-6 py-4 space-y-3 shadow-lg">
          <button
            type="button"
            onClick={() => handleNav('home')}
            className={`block w-full text-left py-2 text-base font-semibold ${currentStage === 'home' ? 'text-sky-800 font-bold' : 'text-slate-700'
              }`}
          >
            Home
          </button>
          <button
            type="button"
            onClick={() => handleNav('about')}
            className={`block w-full text-left py-2 text-base font-semibold ${currentStage === 'about' ? 'text-sky-800 font-bold' : 'text-slate-700'
              }`}
          >
            About
          </button>
          <div className="pt-2">
            <Button
              variant="primary"
              size="md"
              onClick={handleStart}
              iconRight={ArrowRight}
              className="w-full text-center justify-center text-base font-semibold py-2.5"
            >
              Start Assessment
            </Button>
          </div>
        </div>
      )}
    </header>
  );
}
