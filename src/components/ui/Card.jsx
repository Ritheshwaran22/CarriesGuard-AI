import React from 'react';

export function Card({ children, className = '', header, footer, ...props }) {
  return (
    <div
      className={`bg-white border border-slate-200/90 rounded-2xl shadow-xs overflow-hidden ${className}`}
      {...props}
    >
      {header && (
        <div className="px-6 py-4.5 sm:px-8 sm:py-5 border-b border-slate-100 bg-slate-50/60 flex items-center justify-between">
          {header}
        </div>
      )}
      <div className="p-6 sm:p-8">{children}</div>
      {footer && (
        <div className="px-6 py-4 sm:px-8 sm:py-4.5 border-t border-slate-100 bg-slate-50/60">
          {footer}
        </div>
      )}
    </div>
  );
}
