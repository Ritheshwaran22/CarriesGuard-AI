import React from 'react';
import { Check } from 'lucide-react';

export function FormField({ label, required, hint, error, children, className = '' }) {
  return (
    <div className={`space-y-2 ${className}`}>
      {label && (
        <label className="block text-sm sm:text-base font-semibold text-slate-800">
          {label}
          {required && <span className="text-rose-500 ml-1.5 font-bold">*</span>}
        </label>
      )}
      {children}
      {hint && !error && (
        <p className="text-xs sm:text-sm text-slate-500 leading-relaxed">{hint}</p>
      )}
      {error && (
        <p className="text-xs sm:text-sm font-semibold text-rose-600 flex items-center gap-1.5 pt-0.5">
          <span className="w-1.5 h-1.5 rounded-full bg-rose-600 inline-block"></span>
          {error}
        </p>
      )}
    </div>
  );
}

export function RadioCards({ name, options, value, onChange, columns = 1 }) {
  const colClass =
    columns === 3
      ? 'grid grid-cols-1 md:grid-cols-3 gap-3.5'
      : columns === 2
      ? 'grid grid-cols-1 sm:grid-cols-2 gap-3.5'
      : 'space-y-2.5';

  return (
    <div className={colClass}>
      {options.map((opt) => {
        const isSelected = value === opt.value;
        return (
          <label
            key={opt.value}
            className={`flex items-start gap-3.5 p-4 rounded-xl border text-left cursor-pointer transition-all ${
              isSelected
                ? 'bg-sky-50/80 border-sky-600 ring-2 ring-sky-600/20 shadow-xs'
                : 'bg-white border-slate-200 hover:border-slate-300 hover:bg-slate-50/70'
            }`}
          >
            <input
              type="radio"
              name={name}
              value={opt.value}
              checked={isSelected}
              onChange={() => onChange(opt.value)}
              className="sr-only"
            />
            <div
              className={`w-5 h-5 rounded-full border-2 flex items-center justify-center shrink-0 mt-0.5 transition-colors ${
                isSelected
                  ? 'border-sky-600 bg-sky-600 text-white'
                  : 'border-slate-300 bg-white'
              }`}
            >
              {isSelected && <div className="w-2 h-2 rounded-full bg-white" />}
            </div>
            <div className="flex-1 min-w-0">
              <span
                className={`block text-sm sm:text-base leading-snug font-semibold ${
                  isSelected ? 'text-sky-950' : 'text-slate-800'
                }`}
              >
                {opt.label}
              </span>
              {opt.desc && (
                <span className="block text-xs sm:text-sm text-slate-500 mt-1 leading-normal">
                  {opt.desc}
                </span>
              )}
            </div>
          </label>
        );
      })}
    </div>
  );
}

export function CheckboxGroup({ options, values = [], onChange, columns = 2 }) {
  const toggle = (val) => {
    if (val === 'none') {
      onChange(values.includes('none') ? [] : ['none']);
      return;
    }
    const filtered = values.filter((v) => v !== 'none');
    if (filtered.includes(val)) {
      onChange(filtered.filter((v) => v !== val));
    } else {
      onChange([...filtered, val]);
    }
  };

  const colClass =
    columns === 2
      ? 'grid grid-cols-1 sm:grid-cols-2 gap-3.5'
      : 'space-y-2.5';

  return (
    <div className={colClass}>
      {options.map((opt) => {
        const isChecked = values.includes(opt.value);
        return (
          <label
            key={opt.value}
            className={`flex items-start gap-3.5 p-4 rounded-xl border text-left cursor-pointer transition-all ${
              isChecked
                ? 'bg-sky-50/80 border-sky-600 ring-2 ring-sky-600/20 shadow-xs'
                : 'bg-white border-slate-200 hover:border-slate-300 hover:bg-slate-50/70'
            }`}
          >
            <input
              type="checkbox"
              value={opt.value}
              checked={isChecked}
              onChange={() => toggle(opt.value)}
              className="sr-only"
            />
            <div
              className={`w-5 h-5 rounded-md border-2 flex items-center justify-center shrink-0 mt-0.5 transition-colors ${
                isChecked
                  ? 'border-sky-600 bg-sky-600 text-white'
                  : 'border-slate-300 bg-white'
              }`}
            >
              {isChecked && <Check size={14} strokeWidth={3} />}
            </div>
            <div className="flex-1 min-w-0">
              <span
                className={`block text-sm sm:text-base leading-snug font-semibold ${
                  isChecked ? 'text-sky-950' : 'text-slate-800'
                }`}
              >
                {opt.label}
              </span>
              {opt.desc && (
                <span className="block text-xs sm:text-sm text-slate-500 mt-1 leading-normal">
                  {opt.desc}
                </span>
              )}
            </div>
          </label>
        );
      })}
    </div>
  );
}
