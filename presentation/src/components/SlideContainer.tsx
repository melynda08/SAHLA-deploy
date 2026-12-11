import React from 'react';

export interface SlideContainerProps {
  children: React.ReactNode;
}

export const SlideContainer: React.FC<SlideContainerProps> = ({ children }) => {
  return (
    <main className="stage-16x9" role="region" aria-label="SAHLA Presentation">
      {children}
    </main>
  );
};

export interface SlideHeaderProps {
  sectionNumber: string;
  sectionLabel: string;
  title: string;
  subtitle?: string;
  noMargin?: boolean;
}

export const SlideHeader: React.FC<SlideHeaderProps> = ({
  sectionNumber,
  sectionLabel,
  title,
  subtitle,
  noMargin = false,
}) => {
  return (
    <header
      className="slide-header"
      style={noMargin ? { marginBottom: 0 } : undefined}
    >
      <div
        className="slide-eyebrow reveal"
        style={{ ['--delay' as string]: '120ms' }}
      >
        <span>{sectionNumber}</span>
        <span className="slide-eyebrow-line" aria-hidden="true" />
        <span>{sectionLabel}</span>
      </div>
      <h1
        className="slide-title reveal"
        style={{ ['--delay' as string]: '200ms' }}
      >
        {title}
      </h1>
      {subtitle && (
        <p
          className="slide-subtitle reveal"
          style={{ ['--delay' as string]: '270ms' }}
        >
          {subtitle}
        </p>
      )}
    </header>
  );
};
