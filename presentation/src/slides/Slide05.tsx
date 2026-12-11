import React from 'react';
import { SlideHeader } from '../components/SlideContainer';
import { getHighlightState, SlideProps } from '../data/slidesMeta';

interface DemoStep {
  code: string;
  label: string;
  description: string;
}

const DEMO_STEPS: DemoStep[] = [
  {
    code: '01',
    label: 'ASK',
    description: 'They explain their request using Darija.',
  },
  {
    code: '02',
    label: 'IDENTIFY',
    description: 'SAHLA guides them toward the relevant procedure.',
  },
  {
    code: '03',
    label: 'UPLOAD',
    description: 'They upload the required documents.',
  },
  {
    code: '04',
    label: 'EXTRACT',
    description: 'The system extracts relevant information.',
  },
  {
    code: '05',
    label: 'VALIDATE',
    description:
      'The system checks the available information against defined validation rules.',
  },
  {
    code: '06',
    label: 'RESULT',
    description:
      'The citizen receives a result explaining what is valid and what needs attention.',
  },
];

export const Slide05: React.FC<SlideProps> = ({ activeStep, onSelectStep }) => {
  const activeStepObj = activeStep > 0 ? DEMO_STEPS[activeStep - 1] : null;

  const handleSelect = (e: React.MouseEvent, stepNum: number) => {
    if (activeStep !== stepNum) {
      e.stopPropagation();
      onSelectStep(stepNum);
    }
  };

  return (
    <section
      className="slide-inner"
      aria-label="Slide 5: Product Demonstration"
      style={{ paddingBottom: '5.8cqh' }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'flex-end',
          justifyContent: 'space-between',
          marginBottom: '2.8cqh',
        }}
      >
        <SlideHeader
          sectionNumber="05"
          sectionLabel="Product Demonstration"
          title="See SAHLA in action."
          subtitle="A practical example."
          noMargin
        />

        {/* Closing workflow signature positioned cleanly */}
        <div
          className="reveal"
          style={{
            ['--delay' as string]: '300ms',
            fontFamily: 'var(--font-mono)',
            fontSize: '0.84cqw',
            letterSpacing: '0.1em',
            color: 'var(--accent-highlight)',
            padding: '0.8cqh 1.3cqw',
            borderRadius: '0.4cqw',
            background: 'rgba(16, 39, 43, 0.5)',
            border: '1px solid rgba(131, 201, 189, 0.2)',
            whiteSpace: 'nowrap',
          }}
        >
          Ask → Prepare → Upload → Validate
        </div>
      </div>

      {/* Main Split: Left Scenario Walkthrough (35%) + Right Central Demo Viewport (65%) */}
      <div
        style={{
          flex: 1,
          display: 'grid',
          gridTemplateColumns: '34cqw 1fr',
          gap: '2.6cqw',
          minHeight: 0,
        }}
      >
        {/* Left: Scenario & 6-Step Guided Walkthrough */}
        <div
          className="reveal"
          style={{
            ['--delay' as string]: '280ms',
            display: 'flex',
            flexDirection: 'column',
            minHeight: 0,
          }}
        >
          <p
            style={{
              fontFamily: 'var(--font-body)',
              fontSize: '0.95cqw',
              fontWeight: 400,
              color: 'var(--text-primary)',
              lineHeight: 1.4,
              marginBottom: '1.6cqh',
              paddingBottom: '1.2cqh',
              borderBottom: '1px solid rgba(131, 201, 189, 0.14)',
            }}
          >
            A citizen wants to prepare an administrative application.
          </p>

          <div
            style={{
              display: 'flex',
              flexDirection: 'column',
              gap: '0.6cqh',
              flex: 1,
              justifyContent: 'space-between',
            }}
          >
            {DEMO_STEPS.map((step, idx) => {
              const itemStep = idx + 1;
              const state = getHighlightState(activeStep, itemStep);
              const isActive = state === 'active';

              return (
                <button
                  key={step.code}
                  type="button"
                  className="step-item"
                  data-step-state={state}
                  onClick={(e) => handleSelect(e, itemStep)}
                  style={{
                    textAlign: 'left',
                    padding: '1.05cqh 1.15cqw',
                    borderRadius: '0.42cqw',
                    background: isActive
                      ? 'rgba(20, 48, 52, 0.82)'
                      : 'rgba(16, 39, 43, 0.28)',
                    border: isActive
                      ? '1px solid rgba(131, 201, 189, 0.55)'
                      : '1px solid rgba(131, 201, 189, 0.1)',
                    borderLeft: isActive
                      ? '3px solid var(--accent-highlight)'
                      : '3px solid transparent',
                    boxShadow: isActive
                      ? '0 8px 22px rgba(5, 11, 13, 0.36)'
                      : 'none',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.28cqh',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.65cqw' }}>
                    <span
                      className="mono-index"
                      style={{
                        fontSize: '0.72cqw',
                        opacity: isActive ? 1 : 0.72,
                      }}
                    >
                      {step.code}
                    </span>
                    <span
                      style={{
                        fontFamily: 'var(--font-display)',
                        fontSize: '0.88cqw',
                        fontWeight: 600,
                        letterSpacing: '0.08em',
                        color: isActive ? 'var(--accent-highlight)' : 'var(--text-primary)',
                        transition: 'color 320ms ease',
                      }}
                    >
                      {step.label}
                    </span>
                  </div>
                  <p
                    style={{
                      fontFamily: 'var(--font-body)',
                      fontSize: '0.82cqw',
                      fontWeight: 300,
                      lineHeight: 1.42,
                      color: isActive ? 'var(--text-primary)' : 'var(--text-secondary)',
                      transition: 'color 320ms ease',
                    }}
                  >
                    {step.description}
                  </p>
                </button>
              );
            })}
          </div>
        </div>

        {/* Right: Dedicated Restrained Glass Demonstration Frame */}
        <div
          className="reveal glass-panel-strong"
          style={{
            ['--delay' as string]: '360ms',
            display: 'flex',
            flexDirection: 'column',
            overflow: 'hidden',
            position: 'relative',
          }}
        >
          {/* Minimalist Window Chrome Bar */}
          <div
            style={{
              height: '3.6cqh',
              padding: '0 1.4cqw',
              borderBottom: '1px solid rgba(131, 201, 189, 0.14)',
              background: 'rgba(10, 24, 27, 0.56)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexShrink: 0,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5cqw' }}>
              <span
                style={{
                  width: '0.52cqw',
                  height: '0.52cqw',
                  borderRadius: '50%',
                  backgroundColor: 'rgba(183, 200, 197, 0.28)',
                }}
              />
              <span
                style={{
                  width: '0.52cqw',
                  height: '0.52cqw',
                  borderRadius: '50%',
                  backgroundColor: 'rgba(183, 200, 197, 0.28)',
                }}
              />
              <span
                style={{
                  width: '0.52cqw',
                  height: '0.52cqw',
                  borderRadius: '50%',
                  backgroundColor: 'rgba(131, 201, 189, 0.45)',
                }}
              />
            </div>

            <span
              style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '0.68cqw',
                letterSpacing: '0.16em',
                color: 'var(--text-muted)',
                textTransform: 'uppercase',
              }}
            >
              SAHLA Frontend · Live Product Stage
            </span>

            <span
              style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '0.66cqw',
                letterSpacing: '0.12em',
                color: 'var(--accent-highlight)',
                opacity: 0.9,
              }}
            >
              {activeStepObj ? `STEP ${activeStepObj.code}` : 'OVERVIEW'}
            </span>
          </div>

          {/*
            ====================================================================
            PRODUCT DEMONSTRATION SLOT
            Replace the placeholder container below with:
              - <img src={realScreenshot} alt="SAHLA Live Interface" className="..." />
              - OR <iframe src="http://localhost:PORT" title="SAHLA Live Demo" ... />
            ====================================================================
          */}
          <div
            data-demo-slot="sahla-product-viewport"
            style={{
              flex: 1,
              position: 'relative',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '3cqh 3cqw',
              background:
                'radial-gradient(ellipse 70% 60% at 50% 50%, rgba(24, 56, 60, 0.28) 0%, rgba(5, 11, 13, 0.56) 100%)',
            }}
          >
            {/* Subtle corner registration brackets */}
            <span
              aria-hidden="true"
              style={{
                position: 'absolute',
                top: '2.2cqh',
                left: '1.8cqw',
                width: '1.4cqw',
                height: '1.4cqw',
                borderTop: '1px solid rgba(131, 201, 189, 0.35)',
                borderLeft: '1px solid rgba(131, 201, 189, 0.35)',
              }}
            />
            <span
              aria-hidden="true"
              style={{
                position: 'absolute',
                top: '2.2cqh',
                right: '1.8cqw',
                width: '1.4cqw',
                height: '1.4cqw',
                borderTop: '1px solid rgba(131, 201, 189, 0.35)',
                borderRight: '1px solid rgba(131, 201, 189, 0.35)',
              }}
            />
            <span
              aria-hidden="true"
              style={{
                position: 'absolute',
                bottom: '2.2cqh',
                left: '1.8cqw',
                width: '1.4cqw',
                height: '1.4cqw',
                borderBottom: '1px solid rgba(131, 201, 189, 0.35)',
                borderLeft: '1px solid rgba(131, 201, 189, 0.35)',
              }}
            />
            <span
              aria-hidden="true"
              style={{
                position: 'absolute',
                bottom: '2.2cqh',
                right: '1.8cqw',
                width: '1.4cqw',
                height: '1.4cqw',
                borderBottom: '1px solid rgba(131, 201, 189, 0.35)',
                borderRight: '1px solid rgba(131, 201, 189, 0.35)',
              }}
            />

            {/* Clearly Identifiable Honest Placeholder */}
            <div
              style={{
                padding: '3.2cqh 3.2cqw',
                border: '1px dashed rgba(131, 201, 189, 0.38)',
                borderRadius: '0.5cqw',
                background: 'rgba(16, 39, 43, 0.38)',
                textAlign: 'center',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: '1.4cqh',
                maxWidth: '40cqw',
              }}
            >
              <span
                style={{
                  fontFamily: 'var(--font-mono)',
                  fontSize: '1.08cqw',
                  fontWeight: 500,
                  letterSpacing: '0.08em',
                  color: 'var(--text-primary)',
                }}
              >
                [REAL SAHLA PRODUCT SCREENSHOT / LIVE DEMO]
              </span>
              <span
                style={{
                  fontFamily: 'var(--font-body)',
                  fontSize: '0.86cqw',
                  fontWeight: 300,
                  color: 'var(--text-secondary)',
                  lineHeight: 1.5,
                }}
              >
                Dedicated viewport for the actual SAHLA frontend or live browser demonstration.
              </span>
              <span
                style={{
                  marginTop: '0.4cqh',
                  fontFamily: 'var(--font-mono)',
                  fontSize: '0.72cqw',
                  letterSpacing: '0.14em',
                  color: 'var(--accent-highlight)',
                  opacity: 0.9,
                  textTransform: 'uppercase',
                }}
              >
                {activeStepObj
                  ? `Focused step: ${activeStepObj.code} — ${activeStepObj.label}`
                  : 'Click to step through scenario'}
              </span>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};
