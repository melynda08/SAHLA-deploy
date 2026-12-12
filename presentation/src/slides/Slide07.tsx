import React from 'react';
import { SlideHeader } from '../components/SlideContainer';
import { getHighlightState, SlideProps } from '../data/slidesMeta';

interface ValidationState {
  code: string;
  label: string;
  condition: string;
  outcome: string;
  color: string;
  bgTint: string;
  borderTint: string;
  activeShadow: string;
  icon: React.ReactNode;
}

const VALIDATION_STATES: ValidationState[] = [
  {
    code: 'Result 01',
    label: 'VALID',
    condition: 'Document passes the defined checks.',
    outcome: 'QR generation allowed.',
    color: 'var(--state-valid)',
    bgTint: 'var(--state-valid-bg)',
    borderTint: 'var(--state-valid-border)',
    activeShadow: '0 14px 36px rgba(5, 11, 13, 0.45), 0 0 0 1px rgba(110, 196, 168, 0.45)',
    icon: (
      <svg width="100%" height="100%" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
        <circle cx="12" cy="12" r="9.5" opacity="0.45" />
        <path d="M8.2 12.2l2.6 2.6 5.2-5.4" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    code: 'Result 02',
    label: 'WARNING',
    condition:
      'A required identity field is missing, confidence is low, or information is inconsistent.',
    outcome: 'QR generation allowed with a human-review warning.',
    color: 'var(--state-warning)',
    bgTint: 'var(--state-warning-bg)',
    borderTint: 'var(--state-warning-border)',
    activeShadow: '0 14px 36px rgba(5, 11, 13, 0.45), 0 0 0 1px rgba(213, 183, 122, 0.48)',
    icon: (
      <svg width="100%" height="100%" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
        <path d="M12 3.8L21 19.5H3L12 3.8z" strokeLinejoin="round" opacity="0.55" />
        <path d="M12 9.8v4.3" strokeLinecap="round" />
        <circle cx="12" cy="16.7" r="0.8" fill="currentColor" stroke="none" />
      </svg>
    ),
  },
  {
    code: 'Result 03',
    label: 'BLOCKED',
    condition:
      'Document is expired, unreadable, or an entirely required document is missing.',
    outcome: 'QR generation blocked.',
    color: 'var(--state-blocked)',
    bgTint: 'var(--state-blocked-bg)',
    borderTint: 'var(--state-blocked-border)',
    activeShadow: '0 14px 36px rgba(5, 11, 13, 0.45), 0 0 0 1px rgba(201, 109, 109, 0.48)',
    icon: (
      <svg width="100%" height="100%" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
        <circle cx="12" cy="12" r="9.5" opacity="0.5" />
        <path d="M8.8 8.8l6.4 6.4M15.2 8.8l-6.4 6.4" strokeLinecap="round" />
      </svg>
    ),
  },
];

export const Slide07: React.FC<SlideProps> = ({ activeStep, onSelectStep }) => {
  const principleState = getHighlightState(activeStep, 4);
  const clarificationState = getHighlightState(activeStep, 5);

  const handleSelect = (e: React.MouseEvent, stepNum: number) => {
    if (activeStep !== stepNum) {
      e.stopPropagation();
      onSelectStep(stepNum);
    }
  };

  return (
    <section className="slide-inner" aria-label="Slide 7: Validation and Trust">
      <SlideHeader
        sectionNumber="07"
        sectionLabel="Validation and Trust"
        title="Automation without blind trust."
        subtitle="Not every document should receive the same result."
      />

      {/* Three Clearly Distinguishable Validation Outcomes */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 1fr)',
          gap: '2.2cqw',
          flex: 1,
          alignItems: 'stretch',
        }}
      >
        {VALIDATION_STATES.map((state, idx) => {
          const itemStep = idx + 1;
          const hlState = getHighlightState(activeStep, itemStep);
          const isActive = hlState === 'active';

          return (
            <div
              key={state.label}
              className="reveal"
              style={{
                ['--delay' as string]: `${300 + idx * 110}ms`,
                display: 'flex',
              }}
            >
              <article
                className="step-item"
                data-step-state={hlState}
                onClick={(e) => handleSelect(e, itemStep)}
                style={{
                  flex: 1,
                  background: isActive
                    ? 'rgba(20, 46, 50, 0.72)'
                    : 'rgba(16, 39, 43, 0.46)',
                  backdropFilter: 'blur(14px)',
                  WebkitBackdropFilter: 'blur(14px)',
                  border: `1px solid ${isActive ? state.color : state.borderTint}`,
                  borderTop: `3px solid ${state.color}`,
                  borderRadius: '0.55cqw',
                  padding: '2.8cqh 2.1cqw 2.4cqh 2.1cqw',
                  boxShadow: isActive ? state.activeShadow : 'none',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  gap: '2cqh',
                }}
              >
                {/* Header & Condition */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '1.8cqh' }}>
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                    }}
                  >
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.45cqh' }}>
                      <span
                        style={{
                          fontFamily: 'var(--font-mono)',
                          fontSize: '0.72cqw',
                          letterSpacing: '0.16em',
                          textTransform: 'uppercase',
                          color: isActive ? state.color : 'var(--text-muted)',
                          transition: 'color 340ms ease',
                        }}
                      >
                        {state.code}
                      </span>
                      <h2
                        style={{
                          fontFamily: 'var(--font-display)',
                          fontSize: '1.68cqw',
                          fontWeight: 600,
                          letterSpacing: '0.1em',
                          color: state.color,
                          lineHeight: 1.1,
                        }}
                      >
                        {state.label}
                      </h2>
                    </div>

                    <span
                      style={{
                        width: '2.5cqw',
                        height: '2.5cqw',
                        color: state.color,
                        flexShrink: 0,
                      }}
                      aria-hidden="true"
                    >
                      {state.icon}
                    </span>
                  </div>

                  <div
                    style={{
                      height: '1px',
                      background: `linear-gradient(90deg, ${state.borderTint}, transparent)`,
                    }}
                  />

                  <p
                    style={{
                      fontFamily: 'var(--font-body)',
                      fontSize: '1.02cqw',
                      fontWeight: 300,
                      lineHeight: 1.58,
                      color: isActive ? 'var(--text-primary)' : 'var(--text-secondary)',
                      transition: 'color 340ms ease',
                    }}
                  >
                    {state.condition}
                  </p>
                </div>

                {/* Outcome Pill Box */}
                <div
                  style={{
                    padding: '1.6cqh 1.35cqw',
                    borderRadius: '0.42cqw',
                    background: state.bgTint,
                    border: `1px solid ${isActive ? state.color : state.borderTint}`,
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.45cqh',
                    transition: 'border-color 340ms ease',
                  }}
                >
                  <span
                    style={{
                      fontFamily: 'var(--font-mono)',
                      fontSize: '0.68cqw',
                      letterSpacing: '0.18em',
                      textTransform: 'uppercase',
                      color: state.color,
                    }}
                  >
                    Outcome
                  </span>
                  <p
                    style={{
                      fontFamily: 'var(--font-display)',
                      fontSize: '0.98cqw',
                      fontWeight: 500,
                      lineHeight: 1.4,
                      color: 'var(--text-primary)',
                    }}
                  >
                    {state.outcome}
                  </p>
                </div>
              </article>
            </div>
          );
        })}
      </div>

      {/* Prominent Human-Oversight Governance Footer */}
      <div
        className="reveal"
        style={{
          ['--delay' as string]: '690ms',
          marginTop: '2.8cqh',
          display: 'grid',
          gridTemplateColumns: '1.55fr 1fr',
          gap: '2.2cqw',
          alignItems: 'stretch',
        }}
      >
        {/* Step 4: Our Principle — Visually Prominent */}
        <div
          className="glass-panel-strong step-item step-surface"
          data-step-state={principleState}
          onClick={(e) => handleSelect(e, 4)}
          style={{
            padding: '2.2cqh 2.3cqw',
            borderLeft: '3px solid var(--accent-highlight)',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            gap: '0.7cqh',
          }}
        >
          <span
            style={{
              fontFamily: 'var(--font-mono)',
              fontSize: '0.72cqw',
              letterSpacing: '0.2em',
              textTransform: 'uppercase',
              color: 'var(--accent-highlight)',
            }}
          >
            Our Principle
          </span>
          <p
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: '1.26cqw',
              fontWeight: 500,
              lineHeight: 1.38,
              color: 'var(--text-primary)',
            }}
          >
            AI identifies and flags. Humans review uncertain cases and retain the final decision.
          </p>
        </div>

        {/* Step 5: Important Clarification */}
        <div
          className="glass-panel-subtle step-item step-surface-warm"
          data-step-state={clarificationState}
          onClick={(e) => handleSelect(e, 5)}
          style={{
            padding: '2.2cqh 2.1cqw',
            borderLeft: '2.5px solid rgba(213, 183, 122, 0.65)',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
            gap: '0.65cqh',
          }}
        >
          <span
            style={{
              fontFamily: 'var(--font-mono)',
              fontSize: '0.7cqw',
              letterSpacing: '0.18em',
              textTransform: 'uppercase',
              color: 'var(--accent-warm)',
            }}
          >
            Important Clarification
          </span>
          <p
            style={{
              fontFamily: 'var(--font-body)',
              fontSize: '0.94cqw',
              fontWeight: 300,
              lineHeight: 1.48,
              color:
                clarificationState === 'active'
                  ? 'var(--text-primary)'
                  : 'var(--text-secondary)',
              transition: 'color 340ms ease',
            }}
          >
            A QR code is a workflow reference, not an official administrative approval.
          </p>
        </div>
      </div>
    </section>
  );
};
