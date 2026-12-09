import React from 'react';

/**
 * Reusable Dental Tooth & Protective Guard Logo SVG Symbol
 * A crisp, professional dental healthcare mark:
 * - Anatomically balanced tooth silhouette (crown cusps, smooth flanks, dual roots)
 * - Subtle integrated protective enamel shield / guard crest
 * - Works on both light and dark backgrounds
 */
export function DentalLogoMark({ size = 26, className = '', color = 'currentColor' }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 28 28"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={`shrink-0 ${className}`}
      aria-hidden="true"
    >
      {/* Refined Dental Tooth Contour */}
      <path
        d="M14 3.5C11.2 3.5 8.7 5.1 7.2 7.6C5.8 9.8 5.5 12.8 6 16C6.6 20 8.4 23.8 9.5 25.8C10.2 27.2 11.6 27.2 12.3 25.8C13.3 23.8 13.9 21.2 14 19.8C14.1 21.2 14.7 23.8 15.7 25.8C16.4 27.2 17.8 27.2 18.5 25.8C19.6 23.8 21.4 20 22 16C22.5 12.8 22.2 9.8 20.8 7.6C19.3 5.1 16.8 3.5 14 3.5Z"
        fill={color}
      />
      {/* Subtle Protective Enamel Shield (Negative space / guard highlight) */}
      <path
        d="M14 6.8C12 6.8 10.4 8 9.9 9.8C9.5 11.5 9.9 13.4 11.1 15C12.3 16.5 14 18 14 18C14 18 15.7 16.5 16.9 15C18.1 13.4 18.5 11.5 18.1 9.8C17.6 8 16 6.8 14 6.8Z"
        fill="white"
        opacity="0.95"
      />
      {/* Protective Guard Defense Crest / Check Line */}
      <path
        d="M14 9V14.5M11.8 11.5L14 13.5L16.2 11.5"
        stroke="#0284c7"
        strokeWidth="1.3"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

/**
 * BrandLogo Component
 * Renders the dental logo mark alongside the unified "CariesGuard AI" brand text.
 * No separate boxed "AI" badge — "AI" is part of the brand name with identical styling.
 */
export function BrandLogo({
  size = 'md',
  theme = 'light',
  showSubtitle = true,
  subtitleText = 'Dental Caries Risk Platform',
  className = '',
}) {
  // Dimensions and scale classes
  const isLg = size === 'lg';
  const isSm = size === 'sm';

  const containerSizes = isLg
    ? 'w-13 h-13 rounded-2xl'
    : isSm
    ? 'w-9 h-9 rounded-lg'
    : 'w-11 h-11 sm:w-12 sm:h-12 rounded-xl';

  const iconSize = isLg ? 28 : isSm ? 20 : 25;

  const titleSizes = isLg
    ? 'text-[24px] sm:text-[26px]'
    : isSm
    ? 'text-base sm:text-lg'
    : 'text-[22px] sm:text-[24px]';

  const isDark = theme === 'dark';

  return (
    <div className={`flex items-center gap-3.5 select-none ${className}`}>
      {/* Dental Logo Container */}
      <div
        className={`${containerSizes} flex items-center justify-center shrink-0 transition-colors ${
          isDark
            ? 'bg-sky-600 text-white shadow-xs'
            : 'bg-sky-700 text-white shadow-xs group-hover:bg-sky-800'
        }`}
      >
        <DentalLogoMark size={iconSize} color="white" />
      </div>

      {/* Brand Name & Subtitle */}
      <div className="flex flex-col justify-center">
        {/* Unified "CariesGuard AI" — single typographic style, no badge */}
        <span
          className={`font-extrabold tracking-tight leading-none ${titleSizes} ${
            isDark ? 'text-white' : 'text-slate-900'
          }`}
        >
          CariesGuard AI
        </span>

        {showSubtitle && (
          <span
            className={`text-[13px] sm:text-[14px] font-medium leading-none block mt-1.5 ${
              isDark ? 'text-slate-400' : 'text-slate-500'
            }`}
          >
            {subtitleText}
          </span>
        )}
      </div>
    </div>
  );
}

