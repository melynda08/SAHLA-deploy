import React from 'react';
import { getHighlightState, SlideProps } from '../data/slidesMeta';

const CLOSING_LINES = [
  'Easier to understand.',
  'Easier to prepare.',
  'Easier to navigate.',
];

export const Slide09: React.FC<SlideProps> = ({ activeStep, onSelectStep }) => {
  const finalStepState = getHighlightState(activeStep, 4);

  const handleSelect = (e: React.MouseEvent, stepNum: number) => {
    if (activeStep !== stepNum) {
      e.stopPropagation();
      onSelectStep(stepNum);
    }
  };

  return (
    <section
      className="slide-inner"
      aria-label="Slide 9: Closing — SAHLA"
      style={{
        justifyContent: 'center',
        paddingTop: '7cqh',
        paddingBottom: '8cqh',
      }}
    >
      <div
        style={{
          maxWidth: '64cqw',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'flex-start',
        }}
      >
        {/* Confident SAHLA Wordmark mirroring Slide 01 */}
        <h1
          className="reveal"
          style={{
            ['--delay' as string]: '140ms',
            fontFamily: 'var(--font-display)',
            fontSize: '7.4cqw',
            fontWeight: 600,
            lineHeight: 0.96,
            letterSpacing: '0.14em',
            color: 'var(--text-primary)',
            textShadow: '0 10px 42px rgba(5, 11, 13, 0.72)',
            marginLeft: '-0.25cqw',
          }}
        >
          SAHLA
        </h1>

        {/* Main Statement */}
        <p
          className="reveal"
          style={{
            ['--delay' as string]: '280ms',
            fontFamily: 'var(--font-display)',
            fontSize: '2.15cqw',
            fontWeight: 400,
            lineHeight: 1.3,
            letterSpacing: '-0.015em',
            color: 'var(--text-primary)',
            marginTop: '3.2cqh',
          }}
        >
          Administrative procedures should be easier.
        </p>

        {/* Steps 1–3: Three rhythmic closing lines */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: '1.6cqw',
            marginTop: '3.2cqh',
          }}
        >
          {CLOSING_LINES.map((line, idx) => {
            const itemStep = idx + 1;
            const state = getHighlightState(activeStep, itemStep);
            const isActive = state === 'active';

            return (
              <div
                key={line}
                className="reveal"
                style={{
                  ['--delay' as string]: `${410 + idx * 120}ms`,
                }}
              >
                <div
                  className="step-item"
                  data-step-state={state}
                  onClick={(e) => handleSelect(e, itemStep)}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.85cqw',
                    padding: '0.8cqh 1.25cqw',
                    marginLeft: idx === 0 ? '-1.25cqw' : '0',
                    borderRadius: '0.4cqw',
                    backgroundColor: isActive
                      ? 'rgba(20, 48, 52, 0.7)'
                      : 'transparent',
                    border: isActive
                      ? '1px solid rgba(131, 201, 189, 0.5)'
                      : '1px solid transparent',
                    boxShadow: isActive
                      ? '0 8px 24px rgba(5, 11, 13, 0.34)'
                      : 'none',
                  }}
                >
                  <span
                    aria-hidden="true"
                    style={{
                      width: isActive ? '1.6cqw' : '1.1cqw',
                      height: '1.5px',
                      backgroundColor: 'var(--accent-highlight)',
                      opacity: isActive ? 1 : 0.85,
                      transition: 'width 360ms var(--ease-cinematic)',
                    }}
                  />
                  <span
                    style={{
                      fontFamily: 'var(--font-body)',
                      fontSize: '1.22cqw',
                      fontWeight: isActive ? 500 : 400,
                      color: isActive ? 'var(--text-primary)' : 'var(--accent-highlight)',
                      letterSpacing: '0.01em',
                      transition: 'color 340ms ease',
                    }}
                  >
                    {line}
                  </span>
                </div>
              </div>
            );
          })}
        </div>

        {/* Hairline divider */}
        <div
          className="accent-rule-warm reveal-fade"
          style={{
            ['--delay' as string]: '780ms',
            width: '32cqw',
            marginTop: '3.6cqh',
            marginBottom: '2.6cqh',
          }}
        />

        {/* Step 4: Final Tagline */}
        <div
          className="reveal"
          style={{ ['--delay' as string]: '860ms' }}
        >
          <div
            className="step-item step-text-band step-text-band--warm"
            data-step-state={finalStepState}
            onClick={(e) => handleSelect(e, 4)}
          >
            <p
              style={{
                fontFamily: 'var(--font-body)',
                fontSize: '1.14cqw',
                fontWeight: finalStepState === 'active' ? 400 : 300,
                color:
                  finalStepState === 'active'
                    ? 'var(--text-primary)'
                    : 'var(--text-secondary)',
                letterSpacing: '0.02em',
                transition: 'color 340ms ease',
              }}
            >
              SAHLA — Making the administrative journey simpler.
            </p>
          </div>
        </div>
      </div>

      {/* Quiet, dignified Thank you footer — illuminates together with Step 4 */}
      <footer
        className="reveal"
        style={{
          ['--delay' as string]: '1000ms',
          position: 'absolute',
          left: '6.2cqw',
          bottom: '5.8cqh',
        }}
      >
        <div
          className="step-item"
          data-step-state={finalStepState}
          onClick={(e) => handleSelect(e, 4)}
          style={{
            fontFamily: 'var(--font-display)',
            fontSize: '1.24cqw',
            fontWeight: finalStepState === 'active' ? 500 : 400,
            letterSpacing: '0.06em',
            color: 'var(--accent-warm)',
            textShadow:
              finalStepState === 'active'
                ? '0 0 22px rgba(213, 183, 122, 0.35)'
                : 'none',
          }}
        >
          Thank you.
        </div>
      </footer>
    </section>
  );
};
