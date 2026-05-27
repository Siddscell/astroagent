import { useCallback } from 'react';
import { useAppStore } from '../store';

export function useChat() {
  const sendMessage = useCallback(async (text: string) => {
    const state = useAppStore.getState();
    if (!text.trim() || state.isStreaming) return;

    const userMsg = {
      id: Date.now().toString(),
      role: 'user' as const,
      content: text,
      timestamp: Date.now(),
    };
    state.addMessage(userMsg);
    state.setIsStreaming(true);
    state.setError(null);

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: state.sessionId, message: text }),
      });

      if (!response.body) throw new Error('No response body');

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let streamText = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        for (let i = 0; i < lines.length; i++) {
          const line = lines[i];
          if (line.startsWith('event:')) {
            const eventType = line.substring(6).trim();
            const dataLine = lines[i + 1];
            if (dataLine && dataLine.startsWith('data:')) {
              const dataStr = dataLine.substring(5).trim();
              i++;

              try {
                const data = JSON.parse(dataStr);
                const s = useAppStore.getState();

                if (eventType === 'status') {
                  s.setToolStatus(data.status);
                } else if (eventType === 'message') {
                  streamText += data.text;
                  s.setCurrentStreamText(streamText);
                } else if (eventType === 'error') {
                  console.error('SSE error event:', data.error);
                } else if (eventType === 'done') {
                  s.setHasChart(data.has_chart);
                  if (data.chart_data) {
                    s.setChartData(data.chart_data);
                  }
                  break;
                } else if (eventType === 'tool_end') {
                  // Parse compute_birth_chart result for sidebar
                  if (data.tool === 'compute_birth_chart' && data.result) {
                    try {
                      const chartResult =
                        typeof data.result === 'string'
                          ? JSON.parse(data.result)
                          : data.result;
                      s.setChartData(chartResult);
                    } catch {
                      // Chart data parsing failed — non-critical
                    }
                  }
                  s.setToolStatus(null);
                }
              } catch {
                console.error('Failed to parse SSE data:', dataStr);
              }
            }
          }
        }
      }

      if (streamText) {
        useAppStore.getState().addMessage({
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: streamText,
          timestamp: Date.now(),
        });
      }
    } catch (error) {
      console.error('Chat error:', error);
      useAppStore.getState().setError(
        'I apologize, but I encountered a cosmic disturbance while reading the stars. Please check your connection and try again.'
      );
    } finally {
      useAppStore.getState().clearStream();
    }
  }, []);

  return { sendMessage };
}
