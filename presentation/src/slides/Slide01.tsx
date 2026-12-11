import React from 'react';
import { getHighlightState, SlideProps } from '../data/slidesMeta';

export const Slide01: React.FC<SlideProps> = ({ activeStep, onSelectStep }) => {
  const step1State = getHighlightState(activeStep, 1);
  const step2State = getHighlightState(activeStep, 2);

  const handleSelect = (e: React.MouseEvent, stepNum: number) => {
    if (activeStep !== stepNum) {
      e.stopPropagation();
      onSelectStep(stepNum);
    }
  };

  return (
    <section
      className="slide-inner"
      aria-label="Slide 1: Opening — SAHLA"
      style={{
        justifyContent: 'center',
        paddingTop: '7cqh',
        paddingBottom: '8cqh',
      }}
    >
      <div
        style={{
          maxWidth: '58cqw',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'flex-start',
        }}
      >
        {/* Restrained minimalist top hairline */}
        <div
          className="reveal"
          aria-hidden="true"
          style={{
            ['--delay' as string]: '100ms',
            width: '4.4cqw',
            height: '2px',
            background:
              'linear-gradient(90deg, var(--accent-highlight), rgba(131, 201, 189, 0.08))',
            marginBottom: '3cqh',
          }}
        />

        {/* Monumental SAHLA Wordmark */}
        <h1
          className="reveal"
          style={{
            ['--delay' as string]: '190ms',
            fontFamily: 'var(--font-display)',
            fontSize: '8.2cqw',
            fontWeight: 600,
            lineHeight: 0.96,
            letterSpacing: '0.14em',
            color: 'var(--text-primary)',
            textShadow: '0 10px 42px rgba(5, 11, 13, 0.72)',
            marginLeft: '-0.3cqw',
          }}
        >
          SAHLA
        </h1>

        {/* Step 1: Subtitle */}
        <div
          className="reveal"
          style={{
            ['--delay' as string]: '330ms',
            marginTop: '2.6cqh',
            width: '100%',
          }}
        >
          <div
            className="step-item step-text-band"
            data-step-state={step1State}
            onClick={(e) => handleSelect(e, 1)}
          >
            <p
              style={{
                fontFamily: 'var(--font-display)',
                fontSize: '2.05cqw',
                fontWeight: 400,
                lineHeight: 1.32,
                letterSpacing: '-0.015em',
                color: 'var(--text-primary)',
              }}
            >
              Administrative procedures shouldn&apos;t be this difficult.
            </p>
          </div>
        </div>

        {/* Subtle divider */}
        <div
          className="accent-rule reveal-fade"
          style={{
            ['--delay' as string]: '450ms',
            width: '28cqw',
            marginTop: '2.4cqh',
            marginBottom: '2.2cqh',
          }}
        />

        {/* Step 2: Supporting statements */}
        <div
          className="reveal"
          style={{
            ['--delay' as string]: '520ms',
            maxWidth: '48cqw',
            width: '100%',
          }}
        >
          <div
            className="step-item step-text-band"
            data-step-state={step2State}
            onClick={(e) => handleSelect(e, 2)}
            style={{
              display: 'flex',
              flexDirection: 'column',
              gap: '1.1cqh',
            }}
          >
            <p
              style={{
                fontFamily: 'var(--font-body)',
                fontSize: '1.22cqw',
                fontWeight: 500,
                lineHeight: 1.45,
                color: 'var(--accent-highlight)',
                letterSpacing: '0.005em',
              }}
            >
              One assistant. A clearer administrative journey.
            </p>
            <p
              style={{
                fontFamily: 'var(--font-body)',
                fontSize: '1.12cqw',
                fontWeight: 300,
                lineHeight: 1.55,
                color:
                  step2State === 'active'
                    ? 'var(--text-primary)'
                    : 'var(--text-secondary)',
                transition: 'color 360ms ease',
              }}
            >
              An intelligent administrative assistant designed around the needs of citizens in Algeria.
            </p>
          </div>
        </div>
      </div>

      {/* Discreet opening navigation hint */}
      <div
        className="nav-hint-enter"
        style={{
          position: 'absolute',
          left: '6.2cqw',
          bottom: '5.6cqh',
          display: 'flex',
          alignItems: 'center',
          gap: '1cqw',
          fontFamily: 'var(--font-mono)',
          fontSize: '0.72cqw',
          letterSpacing: '0.14em',
          color: 'var(--text-secondary)',
          textTransform: 'uppercase',
        }}
      >
        <span
          style={{
            display: 'inline-block',
            width: '5px',
            height: '5px',
            borderRadius: '50%',
            backgroundColor: 'var(--accent-highlight)',
            opacity: 0.75,
          }}
        />
        <span>Click, Space or → to highlight &amp; advance · ← to go back · F for fullscreen</span>
      </div>
    </section>
  );
};
