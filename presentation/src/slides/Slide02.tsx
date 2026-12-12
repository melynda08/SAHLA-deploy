import React from 'react';
import { SlideHeader } from '../components/SlideContainer';
import { getHighlightState, SlideProps } from '../data/slidesMeta';

interface ProblemItem {
  code: string;
  label: string;
  description: string;
  icon: React.ReactNode;
}

const PROBLEMS: ProblemItem[] = [
  {
    code: '01',
    label: 'Understanding',
    description: 'Understanding which procedure applies to their situation.',
    icon: (
      <svg width="100%" height="100%" viewBox="0 0 28 28" fill="none" stroke="currentColor" strokeWidth="1.2">
        <circle cx="14" cy="14" r="10.5" opacity="0.55" />
        <path d="M14 7.5v3.2M14 17.3v3.2M7.5 14h3.2M17.3 14h3.2" strokeLinecap="round" opacity="0.45" />
        <path d="M11.2 16.8l2-5.6 3.6-0.8-2 5.6-3.6 0.8z" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    code: '02',
    label: 'Finding',
    description: 'Finding the correct list of required documents.',
    icon: (
      <svg width="100%" height="100%" viewBox="0 0 28 28" fill="none" stroke="currentColor" strokeWidth="1.2">
        <rect x="6" y="4.5" width="13.5" height="17.5" rx="1.5" opacity="0.55" />
        <path d="M9.5 10h6.5M9.5 13.5h6.5M9.5 17h4" strokeLinecap="round" opacity="0.7" />
        <circle cx="19.5" cy="19.5" r="4" fill="#0A191C" />
        <path d="M22.4 22.4l2.4 2.4" strokeLinecap="round" />
      </svg>
    ),
  },
  {
    code: '03',
    label: 'Preparing',
    description: 'Knowing whether their documents are complete and valid.',
    icon: (
      <svg width="100%" height="100%" viewBox="0 0 28 28" fill="none" stroke="currentColor" strokeWidth="1.2">
        <path d="M6.5 9.5L14 5l7.5 4.5v9L14 23l-7.5-4.5v-9z" opacity="0.55" />
        <path d="M10.5 14.2l2.3 2.3 4.8-4.8" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    code: '04',
    label: 'Correcting',
    description: 'Identifying mistakes before submitting their paperwork.',
    icon: (
      <svg width="100%" height="100%" viewBox="0 0 28 28" fill="none" stroke="currentColor" strokeWidth="1.2">
        <path d="M14 5.5L23 21.5H5L14 5.5z" strokeLinejoin="round" opacity="0.55" />
        <path d="M14 11.5v4.5" strokeLinecap="round" />
        <circle cx="14" cy="18.6" r="0.8" fill="currentColor" stroke="none" />
      </svg>
    ),
  },
];

export const Slide02: React.FC<SlideProps> = ({ activeStep, onSelectStep }) => {
  const closingState = getHighlightState(activeStep, 5);

  const handleSelect = (e: React.MouseEvent, stepNum: number) => {
    if (activeStep !== stepNum) {
      e.stopPropagation();
      onSelectStep(stepNum);
    }
  };

  return (
    <section className="slide-inner" aria-label="Slide 2: The Problem">
      <SlideHeader
        sectionNumber="02"
        sectionLabel="The Problem"
        title="A simple procedure can become a complicated journey."
      />

      {/* Lead-in label */}
      <p
        className="reveal"
        style={{
          ['--delay' as string]: '270ms',
          fontFamily: 'var(--font-body)',
          fontSize: '1.05cqw',
          fontWeight: 400,
          color: 'var(--text-secondary)',
          letterSpacing: '0.02em',
          marginBottom: '2.6cqh',
        }}
      >
        Citizens can struggle with:
      </p>

      {/* Four open hairline-separated problem pillars */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(4, 1fr)',
          gap: '0',
          borderTop: '1px solid rgba(131, 201, 189, 0.2)',
          borderBottom: '1px solid rgba(131, 201, 189, 0.12)',
          background: 'rgba(16, 39, 43, 0.22)',
          backdropFilter: 'blur(8px)',
          WebkitBackdropFilter: 'blur(8px)',
        }}
      >
        {PROBLEMS.map((item, idx) => {
          const itemStep = idx + 1;
          const state = getHighlightState(activeStep, itemStep);
          const isActive = state === 'active';

          return (
            <div
              key={item.code}
              className="reveal"
              style={{
                ['--delay' as string]: `${320 + idx * 80}ms`,
                borderLeft: idx === 0 ? 'none' : '1px solid rgba(131, 201, 189, 0.13)',
                display: 'flex',
              }}
            >
              <div
                className="step-item"
                data-step-state={state}
                onClick={(e) => handleSelect(e, itemStep)}
                style={{
                  position: 'relative',
                  width: '100%',
                  padding: '3.6cqh 2.2cqw 3.8cqh 2.2cqw',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '2cqh',
                  backgroundColor: isActive ? 'rgba(20, 48, 52, 0.68)' : 'transparent',
                  boxShadow: isActive
                    ? 'inset 0 2px 0 var(--accent-highlight), 0 12px 30px rgba(5, 11, 13, 0.35)'
                    : 'inset 0 2px 0 transparent',
                }}
              >
                {/* Top row: index + subtle geometric line marker */}
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                  }}
                >
                  <span
                    className="mono-index"
                    style={{ fontSize: '0.88cqw', opacity: isActive ? 1 : 0.85 }}
                  >
                    {item.code}
                  </span>
                  <span
                    style={{
                      width: '2.1cqw',
                      height: '2.1cqw',
                      color: 'var(--accent-highlight)',
                      opacity: isActive ? 1 : 0.82,
                    }}
                    aria-hidden="true"
                  >
                    {item.icon}
                  </span>
                </div>

                {/* Pillar title */}
                <h2
                  style={{
                    fontFamily: 'var(--font-display)',
                    fontSize: '1.42cqw',
                    fontWeight: 500,
                    letterSpacing: '-0.01em',
                    color: isActive ? 'var(--accent-highlight)' : 'var(--text-primary)',
                    marginTop: '0.4cqh',
                    transition: 'color 360ms ease',
                  }}
                >
                  {item.label}
                </h2>

                {/* Description */}
                <p
                  style={{
                    fontFamily: 'var(--font-body)',
                    fontSize: '0.98cqw',
                    fontWeight: 300,
                    lineHeight: 1.58,
                    color: isActive ? 'var(--text-primary)' : 'var(--text-secondary)',
                    transition: 'color 360ms ease',
                  }}
                >
                  {item.description}
                </p>
              </div>
            </div>
          );
        })}
      </div>

      {/* Step 5: Prominent Closing Statement */}
      <div
        className="reveal"
        style={{
          ['--delay' as string]: '680ms',
          marginTop: 'auto',
        }}
      >
        <div
          className="glass-panel step-item step-surface-warm"
          data-step-state={closingState}
          onClick={(e) => handleSelect(e, 5)}
          style={{
            padding: '2.8cqh 2.8cqw',
            borderLeft: '2.5px solid var(--accent-warm)',
            display: 'flex',
            flexDirection: 'column',
            gap: '1.1cqh',
          }}
        >
          <p
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: '1.48cqw',
              fontWeight: 500,
              letterSpacing: '0.01em',
              color: 'var(--accent-warm)',
            }}
          >
            Confusion. Repeated visits. Lost time. Unnecessary stress.
          </p>
          <p
            style={{
              fontFamily: 'var(--font-body)',
              fontSize: '1.18cqw',
              fontWeight: 400,
              lineHeight: 1.45,
              color: 'var(--text-primary)',
            }}
          >
            The problem isn&apos;t just paperwork. It&apos;s the lack of clear guidance throughout the process.
          </p>
        </div>
      </div>
    </section>
  );
};
