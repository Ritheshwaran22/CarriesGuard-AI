import React from 'react';

export function Button({
  children,
  variant = 'primary',
  size = 'md',
  onClick,
  disabled = false,
  type = 'button',
  className = '',
  icon: Icon,
  iconRight: IconRight,
  ...props
}) {
  const base =
    'inline-flex items-center justify-center font-semibold rounded-xl transition-all cursor-pointer select-none focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-sky-500 disabled:opacity-50 disabled:cursor-not-allowed';

  const variants = {
    primary:
      'bg-sky-700 text-white hover:bg-sky-800 active:bg-sky-900 border border-sky-700 shadow-sm',
    secondary:
      'bg-white text-slate-700 hover:bg-slate-50 hover:text-slate-900 active:bg-slate-100 border border-slate-300 shadow-xs',
    outline:
      'bg-transparent text-sky-700 hover:bg-sky-50 border border-sky-600',
    ghost:
      'bg-transparent text-slate-600 hover:bg-slate-100 hover:text-slate-900 border-transparent',
    danger:
      'bg-rose-600 text-white hover:bg-rose-700 active:bg-rose-800 border border-rose-600 shadow-xs',
  };

  const sizes = {
    sm: 'text-[15px] sm:text-[16px] px-5 py-2.5 gap-2',
    md: 'text-[16px] sm:text-[17px] px-6 py-3 gap-2.5',
    lg: 'text-[17px] sm:text-[18px] px-8 py-4 gap-3',
  };

  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={`${base} ${variants[variant] || variants.primary} ${
        sizes[size] || sizes.md
      } ${className}`}
      {...props}
    >
      {Icon && <Icon size={size === 'lg' ? 22 : size === 'sm' ? 17 : 19} strokeWidth={2.2} />}
      <span>{children}</span>
      {IconRight && <IconRight size={size === 'lg' ? 22 : size === 'sm' ? 17 : 19} strokeWidth={2.2} />}
    </button>
  );
}
