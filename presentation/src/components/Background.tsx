import React, { useEffect, useRef, useState } from 'react';
import backgroundUrl from '../assets/sahla-background.png';

export interface BackgroundProps {
  currentSlide: number;
  transitionTrigger: number;
  transitionDirection: 1 | -1;
}

const VERTEX_SHADER_SOURCE = `
  attribute vec2 aPosition;
  varying vec2 vUv;
  void main() {
    vUv = aPosition * 0.5 + 0.5;
    gl_Position = vec4(aPosition, 0.0, 1.0);
  }
`;

const FRAGMENT_SHADER_SOURCE = `
  precision highp float;

  varying vec2 vUv;

  uniform sampler2D uTexture;
  uniform vec2 uResolution;
  uniform float uImageAspect;
  uniform float uTime;
  uniform float uSlideOffset;

  // Directional transition wave uniforms
  uniform float uTransProgress;   // 0.0 -> 1.0 over transition duration
  uniform float uTransStrength;   // Envelope 0.0 -> 1.0 -> 0.0
  uniform float uTransDir;        // +1.0 forward, -1.0 backward

  // Smooth pseudo-organic wave field for calm living silk movement
  vec2 idleDisplacement(vec2 uv, float t, float slidePhase) {
    // Flowing diagonal waves aligned with the silk ribbon composition
    float diag1 = uv.x * 2.8 + uv.y * 1.45;
    float diag2 = uv.x * 4.6 - uv.y * 2.2;

    float w1 = sin(diag1 - t * 0.24 + slidePhase * 0.55);
    float w2 = cos(diag2 + t * 0.17 - slidePhase * 0.35);
    float w3 = sin(uv.x * 1.65 - uv.y * 2.9 + t * 0.13 + slidePhase * 0.25);

    // Extremely restrained idle amplitude so original composition stays unmistakable
    float dx = (w1 * 0.0055 + w2 * 0.0028) * (0.65 + 0.35 * sin(uv.y * 3.14159));
    float dy = (w2 * 0.0068 + w3 * 0.0042) * (0.55 + 0.45 * sin(uv.x * 3.14159));

    return vec2(dx, dy);
  }

  void main() {
    // Flip Y for standard image coordinates
    vec2 screenUv = vec2(vUv.x, 1.0 - vUv.y);

    // Aspect-correct "cover" mapping with subtle 7% overscan so wave distortion never hits edges
    float screenAspect = uResolution.x / max(uResolution.y, 1.0);
    vec2 coverUv = screenUv - 0.5;
    if (screenAspect > uImageAspect) {
      coverUv.y *= uImageAspect / screenAspect;
    } else {
      coverUv.x *= screenAspect / uImageAspect;
    }
    coverUv = coverUv * 0.92 + 0.5;

    // Gentle continuous horizontal parallax across the 9 slides (very subtle, stays in safe overscan)
    float slideDriftX = (uSlideOffset - 0.5) * 0.032;
    float slideDriftY = sin(uSlideOffset * 3.14159) * 0.012;
    vec2 baseUv = coverUv + vec2(slideDriftX, slideDriftY);

    // 1. Calm continuous idle wave movement
    vec2 idle = idleDisplacement(screenUv, uTime, uSlideOffset * 2.4);

    // 2. Signature directional wave swipe transition
    // Forward (+1): crest sweeps from right (1.35) -> left (-0.35), pulling incoming slide in
    // Backward (-1): crest sweeps from left (-0.35) -> right (1.35)
    float startPos = uTransDir > 0.0 ? 1.32 : -0.32;
    float endPos = uTransDir > 0.0 ? -0.32 : 1.32;
    float waveFront = mix(startPos, endPos, uTransProgress);

    // Slightly slanted organic wave front (curved ribbon rather than stiff vertical line)
    float frontCurve = sin(screenUv.y * 3.6 + uTime * 0.6) * 0.075 + (screenUv.y - 0.5) * 0.14 * uTransDir;
    float distToFront = (screenUv.x + frontCurve) - waveFront;

    // Smooth Gaussian wave crest envelope
    float crestWidth = 0.26;
    float crest = exp(-(distToFront * distToFront) / (2.0 * crestWidth * crestWidth)) * uTransStrength;

    // Asymmetric fluid wake ripple trailing behind the main wave crest
    float wakeWave = sin(distToFront * 11.5 * uTransDir - uTransProgress * 5.4) * crest;
    float verticalArch = sin(screenUv.y * 4.8 + distToFront * 6.4 * uTransDir + uTime * 0.8) * crest;

    // Directional physical bend of the silk wave contours
    vec2 transDisp = vec2(
      (-uTransDir * 0.068 * crest) + (wakeWave * 0.020),
      (verticalArch * 0.044) + (distToFront * crest * 0.078 * uTransDir)
    );

    vec2 finalUv = clamp(baseUv + idle + transDisp, 0.004, 0.996);

    // Restrained optical dispersion strictly along the sweeping wave crest
    float dispAmount = crest * 0.0048;
    vec2 dispDir = vec2(uTransDir, 0.35) * dispAmount;

    float r = texture2D(uTexture, clamp(finalUv + dispDir, 0.004, 0.996)).r;
    float g = texture2D(uTexture, finalUv).g;
    float b = texture2D(uTexture, clamp(finalUv - dispDir * 0.85, 0.004, 0.996)).b;
    vec3 color = vec3(r, g, b);

    // Preserve deep obsidian blacks (#050B0D) while keeping luminous turquoise contours crisp
    float lum = dot(color, vec3(0.2126, 0.7152, 0.0722));

    // Whisper-quiet idle sheen gliding slowly along the bright teal wave lines
    float idleSheenPos = fract(uTime * 0.035);
    float sheenDist = screenUv.x - (idleSheenPos * 1.6 - 0.3);
    float idleSheen = exp(-(sheenDist * sheenDist) / 0.08) * smoothstep(0.06, 0.42, lum) * 0.11;

    // Luminous turquoise-teal contour bloom along the active transition wave crest
    vec3 tealHighlight = vec3(0.514, 0.788, 0.741); // #83C9BD
    float contourMask = smoothstep(0.04, 0.36, lum);
    vec3 crestBloom = tealHighlight * crest * (0.28 * contourMask + 0.025);

    // Subtle contrast shaping so background blends seamlessly into #050B0D
    color = mix(vec3(0.0196, 0.0431, 0.0510), color, 0.96);
    color += tealHighlight * idleSheen + crestBloom;

    // Gentle contrast curve preserving rich dark negative space
    color = pow(max(color, 0.0), vec3(1.04));

    gl_FragColor = vec4(color, 1.0);
  }
`;

