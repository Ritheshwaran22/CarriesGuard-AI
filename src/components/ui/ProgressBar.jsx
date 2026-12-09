import React from 'react';
import { Check } from 'lucide-react';

export function ProgressBar({ currentStep, steps, onStepClick }) {
  return (
    <div className="w-full bg-white border-b border-slate-200 py-4 px-4 sm:px-6 sticky top-0 z-30 shadow-xs">
      <div className="w-[92%] xl:w-[90%] max-w-[1500px] mx-auto flex items-center justify-between">
        {steps.map((step, index) => {
          const stepNumber = index + 1;
          const isCurrent = stepNumber === currentStep;
          const isCompleted = stepNumber < currentStep;
          const isClickable = onStepClick && stepNumber < currentStep;

          return (
            <React.Fragment key={step.id || step.title}>
              <button
                type="button"
                onClick={() => isClickable && onStepClick(stepNumber)}
                disabled={!isClickable}
                className={`flex items-center gap-3 text-left transition-all ${
                  isClickable ? 'cursor-pointer hover:opacity-80' : 'cursor-default'
                }`}
              >
                <div
                  className={`w-8 h-8 sm:w-9 sm:h-9 rounded-full flex items-center justify-center text-sm font-bold transition-all shrink-0 ${
                    isCompleted
                      ? 'bg-sky-600 text-white shadow-xs'
                      : isCurrent
                      ? 'bg-sky-50 text-sky-700 border-2 border-sky-600 ring-4 ring-sky-100'
                      : 'bg-slate-100 text-slate-400 border border-slate-200'
                  }`}
                >
                  {isCompleted ? <Check size={16} strokeWidth={2.8} /> : stepNumber}
                </div>
                <div className="hidden sm:block">
                  <span
                    className={`block text-sm font-semibold ${
                      isCurrent
                        ? 'text-sky-800'
                        : isCompleted
                        ? 'text-slate-900'
                        : 'text-slate-400'
                    }`}
                  >
                    {step.title}
                  </span>
                  {step.subtitle && (
                    <span className="block text-xs text-slate-500 mt-0.5 leading-none">
                      {step.subtitle}
                    </span>
                  )}
                </div>
              </button>

              {index < steps.length - 1 && (
                <div className="flex-1 mx-3 sm:mx-6 h-1 bg-slate-200 rounded-full relative overflow-hidden">
                  <div
                    className="h-full bg-sky-600 rounded-full transition-all duration-300"
                    style={{
                      width: isCompleted ? '100%' : isCurrent ? '0%' : '0%',
                    }}
                  />
                </div>
              )}
            </React.Fragment>
          );
        })}
      </div>
    </div>
  );
}
