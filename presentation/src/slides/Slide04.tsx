import React from 'react';
import { SlideHeader } from '../components/SlideContainer';
import { getHighlightState, SlideProps } from '../data/slidesMeta';

interface JourneyStep {
  code: string;
  label: string;
  description: string;
  xPercent: number;
  yCurvePercent: number;
  placement: 'above' | 'below';
}

const JOURNEY_STEPS: JourneyStep[] = [
  {
    code: '01',
    label: 'ASK',
    description: 'The citizen describes what they need.',
    xPercent: 8.5,
    yCurvePercent: 56,
    placement: 'above',
  },
  {
    code: '02',
    label: 'IDENTIFY',
    description: 'SAHLA identifies the relevant administrative procedure.',
    xPercent: 25,
    yCurvePercent: 45,
    placement: 'below',
  },
  {
    code: '03',
    label: 'GUIDE',
    description: 'The citizen receives the corresponding document requirements.',
    xPercent: 41.5,
    yCurvePercent: 53,
    placement: 'above',
  },
  {
    code: '04',
    label: 'UPLOAD',
    description: 'The citizen provides the required documents.',
    xPercent: 58,
    yCurvePercent: 44,
    placement: 'below',
  },
  {
    code: '05',
    label: 'VALIDATE',
    description: 'SAHLA extracts relevant information and checks the documents.',
    xPercent: 74.5,
    yCurvePercent: 54,
    placement: 'above',
  },
  {
    code: '06',
    label: 'REVIEW',
    description:
      'The citizen receives a validation result and, when appropriate, a QR code with any necessary human-review warning.',
    xPercent: 90.5,
    yCurvePercent: 43,
    placement: 'below',
  },
];