function compileShader(gl: WebGLRenderingContext, type: number, source: string): WebGLShader | null {
  const shader = gl.createShader(type);
  if (!shader) return null;
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
    gl.deleteShader(shader);
    return null;
  }
  return shader;
}

export const Background: React.FC<BackgroundProps> = ({
  currentSlide,
  transitionTrigger,
  transitionDirection,
}) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [fallbackMode, setFallbackMode] = useState(false);

  // Mutable animation state read by the 60fps rAF loop without re-initializing WebGL
  const animStateRef = useRef({
    targetSlideOffset: 0,
    currentSlideOffset: 0,
    transStartTime: -10,
    transDuration: 1.15, // seconds
    transDir: 1,
    activeTransition: false,
  });

  // Update target parallax offset when slide changes
  useEffect(() => {
    animStateRef.current.targetSlideOffset = currentSlide / 8; // 0..1 across 9 slides
  }, [currentSlide]);

  // Trigger directional wave swipe on every slide transition
  useEffect(() => {
    if (transitionTrigger === 0) return;
    animStateRef.current.activeTransition = true;
    animStateRef.current.transStartTime = performance.now() * 0.001;
    animStateRef.current.transDir = transitionDirection;
  }, [transitionTrigger, transitionDirection]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const gl =
      (canvas.getContext('webgl', {
        alpha: false,
        antialias: true,
        powerPreference: 'high-performance',
      }) as WebGLRenderingContext | null) ||
      (canvas.getContext('experimental-webgl') as WebGLRenderingContext | null);

    if (!gl) {
      setFallbackMode(true);
      return;
    }

    const vs = compileShader(gl, gl.VERTEX_SHADER, VERTEX_SHADER_SOURCE);
    const fs = compileShader(gl, gl.FRAGMENT_SHADER, FRAGMENT_SHADER_SOURCE);
    if (!vs || !fs) {
      setFallbackMode(true);
      return;
    }

    const program = gl.createProgram();
    if (!program) {
      setFallbackMode(true);
      return;
    }

    gl.attachShader(program, vs);
    gl.attachShader(program, fs);
    gl.linkProgram(program);

    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      setFallbackMode(true);
      return;
    }

    gl.useProgram(program);

    // Fullscreen quad
    const buffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(
      gl.ARRAY_BUFFER,
      new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]),
      gl.STATIC_DRAW
    );

    const positionLoc = gl.getAttribLocation(program, 'aPosition');
    gl.enableVertexAttribArray(positionLoc);
    gl.vertexAttribPointer(positionLoc, 2, gl.FLOAT, false, 0, 0);

    // Uniform locations
    const uResolution = gl.getUniformLocation(program, 'uResolution');
    const uImageAspect = gl.getUniformLocation(program, 'uImageAspect');
    const uTime = gl.getUniformLocation(program, 'uTime');
    const uSlideOffset = gl.getUniformLocation(program, 'uSlideOffset');
    const uTransProgress = gl.getUniformLocation(program, 'uTransProgress');
    const uTransStrength = gl.getUniformLocation(program, 'uTransStrength');
    const uTransDir = gl.getUniformLocation(program, 'uTransDir');
    const uTexture = gl.getUniformLocation(program, 'uTexture');

    // Create texture with immediate dark obsidian 1x1 pixel until image loads
    const texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texImage2D(
      gl.TEXTURE_2D,
      0,
      gl.RGBA,
      1,
      1,
      0,
      gl.RGBA,
      gl.UNSIGNED_BYTE,
      new Uint8Array([5, 11, 13, 255])
    );

    let imageAspect = 16 / 9;
    let isDisposed = false;

    const img = new Image();
    img.onload = () => {
      if (isDisposed) return;
      imageAspect = img.naturalWidth / Math.max(img.naturalHeight, 1);
      gl.bindTexture(gl.TEXTURE_2D, texture);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    };
    img.src = backgroundUrl;

    const handleResize = () => {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const width = Math.floor(window.innerWidth * dpr);
      const height = Math.floor(window.innerHeight * dpr);
      if (canvas.width !== width || canvas.height !== height) {
        canvas.width = width;
        canvas.height = height;
        gl.viewport(0, 0, width, height);
      }
    };

    handleResize();
    window.addEventListener('resize', handleResize);

    const startTime = performance.now() * 0.001;
    let rafId = 0;

    const render = (nowMs: number) => {
      const now = nowMs * 0.001;
      const elapsed = now - startTime;
      const state = animStateRef.current;

      // Smoothly interpolate continuous slide phase
      state.currentSlideOffset += (state.targetSlideOffset - state.currentSlideOffset) * 0.045;

      // Calculate directional transition wave progress & smooth bell envelope
      let transProgress = 0;
      let transStrength = 0;
      if (state.activeTransition) {
        const dt = now - state.transStartTime;
        if (dt >= state.transDuration) {
          state.activeTransition = false;
        } else {
          const linear = Math.max(0, Math.min(1, dt / state.transDuration));
          // Fluid ease-in-out cubic for physical wave momentum
          transProgress =
            linear < 0.5
              ? 4 * linear * linear * linear
              : 1 - Math.pow(-2 * linear + 2, 3) / 2;

          // Smooth rise and long organic tail back to idle calm
          const rise = Math.min(1, linear / 0.22);
          const decay = Math.pow(1 - linear, 1.35);
          transStrength = Math.sin(rise * Math.PI * 0.5) * Math.min(1, decay * 1.45);
        }
      }

      gl.useProgram(program);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, texture);
      gl.uniform1i(uTexture, 0);
      gl.uniform2f(uResolution, canvas.width, canvas.height);
      gl.uniform1f(uImageAspect, imageAspect);
      gl.uniform1f(uTime, elapsed);
      gl.uniform1f(uSlideOffset, state.currentSlideOffset);
      gl.uniform1f(uTransProgress, transProgress);
      gl.uniform1f(uTransStrength, transStrength);
      gl.uniform1f(uTransDir, state.transDir);

      gl.drawArrays(gl.TRIANGLES, 0, 6);
      rafId = requestAnimationFrame(render);
    };

    rafId = requestAnimationFrame(render);

    return () => {
      isDisposed = true;
      cancelAnimationFrame(rafId);
      window.removeEventListener('resize', handleResize);
      gl.deleteTexture(texture);
      gl.deleteBuffer(buffer);
      gl.deleteProgram(program);
      gl.deleteShader(vs);
      gl.deleteShader(fs);
    };
  }, []);

  if (fallbackMode) {
    return (
      <div className="bg-canvas-layer" aria-hidden="true">
        <img
          src={backgroundUrl}
          alt=""
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(1.04) translateX(${(currentSlide - 4) * -0.4}%)`,
            transition: 'transform 1100ms cubic-bezier(0.22, 1, 0.36, 1)',
          }}
        />
      </div>
    );
  }

  return (
    <div className="bg-canvas-layer" aria-hidden="true">
      <canvas
        ref={canvasRef}
        style={{
          display: 'block',
          width: '100%',
          height: '100%',
        }}
      />
    </div>
  );
};
