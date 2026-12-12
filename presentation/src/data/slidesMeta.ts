export interface SlideMeta {
  index: number;
  code: string;
  label: string;
  maxStep: number;
}

export interface SlideProps {
  activeStep: number;
  onSelectStep: (step: number) => void;
}

export type HighlightState = 'overview' | 'active' | 'visited' | 'upcoming';

export function getHighlightState(activeStep: number, itemStep: number): HighlightState {
  if (activeStep === 0) return 'overview';
  if (activeStep === itemStep) return 'active';
  if (itemStep < activeStep) return 'visited';
  return 'upcoming';
}

export const SLIDES_META: SlideMeta[] = [
  { index: 0, code: '01', label: 'Opening', maxStep: 2 },
  { index: 1, code: '02', label: 'The Problem', maxStep: 5 },
  { index: 2, code: '03', label: 'Our Solution', maxStep: 4 },
  { index: 3, code: '04', label: 'The User Journey', maxStep: 6 },
  { index: 4, code: '05', label: 'Product Demonstration', maxStep: 6 },
  { index: 5, code: '06', label: 'Technical Architecture', maxStep: 7 },
  { index: 6, code: '07', label: 'Validation and Trust', maxStep: 5 },
  { index: 7, code: '08', label: 'Innovation and Impact', maxStep: 6 },
  { index: 8, code: '09', label: 'Closing', maxStep: 4 },
];

export const TOTAL_SLIDES = SLIDES_META.length;
