import { create } from 'zustand';

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp?: number;
}

export interface ChartData {
  sun?: { sign: string; degree: number };
  moon?: { sign: string; degree: number };
  rising?: { sign: string };
  planets?: Record<string, { sign: string; degree: number; house: number }>;
  transits?: Array<{ planet: string; aspect: string; natal_planet: string }>;
  time_known?: boolean;
  ascendant_available?: boolean;
  houses_available?: boolean;
}

export type AppPhase = 'landing' | 'form' | 'chat';

interface AppState {
  appPhase: AppPhase;
  sessionId: string;
  messages: Message[];
  hasChart: boolean;
  birthDetails: {
    name: string;
    date: string | null;
    time: string | null;
    place: string | null;
  } | null;
  isStreaming: boolean;
  currentStreamText: string;
  toolStatus: string | null;
  chartData: ChartData | null;
  error: string | null;

  // Actions
  setAppPhase: (phase: AppPhase) => void;
  setSessionId: (id: string) => void;
  addMessage: (msg: Message) => void;
  setHasChart: (has: boolean) => void;
  setBirthDetails: (details: AppState['birthDetails']) => void;
  setIsStreaming: (is: boolean) => void;
  setCurrentStreamText: (text: string | ((prev: string) => string)) => void;
  setToolStatus: (status: string | null) => void;
  setChartData: (data: ChartData) => void;
  setError: (err: string | null) => void;
  clearStream: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  appPhase: 'landing',
  sessionId: `sess_${Math.random().toString(36).substring(2, 11)}`,
  messages: [],
  hasChart: false,
  birthDetails: null,
  isStreaming: false,
  currentStreamText: '',
  toolStatus: null,
  chartData: null,
  error: null,

  setAppPhase: (phase) => set({ appPhase: phase }),
  setSessionId: (id) => set({ sessionId: id }),
  addMessage: (msg) => set((state) => ({ messages: [...state.messages, msg] })),
  setHasChart: (has) => set({ hasChart: has }),
  setBirthDetails: (details) => set({ birthDetails: details }),
  setIsStreaming: (is) => set({ isStreaming: is }),
  setCurrentStreamText: (text) => set((state) => ({
    currentStreamText: typeof text === 'function' ? text(state.currentStreamText) : text
  })),
  setToolStatus: (status) => set({ toolStatus: status }),
  setChartData: (data) => set({ chartData: data }),
  setError: (err) => set({ error: err }),
  clearStream: () => set({ currentStreamText: '', toolStatus: null, isStreaming: false }),
}));