export const Slide04: React.FC<SlideProps> = ({ activeStep, onSelectStep }) => {
  const handleSelect = (e: React.MouseEvent, stepNum: number) => {
    if (activeStep !== stepNum) {
      e.stopPropagation();
      onSelectStep(stepNum);
    }
  };

  return (
    <section className="slide-inner" aria-label="Slide 4: The User Journey">
      <SlideHeader
        sectionNumber="04"
        sectionLabel="The User Journey"
        title="From a question to a prepared application."
      />

      {/* Curved Wave Workflow Stage */}
      <div
        style={{
          position: 'relative',
          flex: 1,
          width: '100%',
          marginTop: '1cqh',
        }}
      >
        {/* Continuous SVG Wave Path passing cleanly through all 6 milestone nodes */}
        <svg
          viewBox="0 0 1000 320"
          preserveAspectRatio="none"
          aria-hidden="true"
          style={{
            position: 'absolute',
            inset: 0,
            width: '100%',
            height: '100%',
            pointerEvents: 'none',
          }}
        >
          <defs>
            <linearGradient id="journeyLineGrad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#83C9BD" stopOpacity="0.18" />
              <stop offset="12%" stopColor="#83C9BD" stopOpacity="0.72" />
              <stop offset="88%" stopColor="#83C9BD" stopOpacity="0.88" />
              <stop offset="100%" stopColor="#D5B77A" stopOpacity="0.75" />
            </linearGradient>
          </defs>

          <path
            d="M 10,188 C 85,192 165,134 250,152 C 335,170 360,184 415,178 C 485,170 520,136 580,148 C 655,164 685,188 745,180 C 815,170 855,132 905,144 C 945,152 975,144 995,138"
            fill="none"
            stroke="rgba(131, 201, 189, 0.14)"
            strokeWidth="1"
            pathLength={1}
            className="svg-draw-path"
            style={{ ['--delay' as string]: '300ms' }}
          />

          <path
            d="M 10,178 C 60,184 85,179 85,179 C 155,176 190,144 250,144 C 315,144 350,170 415,170 C 480,170 515,141 580,141 C 645,141 680,173 745,173 C 810,173 845,138 905,138 C 948,138 976,132 996,126"
            fill="none"
            stroke="url(#journeyLineGrad)"
            strokeWidth="1.8"
            pathLength={1}
            className="svg-draw-path"
            style={{ ['--delay' as string]: '220ms' }}
          />

          <path
            d="M 10,178 C 60,184 85,179 85,179 C 155,176 190,144 250,144 C 315,144 350,170 415,170 C 480,170 515,141 580,141 C 645,141 680,173 745,173 C 810,173 845,138 905,138 C 948,138 976,132 996,126"
            fill="none"
            stroke="#83C9BD"
            strokeWidth="2.4"
            strokeLinecap="round"
            opacity="0.55"
            className="svg-flow-pulse"
          />
        </svg>

        {/* Six Sequential Nodes + Alternating Readable Labels */}
        {JOURNEY_STEPS.map((step, idx) => {
          const itemStep = idx + 1;
          const state = getHighlightState(activeStep, itemStep);
          const isActive = state === 'active';
          const isFinal = idx === JOURNEY_STEPS.length - 1;
          const isAbove = step.placement === 'above';

          return (
            <div
              key={step.code}
              className="reveal"
              style={{
                ['--delay' as string]: `${290 + idx * 105}ms`,
                position: 'absolute',
                left: `${step.xPercent}%`,
                top: `${step.yCurvePercent}%`,
                width: '0',
                height: '0',
                zIndex: isActive ? 5 : 2,
              }}
            >
              <div
                className="step-item"
                data-step-state={state}
                onClick={(e) => handleSelect(e, itemStep)}
                style={{ position: 'relative', width: '0', height: '0' }}
              >
                {/* Node Circle directly on the wave */}
                <div
                  style={{
                    position: 'absolute',
                    left: '0',
                    top: '0',
                    transform: isActive
                      ? 'translate(-50%, -50%) scale(1.16)'
                      : 'translate(-50%, -50%)',
                    width: '2.3cqw',
                    height: '2.3cqw',
                    borderRadius: '50%',
                    background: isActive
                      ? isFinal
                        ? 'rgba(54, 62, 46, 0.98)'
                        : 'rgba(24, 62, 66, 0.98)'
                      : isFinal
                        ? 'rgba(34, 46, 40, 0.92)'
                        : 'rgba(16, 39, 43, 0.94)',
                    border: isFinal
                      ? '1.5px solid var(--accent-warm)'
                      : '1.5px solid var(--accent-highlight)',
                    boxShadow: isActive
                      ? isFinal
                        ? '0 0 26px rgba(213, 183, 122, 0.45)'
                        : '0 0 26px rgba(131, 201, 189, 0.45)'
                      : isFinal
                        ? '0 0 18px rgba(213, 183, 122, 0.25)'
                        : '0 0 16px rgba(131, 201, 189, 0.22)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontFamily: 'var(--font-mono)',
                    fontSize: '0.68cqw',
                    fontWeight: 500,
                    color: isFinal ? 'var(--accent-warm)' : 'var(--accent-highlight)',
                    transition: 'transform 380ms var(--ease-cinematic), box-shadow 380ms ease, background 380ms ease',
                  }}
                >
                  {step.code}
                </div>

                {/* Vertical fine stem connecting node to label block */}
                <div
                  aria-hidden="true"
                  style={{
                    position: 'absolute',
                    left: '0',
                    top: isAbove ? '-5.6cqh' : '1.9cqh',
                    width: isActive ? '1.5px' : '1px',
                    height: '3.7cqh',
                    background: isFinal
                      ? 'linear-gradient(180deg, rgba(213, 183, 122, 0.72), rgba(213, 183, 122, 0.2))'
                      : 'linear-gradient(180deg, rgba(131, 201, 189, 0.7), rgba(131, 201, 189, 0.18))',
                    transform: 'translateX(-0.5px)',
                  }}
                />

                {/* Label Panel positioned cleanly above or below */}
                <div
                  className={`glass-panel-subtle ${isFinal ? 'step-surface-warm' : 'step-surface'}`}
                  data-step-state={state}
                  style={{
                    position: 'absolute',
                    left: isFinal ? '-13.8cqw' : idx === 0 ? '-6.4cqw' : '-9.6cqw',
                    width: isFinal ? '19.5cqw' : '19.2cqw',
                    ...(isAbove ? { bottom: '5.6cqh' } : { top: '5.6cqh' }),
                    padding: '1.9cqh 1.45cqw',
                    borderColor: isFinal
                      ? 'rgba(213, 183, 122, 0.28)'
                      : 'rgba(131, 201, 189, 0.15)',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.7cqh',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.6cqw' }}>
                    <span
                      className={isFinal ? 'mono-index-warm' : 'mono-index'}
                      style={{ fontSize: '0.72cqw' }}
                    >
                      {step.code}
                    </span>
                    <span
                      style={{
                        width: '0.7cqw',
                        height: '1px',
                        backgroundColor: 'rgba(183, 200, 197, 0.28)',
                      }}
                    />
                    <h2
                      style={{
                        fontFamily: 'var(--font-display)',
                        fontSize: '1.05cqw',
                        fontWeight: 600,
                        letterSpacing: '0.07em',
                        color: isActive
                          ? isFinal
                            ? 'var(--accent-warm)'
                            : 'var(--accent-highlight)'
                          : 'var(--text-primary)',
                        transition: 'color 360ms ease',
                      }}
                    >
                      {step.label}
                    </h2>
                  </div>

                  <p
                    style={{
                      fontFamily: 'var(--font-body)',
                      fontSize: '0.88cqw',
                      fontWeight: 300,
                      lineHeight: 1.5,
                      color: isActive ? 'var(--text-primary)' : 'var(--text-secondary)',
                      transition: 'color 360ms ease',
                    }}
                  >
                    {step.description}
                  </p>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
};
