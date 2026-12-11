import React from 'react';
import { SlideHeader } from '../components/SlideContainer';
import { getHighlightState, SlideProps } from '../data/slidesMeta';

interface Capability {
  code: string;
  tag: string;
  title: string;
  description: string;
  nodeY: number;
}

const CAPABILITIES: Capability[] = [
  {
    code: '01',
    tag: 'Capability 01',
    title: 'UNDERSTAND',
    description:
      'Describe your administrative need naturally, including through Darija voice interaction.',
    nodeY: 1,
  },
  {
    code: '02',
    tag: 'Capability 02',
    title: 'PREPARE',
    description:
      'Get guidance on the procedure and the documents required.',
    nodeY: 0,
  },
  {
    code: '03',
    tag: 'Capability 03',
    title: 'VALIDATE',
    description:
      'Check submitted documents for completeness, readability, expiry, and consistency.',
    nodeY: 1,
  },
];

export const Slide03: React.FC<SlideProps> = ({ activeStep, onSelectStep }) => {
  const closingState = getHighlightState(activeStep, 4);

  const handleSelect = (e: React.MouseEvent, stepNum: number) => {
    if (activeStep !== stepNum) {
      e.stopPropagation();
      onSelectStep(stepNum);
    }
  };

  return (
    <section className="slide-inner" aria-label="Slide 3: Our Solution">
      <SlideHeader
        sectionNumber="03"
        sectionLabel="Our Solution"
        title="Meet SAHLA."
        subtitle="One assistant. Three essential capabilities."
      />

      {/* Unified Flowing Continuum */}
      <div
        style={{
          position: 'relative',
          flex: 1,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
        }}
      >
        {/* Continuous SVG Wave Connector uniting all three capabilities */}
        <svg
          viewBox="0 0 1200 160"
          preserveAspectRatio="none"
          aria-hidden="true"
          style={{
            position: 'absolute',
            left: '-2cqw',
            right: '-2cqw',
            top: '21%',
            width: 'calc(100% + 4cqw)',
            height: '18cqh',
            pointerEvents: 'none',
            zIndex: 0,
          }}
        >
          <defs>
            <linearGradient id="solutionWaveGrad" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#83C9BD" stopOpacity="0.06" />
              <stop offset="16%" stopColor="#83C9BD" stopOpacity="0.65" />
              <stop offset="50%" stopColor="#83C9BD" stopOpacity="0.9" />
              <stop offset="84%" stopColor="#83C9BD" stopOpacity="0.65" />
              <stop offset="100%" stopColor="#83C9BD" stopOpacity="0.06" />
            </linearGradient>
          </defs>

          <path
            d="M 0,104 C 190,104 260,72 410,68 C 560,64 640,42 790,68 C 940,94 1020,100 1200,72"
            fill="none"
            stroke="rgba(131, 201, 189, 0.16)"
            strokeWidth="1"
            pathLength={1}
            className="svg-draw-path"
            style={{ ['--delay' as string]: '360ms' }}
          />

          <path
            d="M 0,92 C 180,92 240,86 380,68 C 520,50 680,50 820,68 C 960,86 1040,92 1200,82"
            fill="none"
            stroke="url(#solutionWaveGrad)"
            strokeWidth="1.6"
            pathLength={1}
            className="svg-draw-path"
            style={{ ['--delay' as string]: '280ms' }}
          />

          <path
            d="M 0,92 C 180,92 240,86 380,68 C 520,50 680,50 820,68 C 960,86 1040,92 1200,82"
            fill="none"
            stroke="#83C9BD"
            strokeWidth="2.2"
            strokeLinecap="round"
            opacity="0.55"
            className="svg-flow-pulse"
          />
        </svg>

        {/* Three Connected Capability Nodes */}
        <div
          style={{
            position: 'relative',
            zIndex: 1,
            display: 'grid',
            gridTemplateColumns: 'repeat(3, 1fr)',
            gap: '3.2cqw',
            alignItems: 'start',
          }}
        >
          {CAPABILITIES.map((cap, idx) => {
            const itemStep = idx + 1;
            const state = getHighlightState(activeStep, itemStep);
            const isActive = state === 'active';

            return (
              <div
                key={cap.code}
                className="reveal"
                style={{
                  ['--delay' as string]: `${340 + idx * 120}ms`,
                  marginTop: cap.nodeY === 0 ? '-1.6cqh' : '1.4cqh',
                }}
              >
                <div
                  className="step-item"
                  data-step-state={state}
                  onClick={(e) => handleSelect(e, itemStep)}
                  style={{
                    display: 'flex',
                    flexDirection: 'column',
                  }}
                >
                  {/* Node anchor resting directly on the unifying wave */}
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '1.1cqw',
                      marginBottom: '2.8cqh',
                    }}
                  >
                    <div
                      style={{
                        width: '3.1cqw',
                        height: '3.1cqw',
                        borderRadius: '50%',
                        background: isActive
                          ? 'rgba(24, 56, 60, 0.96)'
                          : 'rgba(16, 39, 43, 0.85)',
                        border: isActive
                          ? '1.5px solid var(--accent-highlight)'
                          : '1px solid rgba(131, 201, 189, 0.55)',
                        boxShadow: isActive
                          ? '0 0 28px rgba(131, 201, 189, 0.34)'
                          : '0 0 22px rgba(131, 201, 189, 0.14)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontFamily: 'var(--font-mono)',
                        fontSize: '0.88cqw',
                        fontWeight: 500,
                        color: 'var(--accent-highlight)',
                        flexShrink: 0,
                        transition: 'background 360ms ease, box-shadow 360ms ease, border-color 360ms ease',
                      }}
                    >
                      {cap.code}
                    </div>
                    <span
                      style={{
                        fontFamily: 'var(--font-mono)',
                        fontSize: '0.74cqw',
                        letterSpacing: '0.18em',
                        textTransform: 'uppercase',
                        color: isActive ? 'var(--accent-highlight)' : 'var(--text-muted)',
                        transition: 'color 360ms ease',
                      }}
                    >
                      {cap.tag}
                    </span>
                  </div>

                  {/* Restrained translucent capability body */}
                  <div
                    className="glass-panel step-surface"
                    data-step-state={state}
                    style={{
                      padding: '3.2cqh 2.3cqw',
                      minHeight: '26cqh',
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '1.6cqh',
                      borderTop: isActive
                        ? '2px solid var(--accent-highlight)'
                        : '1.5px solid rgba(131, 201, 189, 0.34)',
                    }}
                  >
                    <h2
                      style={{
                        fontFamily: 'var(--font-display)',
                        fontSize: '1.58cqw',
                        fontWeight: 600,
                        letterSpacing: '0.08em',
                        color: isActive ? 'var(--accent-highlight)' : 'var(--text-primary)',
                        transition: 'color 360ms ease',
                      }}
                    >
                      {cap.title}
                    </h2>
                    <div
                      className="accent-rule"
                      style={{ width: isActive ? '7cqw' : '4.5cqw', transition: 'width 420ms var(--ease-cinematic)' }}
                    />
                    <p
                      style={{
                        fontFamily: 'var(--font-body)',
                        fontSize: '1.05cqw',
                        fontWeight: 300,
                        lineHeight: 1.62,
                        color: isActive ? 'var(--text-primary)' : 'var(--text-secondary)',
                        transition: 'color 360ms ease',
                      }}
                    >
                      {cap.description}
                    </p>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Step 4: Unified Closing Statement */}
      <div
        className="reveal"
        style={{ ['--delay' as string]: '740ms', marginTop: 'auto' }}
      >
        <div
          className="closing-band step-item"
          data-step-state={closingState}
          onClick={(e) => handleSelect(e, 4)}
          style={{
            padding: closingState === 'active' ? '1.8cqh 1.8cqw' : '2.2cqh 0 0 0',
            borderRadius: closingState === 'active' ? '0.45cqw' : '0',
            backgroundColor:
              closingState === 'active' ? 'rgba(20, 48, 52, 0.68)' : 'transparent',
            borderTop:
              closingState === 'active'
                ? '1.5px solid rgba(131, 201, 189, 0.55)'
                : '1px solid rgba(131, 201, 189, 0.16)',
            boxShadow:
              closingState === 'active' ? '0 10px 28px rgba(5, 11, 13, 0.35)' : 'none',
          }}
        >
          <p
            style={{
              fontFamily: 'var(--font-display)',
              fontSize: '1.34cqw',
              fontWeight: 400,
              color: 'var(--text-primary)',
              letterSpacing: '-0.01em',
            }}
          >
            From confusion to a clearer, more structured process.
          </p>
          <span
            style={{
              fontFamily: 'var(--font-mono)',
              fontSize: '0.76cqw',
              letterSpacing: '0.18em',
              color: 'var(--accent-highlight)',
              textTransform: 'uppercase',
              whiteSpace: 'nowrap',
            }}
          >
            Understand · Prepare · Validate
          </span>
        </div>
      </div>
    </section>
  );
};
